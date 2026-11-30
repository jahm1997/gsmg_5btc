# -*- coding: utf-8 -*-
"""Exp 333 (IDEA 3) - el PRIMER verso del poema, el unico sin usar.
  "Roses are White but often Red. / Yellow has a number and so does Blue.
   Go back to the first puzzle piece without further ado."
Lectura: el codigo de resistencias NO da numero solo al amarillo y al azul, se lo da
a los CUATRO colores del tablero: negro=0, amarillo=4, azul=6, BLANCO=9.
Y el primer verso dice que el blanco "a menudo es rojo" -> rojo=2: una SEGUNDA alfabeto
con blanco=2. Mas los conteos de la primera pieza (1 negra, 3 azules, 4 rojas).
Oraculo no-texto calibrado + control plantado."""
import base64,collections,hashlib,json,math,os,random,statistics,sys,time
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
B_=os.path.dirname(os.path.abspath(__file__))
from PIL import Image
im=Image.open(os.path.join(B_,'puzzle.png')).convert('RGB'); px=im.load(); W,H=im.size; TOP=1047
cw,ch=W/14,TOP/14
def may(r,c):
    k=collections.Counter()
    for y in range(int(r*ch),int((r+1)*ch)):
        for x in range(int(c*cw),int((c+1)*cw)): k[px[x,y]]+=1
    return k.most_common(1)[0][0]
G={(r,c):may(r,c) for r in range(14) for c in range(14)}
NEG=(0,0,0);BLA=(255,255,255);AZU=(63,72,204);AMA=(255,242,0);FEF=(254,254,254)
def espiral():
    t,b,l,r=0,13,0,13;o=[]
    while t<=b and l<=r:
        o+=[(rr,l) for rr in range(t,b+1)]; o+=[(b,c) for c in range(l+1,r+1)]
        if l<r: o+=[(rr,r) for rr in range(b-1,t-1,-1)]
        if t<b: o+=[(t,c) for c in range(r-1,l,-1)]
        t+=1;b-=1;l+=1;r-=1
    return o
sp=espiral(); nuc={(6,6),(6,7),(7,6),(7,7)}
filas=[(r,c) for r in range(14) for c in range(14)]
cols=[(r,c) for c in range(14) for r in range(14)]
def load(f):
    b=base64.b64decode(b''.join(open(os.path.join(B_,f),'rb').read().split())); return b[8:16],b[16:]
def unpad(p):
    n=p[-1] if p else 0
    return p[:-n] if 1<=n<=16 and p[-n:]==bytes([n])*n else None
def racha(b):
    m=c=0
    for x in b:
        if 32<=x<=126 or x in (9,10,13): c+=1; m=max(m,c)
        else: c=0
    return m
def ent(b):
    if not b: return 0
    k=collections.Counter(b); n=len(b)
    return -sum((v/n)*math.log2(v/n) for v in k.values())
MG=[(b'\x89PNG','PNG'),(b'GIF8','GIF'),(b'\xff\xd8\xff','JPEG'),(b'%PDF','PDF'),(b'PK\x03\x04','ZIP'),(b'Salted__','anidado')]
U={}
def cal(n,m=4000):
    r=random.Random(333); e=[];d=[]
    for _ in range(m):
        b=bytes(r.getrandbits(8) for _ in range(n)); e.append(ent(b)); d.append(len(set(b)))
    return (statistics.mean(e)-6*statistics.pstdev(e),statistics.mean(d)-6*statistics.pstdev(d))
def orac(b):
    r=[m[1] for m in MG if b.startswith(m[0])]
    L=len(b)
    if L not in U: U[L]=cal(L)
    a,c=U[L]
    if ent(b)<a: r.append('ENT')
    if len(set(b))<c: r.append('DIST')
    if racha(b)>=24: r.append('RACHA')
    return r
def evp(pw,s,md='sha256'):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.sha256 if md=='sha256' else hashlib.md5
    d=b'';o=b''
    while len(o)<48: d=dg(d+pw+s).digest(); o+=d
    return o[:32],o[32:48]
def dec(k,iv,ct): return Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor().update(ct)

P=set()
ALF={'blanco9':{NEG:0,BLA:9,AZU:6,AMA:4,FEF:9},
     'blanco2':{NEG:0,BLA:2,AZU:6,AMA:4,FEF:2},   # "but often Red" -> rojo=2
     'fef_rojo':{NEG:0,BLA:9,AZU:6,AMA:4,FEF:2},  # solo el FEFEFE es "rojo"
     'tarjetas':{NEG:1,BLA:4,AZU:3,AMA:0,FEF:4}}  # conteos de la primera pieza
for an,V in ALF.items():
    for on,orden in (('esp',sp),('fil',filas),('col',cols)):
        for incl,nom in ((False,'192'),(True,'196')):
            seq=[p for p in orden if incl or p not in nuc]
            s=''.join(str(V[G[p]]) for p in seq)
            P.add(s); P.add(s[::-1])
        tot=sum(V[G[p]] for p in orden)
        P.add(str(tot))
    cnt=collections.Counter(G.values())
    P.add(str(sum(n*V[c] for c,n in cnt.items())))
P|={'900','891','765','90','36','7659036','765_90_36','134','143','1','3','4',
    '09649','0469','9640','blancoesrojo','rosesarewhitebutoftenred'}
P={p for p in P if p and len(p)<=600}
MSL='6108766549978798108108736759668'; LW='ciaobellao'
C=set()
for p in P:
    C.add(p)
    for s in ('','_','-'):
        C.add(s.join([p,MSL,LW]))
        for y in ('479484','484479','963'): C.add(s.join([y,MSL,LW,p]))
C=sorted(C)
print('alfabetos %d · piezas %d -> candidatos %d'%(len(ALF),len(P),len(C)))
T={k:load(f) for f,k in [('ct_cosmic.txt','cosmic'),('ct_salphaseion.txt','salph_inner'),('ct_p32_trailing.txt','p32_trailing')]}
bm=bytearray()
for y in range(32):
    for x in range(32): bm.append(0xFF if (x-16)**2+(y-16)**2<200 else 0)
cs=bytes.fromhex('0011223344556677'); k,iv=evp(hashlib.sha256(C[len(C)//2].encode()).hexdigest(),cs)
pad=16-len(bm)%16
e=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).encryptor()
T['CONTROL']=(cs,e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())
for kk,(s_,c_) in T.items(): U.setdefault(len(c_),cal(len(c_)))
HX=("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
    "6854")
FEN="B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok=0
for f,a in [("ct_phase2.txt","causality"),("ct_phase3.txt","causalitySafenetLunaHSM11110"+HX+FEN),
            ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple")]:
    s,ct=load(f); k,iv=evp(hashlib.sha256(a.encode()).hexdigest(),s)
    c=unpad(dec(k,iv,ct)); ok+=bool(orac(c) if c else [])
print('controles reales: %d/3'%ok); assert ok==3
nd=np_=0; hits=[]; vis=False; t=time.time()
for r in C:
    h=hashlib.sha256(r.encode()).hexdigest()
    for pw in (h,h.upper(),r):
        for md in ('sha256','md5'):
            for nom,(s,ct) in T.items():
                k,iv=evp(pw,s,md); nd+=1
                c=unpad(dec(k,iv,ct))
                if not c: continue
                np_+=1
                z=orac(c)
                if z:
                    if nom=='CONTROL': vis=True
                    else: hits.append((nom,r[:55],md,z,c[:60]))
print('descifrados %d | padding-ok %d (esp ~%.0f)'%(nd,np_,nd/256))
print('control visto:',vis); print('ACIERTOS REALES: %d'%len(hits))
for x in hits[:15]: print('  ',x)
print('%.1fs'%(time.time()-t))
