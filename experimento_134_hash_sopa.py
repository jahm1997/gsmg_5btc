#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 134:
 A) VALIDAR la convencion del autor contra el hash conocido 89727c59...
 B) HASH DE LA SOPA COMPLETA (dbbi+abba1+faed+z+agda+z+cfob+z+shabef+frase)
    con muchas normalizaciones -> password -> probar salph_inner / p32 / cosmic
 C) dbbi -> numeros candidatos para yellowblueprimes
"""
import base64, hashlib, os, json, re, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi,abba1,faed=d["dbbi"],d["abba1"],d["faed"]

TARGET="89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
ADDR="1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

print("=== A) validar convencion ===")
tries={
 "GSMGIO5BTCPUZZLECHALLENGE+addr": "GSMGIO5BTCPUZZLECHALLENGE"+ADDR,
 "con espacios": "GSMG IO 5 BTC PUZZLE CHALLENGE "+ADDR,
 "con newline": "GSMGIO5BTCPUZZLECHALLENGE\n"+ADDR,
 "minusculas": ("GSMGIO5BTCPUZZLECHALLENGE"+ADDR).lower(),
}
for n,s in tries.items():
    h=hashlib.sha256(s.encode()).hexdigest()
    print(f"  {n:32} {'✅ MATCH' if h==TARGET else '✗'}  {h[:16]}")

# ---------- construir la sopa ----------
# segmentos decodificados de la sopa (del README)
agda="agda"+"faoaheieecgghgicbbhcgbehc"+"fcoabicfdhhcdbbcagbdaiobbgbeadedde"
# mejor: la cadena real del README (a..i,o) entre las dos primeras z
SEG1="agda"+"faoaheieecgghgicbbhcgbehc"+"fcoabicfdhhcdbbcagbdaiobbgbeadedde"
SEG2="cfobfdhgdobdgooiigdocadoofidh"
FRASE="shabefourfirsthintisyourlastcommand"

soup_variants={}
raw=dbbi+abba1+faed+"z"+SEG1+"z"+SEG2+"z"+FRASE
soup_variants["sopa_completa"]=raw
soup_variants["sopa_sin_z"]=(dbbi+abba1+faed+SEG1+SEG2+FRASE)
soup_variants["sopa_decodificada"]=(("matrixsumlist")+("lastwordsbeforearchichoice")+("thispassword")+FRASE)
soup_variants["sopa_decodificada2"]=(dbbi+"matrixsumlist"+faed+"lastwordsbeforearchichoice"+"thispassword"+FRASE)
soup_variants["frase"]=FRASE
soup_variants["frase_sola"]="ourfirsthintisyourlastcommand"

def norm(s, mode):
    if mode=="raw": return s
    if mode=="lower": return s.lower()
    if mode=="upper": return s.upper()
    if mode=="alnum_lower": return re.sub(r'[^a-z0-9]','',s.lower())
    if mode=="alnum_upper": return re.sub(r'[^A-Z0-9]','',s.upper())
    if mode=="letters_lower": return re.sub(r'[^a-z]','',s.lower())
    if mode=="z_removed": return s.replace("z","")
    return s

# ---------- oraculos ----------
def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':load_o("ct_salphaseion.txt"),'p32':load_o("ct_p32_trailing.txt"),'cosmic':load_o("ct_cosmic.txt")}
from gsmg_oracle import evaluar_candidato_aes
hits=0
def dec(o,pw,label):
    global hits
    pw_b = pw.encode() if isinstance(pw, str) else pw
    for md in ("md5","sha256"):
        res = evaluar_candidato_aes(o, pw_b, md=md)
        if res and res.get("valido"):
            print(f"\n*** HIT (gsmg_oracle) {label} [{md}] {res}")
            hits+=1

print("\n=== B) hashear la sopa y probar ===")
n=0
for sname,s in soup_variants.items():
    for mode in ("raw","lower","upper","alnum_lower","alnum_upper","letters_lower","z_removed"):
        t=norm(s,mode)
        if not t: continue
        for pw in (hashlib.sha256(t.encode()).hexdigest(),
                   hashlib.sha256(t.encode()).digest().hex(),
                   t):
            n+=1
            for oname,o in orc.items():
                dec(o,pw,f"{oname}|{sname}|{mode}")
print(f"  probadas {n} x 3 oraculos")

# ---------- C) dbbi -> numeros ----------
print("\n=== C) dbbi -> numeros (yellowblueprimes?) ===")
V={'a':1,'b':2,'c':3,'d':4,'e':5,'f':6,'g':7,'h':8,'i':9}
vals=[V[c] for c in dbbi]
num_cands={
 "suma":str(sum(vals)),
 "concat":''.join(str(v) for v in vals),
 "concat_mod":''.join(str(v%2) for v in vals),
 "cuenta_primos":str(sum(1 for v in vals if v in (2,3,5,7))),
 "producto_mod":str(__import__('functools').reduce(lambda a,b:a*b%1000000007,vals)),
 "suma_pares":str(sum(v for v in vals if v%2==0)),
 "suma_impares":str(sum(v for v in vals if v%2==1)),
 "longitud":str(len(dbbi)),
}
for k,v in num_cands.items(): print(f"  {k:16} = {v[:70]}")

yb_variants=["72331477179103127151167191","BYYYBBBYBBB","0x776","23571113171923"]
ml_variants=["6108766549978798108108736759668","610876654997879"]
lw_variants=["lastwordsbeforearchichoice","theone"]
m=0
for yb in yb_variants+list(num_cands.values()):
    for ml in ml_variants:
        for lw in lw_variants:
            for yy in ("thispassword","enter","yinyang","anstoo"):
                for order in itertools.permutations([yb,ml,lw,yy]):
                    concat="".join(order); m+=1
                    pw=hashlib.sha256(concat.encode()).hexdigest()
                    dec(orc['cosmic'],pw,f"cosmic4|{concat[:20]}")
print(f"  cosmic recipe: {m} combinaciones")
print("\nHITS TOTALES:",hits)
