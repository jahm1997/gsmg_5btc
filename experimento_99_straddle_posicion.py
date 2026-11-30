#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 99:
 A) abba1 como mascara de straddle POR POSICION sobre los 104 digitos.
 B) permutaciones de los streams sel_a / sel_b antes del decode VIC.
 Score por palabras + test contra los 3 oraculos.
"""
import hashlib, base64, os, json, itertools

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

def decode_pos(d, mask, straddle_char):
    """Straddle determinado por POSICION: si mask[i]==straddle_char -> consume 2 digitos."""
    out=[]; i=0
    while i<len(d):
        if i < len(mask) and mask[i]==straddle_char and i+1<len(d):
            out.append(tab.get(d[i:i+2],'?')); i+=2
        else:
            out.append(tab.get(d[i],'?')); i+=1
    return ''.join(out)

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
tail_digits = "".join(inv.get(c,'') for c in tail_64)
abba1 = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))["abba1"]

sel_a = "".join(tail_digits[i] for i,c in enumerate(abba1) if c=='a')
sel_b = "".join(tail_digits[i] for i,c in enumerate(abba1) if c=='b')

WORDS = ["THE","YOU","WON","RABBIT","RAB","YIN","YANG","HALF","BETTER","ONE","KEY",
         "AND","FOR","NOT","ALL","ARE","WITH","THIS","THAT","FIND","LOOK","SALVATION",
         "LOVE","LUCY","GSMG","BUILD","HELP","SEED","PLANTED","WHO","WHAT","WHERE",
         "RABBIT","CONEJO","WHITE","ALICE","DOWN","HOLE"]
def score(t):
    return sum(1 for w in WORDS if w in t)

cands={}
# A) straddle por posicion
for mname, mask in (("abba1",abba1),("abba1_rev",abba1[::-1]),
                    ("abba1_inv",''.join('b' if c=='a' else 'a' for c in abba1))):
    for sc_ in ('a','b'):
        cands[f"pos:{mname}:{sc_}"] = decode_pos(tail_digits, mask, sc_)

# B) permutaciones de streams
streams = {
    "a": sel_a, "b": sel_b,
    "a+b": sel_a+sel_b, "b+a": sel_b+sel_a,
    "rev_a": sel_a[::-1], "rev_b": sel_b[::-1],
    "rev_a+b": sel_a[::-1]+sel_b, "a+rev_b": sel_a+sel_b[::-1],
}
# intercalados
zipper_ab = ''.join(x+y for x,y in itertools.zip_longest(sel_a,sel_b,fillvalue=''))
zipper_ba = ''.join(y+x for x,y in itertools.zip_longest(sel_a,sel_b,fillvalue=''))
streams["zip_ab"]=zipper_ab; streams["zip_ba"]=zipper_ba

for sname,v in streams.items():
    cands[f"stream:{sname}"] = decode_vic(v)

# C) tambien decode completo de 104 digitos
cands["full_104"] = decode_vic(tail_digits)

print(f"Candidatos: {len(cands)}")
ranked=[]
seen=set()
for name,v in cands.items():
    if v in seen: continue
    seen.add(v); ranked.append((score(v),name,v))
ranked.sort(reverse=True)
print("--- top 12 ---")
for sc,name,v in ranked[:12]:
    print(f"[{sc}] {name:26} -> {v[:90]}")

# D) test contra oraculos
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
    for form in (v, v.lower(), ''.join(c for c in v if c.isalpha())):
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
                    print(f"\n*** HIT {oname} [{name}] [{md}] {pt[:200]!r}")
                    hits+=1
print(f"\nTOTAL HITS: {hits} | formas probadas: {tested}")
