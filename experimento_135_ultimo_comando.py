#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 135: 'our first hint is your last command'.
Todas las cadenas que el autor 'concibio', hasheadas con la convencion validada
(mayusculas, sin espacios ni puntuacion), y probadas como password.
"""
import base64, hashlib, os, json, re, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi,abba1,faed=d["dbbi"],d["abba1"],d["faed"]
ADDR="1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
IMG="GSMGIO5BTCPUZZLECHALLENGE"
POEM=("Roses are White but often Red. Yellow has a number and so does Blue. "
      "Go back to the first puzzle piece without further ado. "
      "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. "
      "Hush hush.")
POEM2=("Roses are White but often Red. Yellow has a number and so does Blue. "
       "Go back to the first puzzle piece without further ado.")
CID="QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK"

def N(s, mode="alnum_upper"):
    if mode=="alnum_upper": return re.sub(r'[^A-Z0-9]','',s.upper())
    if mode=="alnum_lower": return re.sub(r'[^a-z0-9]','',s.lower())
    if mode=="upper": return s.upper()
    if mode=="lower": return s.lower()
    if mode=="raw": return s
    return s

def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':load_o("ct_salphaseion.txt"),'p32':load_o("ct_p32_trailing.txt"),'cosmic':load_o("ct_cosmic.txt")}
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
def evp(pw,salt,md):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))
hits=0
def dec(o,pw,label):
    global hits
    salt=o[8:16]; ct=o[16:]
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            dd=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dd.update(ct)+dd.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.85:
            print(f"\n*** HIT {label} [{md}] {pt[:250]!r}")
            hits+=1

seg1="agda"+"faoaheieecgghgicbbhcgbehc"+"fcoabicfdhhcdbbcagbdaiobbgbeadedde"
seg2="cfobfdhgdobdgooiigdocadoofidh"
FRASE="shabefourfirsthintisyourlastcommand"

base={
 "IMG+ADDR": IMG+ADDR,
 "POEM_full": POEM,
 "POEM_short": POEM2,
 "POEM_nohush": POEM.replace("Hush hush.",""),
 "HASHTHETEXT": "HASHTHETEXT",
 "CONTENTID": CID,
 "coords": "-41,-17",
 "coords2": "4117",
 "puzzlepiece": "puzzlepiece.mp3",
 "FRASE": FRASE,
 "sopa_full": dbbi+abba1+faed+seg1+seg2+FRASE,
 "dbbi": dbbi, "abba1": abba1, "faed": faed,
 "seg1_dec": "lastwordsbeforearchichoice",
 "seg2_dec": "thispassword",
 "matrixsumlist": "matrixsumlist",
}
# combinaciones
combos=dict(base)
items=list(base.items())
for (n1,v1),(n2,v2) in itertools.combinations(items,2):
    if n1 in ("dbbi","faed","sopa_full") or n2 in ("dbbi","faed","sopa_full"): continue
    combos[f"{n1}+{n2}"]=v1+v2

print(f"cadenas: {len(combos)}")
n=0
for name,s in combos.items():
    for mode in ("alnum_upper","alnum_lower","upper","lower","raw"):
        t=N(s,mode)
        if not t: continue
        for pw in (hashlib.sha256(t.encode()).hexdigest(), t):
            n+=1
            for oname,o in orc.items():
                dec(o,pw,f"{oname}|{name[:28]}|{mode}")
print(f"probadas {n} x 3 oraculos")
print("HITS:",hits)
