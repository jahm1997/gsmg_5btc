#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 103: criptoanalisis de la sustitucion de dbbi por RECOCIDO SIMULADO.
- dbbi -> 54 tokens (straddling checkerboard con straddles 2,3,5,7) -> 26 simbolos.
- Modelo de cuadrigramas en ingles construido con texto local (README + walkthrough).
- Simulated annealing sobre las 26! permutaciones. Multiples reinicios.
Salida: mejores textos candidatos + prueba como clave de los 3 oraculos.
"""
import json, os, random, math, itertools, hashlib, base64

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

dbbi = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))["dbbi"]
M = dict(zip('abcdefghi','123456789'))
digits=[int(M[c]) for c in dbbi]
S={2,3,5,7}
tokens=[]; i=0
while i<len(digits):
    d=digits[i]
    if d in S and i+1<len(digits): tokens.append(d*10+digits[i+1]); i+=2
    else: tokens.append(d); i+=1
sym = sorted(set(tokens))
print(f"dbbi: {len(tokens)} tokens, {len(sym)} simbolos")

# ---------- corpus ingles ----------
corpus_files = ["gsmg_repo\\README.md", "hj_docs_WALKTHROUGH.md", "hj_docs_CREATOR-INTEL.md"]
text_parts=[]
for f in corpus_files:
    p=os.path.join(BASE_DIR,f)
    if os.path.exists(p):
        try:
            text_parts.append(open(p,encoding="utf-8",errors="ignore").read())
        except Exception: pass
corpus = " ".join(text_parts).upper()
corpus = ''.join(c for c in corpus if 'A'<=c<='Z')
print(f"corpus: {len(corpus)} letras")

# cuadrigramas con suavizado
from collections import Counter
qc = Counter()
for i in range(len(corpus)-3):
    qc[corpus[i:i+4]] += 1
total_q = sum(qc.values())
LOG = {}
def qlog(g):
    return math.log((qc.get(g,0)+0.01)/(total_q+0.01*26**4))
print(f"cuadrigramas distintos: {len(qc)}")

# ---------- scoring ----------
def score_text(t):
    t = ''.join(c for c in t if 'A'<=c<='Z')
    if len(t) < 4: return -1e9
    return sum(qlog(t[i:i+4]) for i in range(len(t)-3))

def decode(mapping):
    return ''.join(mapping[t] for t in tokens)

# ---------- simulated annealing ----------
AZ = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
# letras objetivo: 26 simbolos -> 26 letras
best_global = None
best_score = -1e18

random.seed(12345)
for restart in range(40):
    letters = AZ[:]           # 26 letras para los 26 simbolos
    random.shuffle(letters)
    mapping = dict(zip(sym, letters))
    cur = score_text(decode(mapping))
    T = 20.0
    for step in range(6000):
        a, b = random.sample(range(26), 2)
        la, lb = letters[a], letters[b]
        letters[a], letters[b] = lb, la
        mapping[sym[a]] = letters[a]; mapping[sym[b]] = letters[b]
        new = score_text(decode(mapping))
        d = new - cur
        if d >= 0 or random.random() < math.exp(d / max(T,1e-9)):
            cur = new
        else:
            letters[a], letters[b] = lb, la
            mapping[sym[a]] = letters[a]; mapping[sym[b]] = letters[b]
        T *= 0.9993
        if cur > best_score:
            best_score = cur
            best_global = (dict(mapping), decode(mapping))
    if restart % 10 == 0:
        print(f"  restart {restart:2}: best={best_score:.1f} -> {best_global[1][:50]}")

print(f"\nMEJOR GLOBAL (score {best_score:.1f}):")
print(f"  {best_global[1]}")

# top candidatos de un muestreo final
results=[]
random.seed(999)
for _ in range(60):
    letters=AZ[:]; random.shuffle(letters)
    m=dict(zip(sym,letters)); results.append((score_text(decode(m)), decode(m)))
results.sort(reverse=True)
print("\n--- top 5 de muestreo aleatorio ---")
for s,t in results[:5]:
    print(f"  [{s:.1f}] {t}")

# ---------- probar contra oraculos ----------
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: d=f.read().strip()
    if d.startswith(b"Salted__"): return d
    try:
        x=base64.b64decode(d)
        if x.startswith(b"Salted__"): return x
    except Exception: pass
    return d
def evp(pw,salt,md='md5'):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b""; kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw); h.update(salt); dtmp=h.digest(); kiv+=dtmp
    return kiv[:32],kiv[32:48]
def ratio(x): return sum(1 for c in x if 32<=c<=126 or c in (10,13))/max(1,len(x))

oracles={n:load_o(f) for n,f in [("salph","ct_salphaseion.txt"),
                                 ("p32","ct_p32_trailing.txt"),
                                 ("cosmic","ct_cosmic.txt")]}
hits=0
cands = [best_global[1]] + [t for _,t in results[:10]]
for text in cands:
    for form in {text, text.lower(), hashlib.sha256(text.encode()).hexdigest()}:
        for oname,oracle in oracles.items():
            salt=oracle[8:16]; ct=oracle[16:]
            for md in ("md5","sha256"):
                key,iv=evp(form,salt,md)
                try:
                    dec=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
                    pt=dec.update(ct)+dec.finalize()
                except Exception: continue
                pad=pt[-1]
                if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
                if len(pt)>8 and ratio(pt)>0.85:
                    print(f"\n*** HIT {oname} [{text[:30]}] {pt[:250]!r}")
                    hits+=1
print(f"\nTOTAL HITS: {hits}")
