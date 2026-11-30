# -*- coding: utf-8 -*-
"""
Exp 325 (el "173" de jahm1997, Opcion A) - "Yellow has a number and so does Blue"
pista #1710 del autor (2020-01-14), el poema. Es la unica incognita que queda:
el VALOR de yellowblueprimes.

HALLAZGO PREVIO QUE CIERRA UNA RAMA ENTERA (medido, ver arriba en el informe):
los colores reales del dibujo son amarillo #FFF200, azul #3F48CC y el rojo de la
linea #ED1C24 -> LAS TRES son muestras POR DEFECTO de la paleta de MS Paint.
El autor pinto con Paint y uso los botones. Luego los RGB NO son numeros elegidos:
la lectura "el numero es su valor RGB" queda muerta sin necesidad de barrerla.

Aqui se barren las lecturas que SI pueden llevar numero: los sistemas culturales
externos donde cada color tiene un numero (ley del metodo del autor), mas las
lecturas internas del tablero.
Oraculo no-texto. Controles: 3 candados resueltos + plantado.
"""
import base64, collections, hashlib, math, os, random, statistics, sys, time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
BASE=os.path.dirname(os.path.abspath(__file__))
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
    c=collections.Counter(b); n=len(b)
    return -sum((v/n)*math.log2(v/n) for v in c.values())
MAGIC=[(b'\x89PNG','PNG'),(b'GIF8','GIF'),(b'\xff\xd8\xff','JPEG'),(b'BM','BMP'),
       (b'%PDF','PDF'),(b'PK\x03\x04','ZIP'),(b'Salted__','anidado'),(b'\x1f\x8b','GZIP')]
UMBRAL={}
def calibrar(n,m=4000):
    rnd=random.Random(325); es=[];ds=[]
    for _ in range(m):
        b=bytes(rnd.getrandbits(8) for _ in range(n))
        es.append(entropia(b)); ds.append(len(set(b)))
    return (statistics.mean(es)-6*statistics.pstdev(es),
            statistics.mean(ds)-6*statistics.pstdev(ds))
def oraculo(b):
    r=[]
    for m,nm in MAGIC:
        if not b.startswith(m): continue
        if nm=='BMP':
            import struct
            if len(b)<14 or struct.unpack('<I',b[2:6])[0]!=len(b): continue
        r.append('MAGIC:'+nm)
    L=len(b)
    if L not in UMBRAL: UMBRAL[L]=calibrar(L)
    emin,dmin=UMBRAL[L]
    e=entropia(b); d=len(set(b))
    if e<emin: r.append('ENT=%.2f'%e)
    if d<dmin: r.append('DIST=%d'%d)
    ra=racha(b)
    if ra>=24: r.append('RACHA=%d'%ra)
    return r
def evp(pw,salt,md='sha256',kl=32,il=16):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.sha256 if md=='sha256' else hashlib.md5
    d=b'';out=b''
    while len(out)<kl+il: d=dg(d+pw+salt).digest(); out+=d
    return out[:kl],out[kl:kl+il]
def dec(k,iv,ct):
    return Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor().update(ct)

print('='*78); print('CONTROLES'); print('='*78)
HEXP=("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
      "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
      "6854")
FEN="B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok=0
for f,a,n in [("ct_phase2.txt","causality","fase 2"),
              ("ct_phase3.txt","causalitySafenetLunaHSM11110"+HEXP+FEN,"fase 3"),
              ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","fase 3.2")]:
    salt,ct=load(f); k,iv=evp(hashlib.sha256(a.encode()).hexdigest(),salt)
    c=unpad(dec(k,iv,ct)); r=oraculo(c) if c else []
    print('  [%s] %-9s %s'%('OK' if r else 'FALLA',n,r)); ok+=bool(r)
assert ok==3

# ---- sistemas culturales donde cada color lleva numero  (amarillo, azul)
SIST={
 'resistencias':      (4,6),     # codigo de colores electronico (ya probado antes)
 'snooker':           (2,5),
 'billar_lisas':      (1,2),
 'billar_rayadas':    (9,10),
 'arcoiris_ROYGBIV':  (3,5),
 'chakras':           (3,5),
 'anillos_olimpicos': (3,1),     # orden azul,amarillo,negro,verde,rojo
 'cmyk':              (2,4),     # C1 M2 Y3 K4 -> amarillo 3 ... variante
 'rgb_orden':         (0,3),
 'semaforo':          (2,0),
 'cinturones_judo':   (3,4),
 'mahjong':           (0,0),
 'tablero_cuentas':   (9,15),    # las propias celdas
 'sumas_primos':      (479,484), # la particion derivada de jahm1997
 'primos_4_6':        (7,13),    # 4.o y 6.o primo (resistencias -> primos)
 'ulam':              (0,0),
}
SIST={k:v for k,v in SIST.items() if v!=(0,0)}
PRY='112329476167737989'           # primos de las amarillas concatenados
PRB='23571317193137414353597183'   # primos de las azules concatenados
piezas=set()
for nom,(y,b) in SIST.items():
    for a_,b_ in ((y,b),(b,y)):
        for s in ('','-','_',' ',','):
            piezas.add('%d%s%d'%(a_,s,b_))
        piezas.add(str(a_*b_)); piezas.add(str(a_+b_))
piezas |= {PRY+PRB, PRB+PRY, PRY, PRB, '479484','484479','963',
           '9_15','15_9','915','159','yellowblueprimes',
           'fff2003f48cc','3f48ccfff200','FFF2003F48CC','16773632','4147916',
           '16773632_4147916','2554247','2552420','6372204','255242063722204'}
piezas={p for p in piezas if p}
MSL='6108766549978798108108736759668'; LW='ciaobellao'
cands=set()
for p in piezas:
    cands.add(p)
    for s in ('','_','-'):
        cands.add(s.join([p,MSL,LW])); cands.add(s.join([MSL,LW,p]))
        cands.add(s.join([p,MSL,LW,'yinyang']))
cands=sorted(cands)
print('\n  sistemas color->numero: %d | piezas: %d | candidatos: %d'%(len(SIST),len(piezas),len(cands)))
print('  (los RGB van incluidos solo para dejar constancia; la rama esta muerta por Paint)')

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

print('\n'+'='*78); print('BARRIDO'); print('='*78)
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
