# -*- coding: utf-8 -*-
"""Exp 331 (IDEA 1) - el libro "Cosmic Duality" con sus metadatos VERIFICADOS.
El Exp 160 probo ISBNs que NO son del libro: 080947535X / 9780809475353 /
0809475368 / 9780809475360 -> Open Library devuelve 404 para los cuatro.
El real, verificado en archive.org/details/cosmicdualitymys0000time:
   ISBN 0809465175 / 9780809465170 · 146 paginas · OCLC 1280828379
   ARK ark:/13960/t8fg63c28 · OL26821796M / OL19366271W / OL16034407W
Oraculo no-texto calibrado + control plantado."""
import base64,collections,hashlib,math,os,random,statistics,sys,time
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
B=os.path.dirname(os.path.abspath(__file__))
def load(f):
    b=base64.b64decode(b''.join(open(os.path.join(B,f),'rb').read().split())); return b[8:16],b[16:]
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
    r=random.Random(331); e=[];d=[]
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

ISBN=['0809465175','9780809465170','080946517-5','978-0-8094-6517-0']
OTROS=['146','1280828379','t8fg63c28','ark:/13960/t8fg63c28','OL26821796M','OL19366271W',
       'OL16034407W','cosmicdualitymys0000time','cosmicduality00time','1991',
       'polarity','dualism','polaritydualism','mysteriesoftheunknown','cosmicduality',
       'cosmicdualitymysteriesoftheunknown','timelife','timelifebooks']
CAP=['theprimaldivision','forcesinthebalance','danceoftheopposites','thetwowhoareone',
     'aworldofopposingforces',
     'theprimaldivisionforcesinthebalancedanceoftheoppositesthetwowhoareone']
P=set(ISBN)|set(OTROS)|set(CAP)
for i in ISBN:
    P.add(i+'1991'); P.add('1991'+i); P.add(i+'146'); P.add('146'+i)
P|={p.upper() for p in list(P) if p.isalpha()}
MSL='6108766549978798108108736759668'; LW='ciaobellao'
C=set()
for p in P:
    if not p: continue
    C.add(p)
    for s in ('','_','-'):
        C.add(s.join([p,MSL,LW]))
        for y in ('479484','484479','963'): C.add(s.join([y,MSL,LW,p]))
C=sorted(C)
print('piezas %d -> candidatos %d'%(len(P),len(C)))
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
