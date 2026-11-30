# -*- coding: utf-8 -*-
"""
Exp 329 - EL NIDO COMO DATO: las 37 subceldas del conejo contra los candados.

Poema del autor #1710: "It might have shown you only one door, beware that the
rabbits nest may contain a whole lot more."
La "unica puerta" = la URL (verificado: 191/192 celdas se reconstruyen de ella).
El "mucho mas" = la capa 70x70, que NO esta determinada por la URL.

Extraccion canonica (Exp 328): 37 subceldas NEGRAS, todas sobre celdas BLANCAS,
tocando 7 celdas: (6,6) (6,7) (7,6) (7,7) (7,8) (7,9) (8,6) — el nucleo 2x2 entero.
Oraculo no-texto calibrado + controles.
"""
import base64, collections, hashlib, json, math, os, random, statistics, sys, time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
BASE=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(os.path.join(BASE,'nido_conejo_canonico.json')))
SUB=[tuple(p) for p in D['subceldas']]; BITS=D['bits']; r0,c0,r1,c1=D['caja']
print('nido: %d subceldas, caja %dx%d, %d bits'%(len(SUB),r1-r0+1,c1-c0+1,len(BITS)))

def load(f):
    b=base64.b64decode(b''.join(open(os.path.join(BASE,f),'rb').read().split()))
    return b[8:16],b[16:]
def unpad(pt):
    p=pt[-1] if pt else 0
    return pt[:-p] if 1<=p<=16 and pt[-p:]==bytes([p])*p else None
def racha(b):
    best=cur=0
    for c in b:
        if 32<=c<=126 or c in (9,10,13): cur+=1; best=max(best,cur)
        else: cur=0
    return best
def entropia(b):
    if not b: return 0
    k=collections.Counter(b); n=len(b)
    return -sum((v/n)*math.log2(v/n) for v in k.values())
MAGIC=[(b'\x89PNG','PNG'),(b'GIF8','GIF'),(b'\xff\xd8\xff','JPEG'),(b'%PDF','PDF'),
       (b'PK\x03\x04','ZIP'),(b'Salted__','anidado'),(b'\x1f\x8b','GZIP')]
UMBRAL={}
def calibrar(n,m=4000):
    rnd=random.Random(329); es=[];ds=[]
    for _ in range(m):
        b=bytes(rnd.getrandbits(8) for _ in range(n))
        es.append(entropia(b)); ds.append(len(set(b)))
    return (statistics.mean(es)-6*statistics.pstdev(es),
            statistics.mean(ds)-6*statistics.pstdev(ds))
def oraculo(b):
    r=[m[1] for m in MAGIC if b.startswith(m[0])]
    L=len(b)
    if L not in UMBRAL: UMBRAL[L]=calibrar(L)
    emin,dmin=UMBRAL[L]
    if entropia(b)<emin: r.append('ENT')
    if len(set(b))<dmin: r.append('DIST')
    if racha(b)>=24: r.append('RACHA=%d'%racha(b))
    return r
def evp(pw,salt,md='sha256',kl=32,il=16):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.sha256 if md=='sha256' else hashlib.md5
    d=b'';out=b''
    while len(out)<kl+il: d=dg(d+pw+salt).digest(); out+=d
    return out[:kl],out[kl:kl+il]
def dec(k,iv,ct):
    return Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor().update(ct)

print('\n=== A. LECTURA DIRECTA DE LOS 182 BITS ===');
def aascii(bits):
    out=[]
    for off in range(8):
        s=bits[off:]
        for w in (7,8):
            ch=[s[i:i+w] for i in range(0,len(s)-w+1,w)]
            t=''.join(chr(int(x,2)) for x in ch)
            pr=sum(1 for c in t if 32<=ord(c)<=126)/max(1,len(t))
            out.append((off,w,pr,t))
    return out
mejor=sorted(aascii(BITS),key=lambda x:-x[2])[:4]
for off,w,pr,t in mejor:
    print('  off=%d w=%d imprimible=%.2f  %r'%(off,w,pr,t[:40]))
inv=''.join('1' if c=='0' else '0' for c in BITS)
m2=sorted(aascii(inv),key=lambda x:-x[2])[:2]
for off,w,pr,t in m2:
    print('  INVERTIDO off=%d w=%d imprimible=%.2f  %r'%(off,w,pr,t[:40]))
print('  (el azar da ~0.37 imprimible; nada de esto es texto)')

print('\n=== B. CANDIDATOS DERIVADOS ===')
fm=[r*70+c for r,c in SUB]
cm=sorted(c*70+r for r,c in SUB)
loc=[(r%5)*5+(c%5) for r,c in SUB]
celdas=sorted({(r//5,c//5) for r,c in SUB})
P=set()
P.add(BITS); P.add(inv); P.add(str(int(BITS,2))); P.add(hex(int(BITS,2))[2:])
P.add(''.join(map(str,fm))); P.add(','.join(map(str,fm)))
P.add(''.join(map(str,cm))); P.add(','.join(map(str,cm)))
P.add(''.join('%d%d'%(r,c) for r,c in SUB))
P.add(''.join('%02d%02d'%(r,c) for r,c in SUB))
P.add(''.join(map(str,loc)))
P.add(''.join('%d%d'%t for t in celdas))
P.add(str(len(SUB))); P.add('37'); P.add('44'); P.add('7')
P.add(''.join('1' if (r,c) in set(SUB) else '0' for r in range(70) for c in range(70)))
# la caja por columnas
P.add(''.join('1' if (r,c) in set(SUB) else '0' for c in range(c0,c1+1) for r in range(r0,r1+1)))
# sumas
P.add(str(sum(fm))); P.add(str(sum(r for r,c in SUB))); P.add(str(sum(c for r,c in SUB)))
P.add('rabbitsnest'); P.add('therabbitsnest'); P.add('nest')
MSL='6108766549978798108108736759668'; LW='ciaobellao'
YBP=['479484','484479','963','479','484']
cands=set()
for p in P:
    if not p: continue
    cands.add(p)
    for s in ('','_','-'):
        cands.add(s.join([p,MSL,LW]))
        for y in YBP: cands.add(s.join([y,MSL,LW,p]))
cands=sorted(c for c in cands if 2<=len(c)<=600)
print('  piezas: %d  candidatos: %d'%(len(P),len(cands)))

T={n:load(f) for f,n in [('ct_cosmic.txt','cosmic'),('ct_salphaseion.txt','salph_inner'),
                         ('ct_p32_trailing.txt','p32_trailing')]}
bm=bytearray()
for y in range(32):
    for x in range(32): bm.append(0xFF if (x-16)**2+(y-16)**2<200 else 0)
cs=bytes.fromhex('0011223344556677'); cstr=cands[len(cands)//2]
k,iv=evp(hashlib.sha256(cstr.encode()).hexdigest(),cs); pad=16-len(bm)%16
e=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).encryptor()
T['CONTROL']=(cs,e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())
for n,(s_,c_) in T.items(): UMBRAL.setdefault(len(c_),calibrar(len(c_)))
HEXP=("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
      "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
      "6854")
FEN="B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok=0
for f,a,n in [("ct_phase2.txt","causality","f2"),("ct_phase3.txt","causalitySafenetLunaHSM11110"+HEXP+FEN,"f3"),
              ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","f32")]:
    salt,ct=load(f); k,iv=evp(hashlib.sha256(a.encode()).hexdigest(),salt)
    c=unpad(dec(k,iv,ct)); ok+=bool(oraculo(c) if c else [])
print('  controles reales vistos: %d/3'%ok); assert ok==3

print('\n=== C. BARRIDO ===')
nd=npd=0; hits=[]; visto=False; t0=time.time()
for r in cands:
    h=hashlib.sha256(r.encode()).hexdigest()
    for pw in (h,h.upper(),r):
        for md in ('sha256','md5'):
            for nom,(salt,ct) in T.items():
                k,iv=evp(pw,salt,md); nd+=1
                c=unpad(dec(k,iv,ct))
                if not c: continue
                npd+=1
                raz=oraculo(c)
                if raz:
                    if nom=='CONTROL': visto=True
                    else: hits.append((nom,r[:60],md,raz,c[:70]))
print('  descifrados: %d | padding-ok: %d (esperados ~%.0f)'%(nd,npd,nd/256))
print('  control visto: %s'%visto)
print('  ACIERTOS REALES: %d'%len(hits))
for x in hits[:20]: print('   ',x)
print('  %.1fs'%(time.time()-t0))
