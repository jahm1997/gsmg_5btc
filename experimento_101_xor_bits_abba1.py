#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 101: combinacion a nivel de BIT entre tail_digits (104) y abba1 (104).
Genera 104 bits -> 13 bytes -> ASCII, con XOR/AND/OR/XNOR y varias reglas
de conversion digito->bit. Imprime TODO lo generado (transparencia) y prueba oraculos.
"""
import hashlib, base64, os, json

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

inv = {'F':'0','U':'2','B':'3','C':'5','D':'6','O':'7','R':'8','A':'9',
       'L':'11','E':'12','T':'13','H':'14','I':'15','N':'16','G':'17','K':'18','Y':'19',
       'M':'40','V':'41','P':'42','S':'43','J':'45','Q':'46','Z':'47','X':'48','W':'49'}

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
tail_digits = "".join(inv.get(c,'') for c in tail_64)
abba1 = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))["abba1"]
A = ''.join('1' if c=='b' else '0' for c in abba1)   # 104 bits = matrixsumlist

def bits_to_ascii(bits, label=""):
    n=len(bits)//8*8
    return ''.join(chr(int(bits[i:i+8],2)) for i in range(0,n,8))

rules = {
    "odd":   lambda d: '1' if int(d)%2 else '0',
    "ge5":   lambda d: '1' if int(d)>=5 else '0',
    "in14":  lambda d: '1' if d in '14' else '0',
    "in2357":lambda d: '1' if d in '2357' else '0',
    "nz":    lambda d: '1' if d!='0' else '0',
    "gt4":   lambda d: '1' if int(d)>4 else '0',
    "le4":   lambda d: '1' if int(d)<=4 else '0',
    "in1":   lambda d: '1' if d=='1' else '0',
    "in4":   lambda d: '1' if d=='4' else '0',
    "in2":   lambda d: '1' if d=='2' else '0',
    "in3":   lambda d: '1' if d=='3' else '0',
    "in5":   lambda d: '1' if d=='5' else '0',
    "in7":   lambda d: '1' if d=='7' else '0',
}

def xor(a,b): return ''.join('1' if x!=y else '0' for x,y in zip(a,b))
def and_(a,b): return ''.join('1' if x=='1' and y=='1' else '0' for x,y in zip(a,b))
def or_(a,b):  return ''.join('1' if x=='1' or y=='1' else '0' for x,y in zip(a,b))
def xnor(a,b): return ''.join('1' if x==y else '0' for x,y in zip(a,b))

print("SANITY abba1 bits ->", repr(bits_to_ascii(A)))
print("\n--- 13 chars por regla (sin combinar) ---")
outs={}
for rname, rule in rules.items():
    bits = ''.join(rule(d) for d in tail_digits)
    txt = bits_to_ascii(bits)
    outs[f"rule:{rname}"] = txt
    print(f"  {rname:8} -> {txt!r}")

print("\n--- combinaciones bit a bit con abba1 ---")
for rname, rule in rules.items():
    bits = ''.join(rule(d) for d in tail_digits)
    for opname, op in (("xor",xor),("and",and_),("or",or_),("xnor",xnor)):
        res = op(bits, A)
        txt = bits_to_ascii(res)
        outs[f"{opname}:{rname}"] = txt
        # imprimir solo si tiene caracteres imprimibles interesantes
        printable = sum(1 for c in txt if 32<=ord(c)<127)
        if printable >= 9:
            print(f"  {opname}:{rname:8} -> {txt!r}  ({printable}/13 imprimibles)")

# probar oraculos con TODO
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
for name,v in outs.items():
    if not v: continue
    for form in {v, v.lower(), hashlib.sha256(v.encode()).hexdigest()}:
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
print(f"\nTOTAL HITS: {hits} | formas: {tested}")
