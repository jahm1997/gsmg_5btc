#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 100:
 1) 104 digitos -> 1 bit por digito (varias reglas) -> 13 bytes -> ASCII (13 chars).
    (abba1 ya son los 104 bits ASCII de 'matrixsumlist' = 13 chars, asi que el patron encaja)
 2) sel_b aislado con la tabla completa, con rotaciones y reversos.
 3) corte en posicion 64 (el z) sobre los 104 digitos.
 4) 13 grupos de 8 digitos como numero.
 Todo se puntua por palabras y se prueba contra los 3 oraculos.
"""
import hashlib, base64, os, json

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

inv = {'F':'0','U':'2','B':'3','C':'5','D':'6','O':'7','R':'8','A':'9',
       'L':'11','E':'12','T':'13','H':'14','I':'15','N':'16','G':'17','K':'18','Y':'19',
       'M':'40','V':'41','P':'42','S':'43','J':'45','Q':'46','Z':'47','X':'48','W':'49'}
tab = {'0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A','10':'.',
       '11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
       '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W'}

def decode_vic(d):
    out=[]; i=0
    while i<len(d):
        c=d[i]
        if c in ('1','4') and i+1<len(d):
            out.append(tab.get(d[i:i+2],'?')); i+=2
        else:
            out.append(tab.get(c,'?')); i+=1
    return ''.join(out)

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
tail_digits = "".join(inv.get(c,'') for c in tail_64)
bloques = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
abba1 = bloques["abba1"]
dbbi = bloques["dbbi"]; faed = bloques["faed"]

sel_a = "".join(tail_digits[i] for i,c in enumerate(abba1) if c=='a')
sel_b = "".join(tail_digits[i] for i,c in enumerate(abba1) if c=='b')
print(f"tail_digits={len(tail_digits)}  sel_a={len(sel_a)}  sel_b={len(sel_b)}")

WORDS = ["THE","YOU","WON","RABBIT","RAB","YIN","YANG","HALF","BETTER","ONE","KEY",
         "AND","FOR","NOT","ALL","ARE","WITH","THIS","THAT","FIND","LOOK","SALVATION",
         "LOVE","LUCY","GSMG","BUILD","HELP","SEED","PLANTED","WHO","WHAT","WHERE",
         "CONEJO","WHITE","ALICE","DOWN","HOLE","MATRIX","NEO","ORACLE","ARCHITECT",
         "PRIVATE","ADDRESS","PASSWORD","FOLLOW","RABBIT"]
def score(t):
    return sum(1 for w in WORDS if w in t)

cands = {}
def add(name, text):
    if text: cands[name] = text

# ---------- 1) bit por digito ----------
bit_rules = {
    "odd1":   lambda d: '1' if int(d)%2==1 else '0',
    "odd0":   lambda d: '0' if int(d)%2==1 else '1',
    "ge5":    lambda d: '1' if int(d)>=5 else '0',
    "ge5inv": lambda d: '0' if int(d)>=5 else '1',
    "in14":   lambda d: '1' if d in '14' else '0',
    "in14inv":lambda d: '0' if d in '14' else '1',
    "zero9":  lambda d: '1' if d=='9' else '0',
    "zero0":  lambda d: '1' if d=='0' else '0',
    "prime":  lambda d: '1' if d in '2357' else '0',
    "primeinv":lambda d: '0' if d in '2357' else '1',
}
def bits_to_ascii(bits):
    n = len(bits)//8*8
    out=[]
    for i in range(0,n,8):
        out.append(chr(int(bits[i:i+8],2)))
    return ''.join(out)

# sanity check con abba1 (debe dar matrixsumlist)
ab_bits = ''.join('1' if c=='b' else '0' for c in abba1)
print(f"SANITY abba1 -> {bits_to_ascii(ab_bits)!r} (esperado matrixsumlist)")

for rname, rule in bit_rules.items():
    for src_name, src in (("tail",tail_digits), ("sel_a",sel_a), ("sel_b",sel_b)):
        bits = ''.join(rule(d) for d in src)
        add(f"bit:{rname}:{src_name}", bits_to_ascii(bits))

# ---------- 2) sel_b aislado con rotaciones/reversos ----------
for base_name, src in (("sel_a",sel_a), ("sel_b",sel_b), ("tail",tail_digits)):
    for k in range(10):
        rot = src[k:] + src[:k]
        add(f"rot{k}:{base_name}", decode_vic(rot))
    add(f"rev:{base_name}", decode_vic(src[::-1]))
    add(f"revrot:{base_name}", decode_vic(src[::-1][5:]+src[::-1][:5]))

# ---------- 3) corte en 64 ----------
add("cut64_first", decode_vic(tail_digits[:64]))
add("cut64_last",  decode_vic(tail_digits[64:]))
add("cut64_swap",  decode_vic(tail_digits[64:]+tail_digits[:64]))
for rname, rule in (("odd1",bit_rules["odd1"]),("ge5",bit_rules["ge5"]),("in14",bit_rules["in14"])):
    add(f"cut64_bits_{rname}_first", bits_to_ascii(''.join(rule(d) for d in tail_digits[:64])))
    add(f"cut64_bits_{rname}_last",  bits_to_ascii(''.join(rule(d) for d in tail_digits[64:])))

# ---------- 4) 13 grupos de 8 digitos como numero ----------
groups = [tail_digits[i*8:(i+1)*8] for i in range(13)]
add("g8_decimal", ''.join(chr(int(g)%95+32) for g in groups))
add("g8_mod26", ''.join(chr(int(g)%26+65) for g in groups))
add("g8_mod10", ''.join(str(int(g)%10) for g in groups))

# ---------- ranking + oraculos ----------
ranked=[]
seen=set()
for name,v in cands.items():
    if v in seen or len(v)<3: continue
    seen.add(v); ranked.append((score(v),name,v))
ranked.sort(key=lambda x:(-x[0], -len(x[2])))
print(f"\nCandidatos unicos: {len(ranked)}")
print("--- top 15 por palabras inglesas / explicitud ---")
for sc,name,v in ranked[:15]:
    print(f"[{sc}] {name:28} -> {v[:100]!r}")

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
def evp(pw,salt,md):
    if isinstance(pw,str): pw=pw.encode()
    if isinstance(salt,str): salt=salt.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b""; kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw); h.update(salt); dtmp=h.digest(); kiv+=dtmp
    return kiv[:32],kiv[32:48]
def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))

oracles={n:load_o(f) for n,f in [("salph","ct_salphaseion.txt"),
                                 ("p32","ct_p32_trailing.txt"),
                                 ("cosmic","ct_cosmic.txt")]}
hits=0; tested=0
for sc,name,v in ranked:
    forms=set()
    forms.add(v); forms.add(v.lower())
    forms.add(''.join(c for c in v if c.isalpha()))
    forms.add(hashlib.sha256(v.encode()).hexdigest())
    for form in forms:
        tested+=1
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
                    print(f"\n*** HIT {oname} [{name}] [{md}] {pt[:250]!r}")
                    hits+=1
print(f"\nTOTAL HITS: {hits} | formas probadas: {tested}")
