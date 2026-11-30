#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 98: Beaufort / Vigenere con las claves de la Fase 3.2 sobre el texto RAB.
Claves: THEMATRIXHASYOU, FUBCDORA, ORACLEQUEEN, THINGKYMVPS, CAUSALITY, SAFENET...
Alfabeto A-Z y alfabeto VIC. Score por palabras inglesas + test contra oraculos.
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
abba1 = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))["abba1"]
sel_a = "".join(tail_digits[i] for i,c in enumerate(abba1) if c=='a')
RAB = decode_vic(sel_a)          # .RABNARVODNHUBYAXVA.KDNXUORA.CNBOA
print("RAB text:", RAB)

AZ  = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VIC = "FUBCDORALETHINGKYMVPSJQZXW"

def cipher(text, key, alpha, mode):
    idx={c:i for i,c in enumerate(alpha)}
    k=[idx[c] for c in key.upper() if c in idx]
    if not k: return text
    out=[]
    for i,ch in enumerate(text):
        if ch not in idx:
            out.append(ch); continue
        c=idx[ch]; kk=k[i%len(k)]
        if mode=="beau": p=(kk-c)%len(alpha)
        elif mode=="vig": p=(c-kk)%len(alpha)
        else: p=(c+kk)%len(alpha)
        out.append(alpha[p])
    return ''.join(out)

keys = ["THEMATRIXHASYOU","FUBCDORA","FUBCDORA.LETHINGKYMVPS.JQZXW","ORACLEQUEEN",
        "THINGKYMVPS","CAUSALITY","SAFENET","LUNA","HSM","11110","THEONE","YINYANG",
        "RABBIT","LUCY","SALVATION","THIS PASSWORD","ENTER","MATRIX","NEO","ORACLE",
        "KEYMAKER","MEROVINGIAN","ARCHITECT"]

WORDS = ["THE","YOU","WON","RABBIT","RAB","YIN","YANG","HALF","BETTER","ONE","KEY",
         "AND","FOR","NOT","ALL","ARE","WITH","THIS","THAT","FIND","LOOK","SALVATION",
         "LOVE","LUCY","GSMG","BUILD","HELP","SEED","PLANTED","WHO","WHAT","WHERE"]

def score(t):
    return sum(1 for w in WORDS if w in t)

cands = {}
letters_only = ''.join(c for c in RAB if c.isalpha())
for k in keys:
    for alpha,aname in ((AZ,"AZ"),(VIC,"VIC")):
        for mode in ("beau","vig","sum"):
            cands[f"{mode}:{k}:{aname}"] = cipher(letters_only, k, alpha, mode)
            cands[f"{mode}:{k}:{aname}:resto"] = cipher(letters_only[3:], k, alpha, mode)

# agrupar
best=[]
seen=set()
for name,v in cands.items():
    if v in seen: continue
    seen.add(v)
    sc=score(v)
    best.append((sc,name,v))
best.sort(reverse=True)

print(f"\nVariantes: {len(best)}")
print("--- top 15 por palabras inglesas ---")
for sc,name,v in best[:15]:
    print(f"[{sc}] {name:40} -> {v}")

# probar contra oraculos los que puntuen y tambien todos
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
hits=0
for sc,name,v in best:
    for form in (v, v.lower(), ''.join(c for c in v if c.isalpha())):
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
                    print(f"\n*** HIT {oname} [{name}] [{md}] {pt[:200]!r}")
                    hits+=1
print(f"\nTOTAL HITS: {hits}")
