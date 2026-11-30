# -*- coding: utf-8 -*-
"""
Exp 321 - yinyang NO es ingrediente: el autor dice que es LA FASE SIGUIENTE.

  #39237 (2025-04-28)
    silver_anth: "is yinyang found after decoding an AES ciphertext?"
    Jrk Bgrt   : "It's the next phase, but I await the day someone finally gets there."
  #9599  (2023-08-06) "Once you HIT a 'ying yang', you'll be able to solve it the same day."
  #39224 (2025-04-28) "Did anyone found yingyang? I don't think so... 2 hours max."

El Exp 300 propuso la receta de TRES pero anoto: "la lectura de hit a ying yang como
destino es MIA, el autor no lo dice". Ahora si lo dice. Queda confirmada.

CONSECUENCIA NO EXPLOTADA: si el yinyang es lo que SE VE al abrir, el plano podria NO ser
texto -- un taijitu es una imagen de DOS COLORES. Todos los barridos del corpus exigen
imprimibles (ratio o racha). Un plano binario de 2 colores se habria tirado SIEMPRE.
Oraculo nuevo: bytes distintos, entropia, y magic numbers de formato.
"""
import base64, hashlib, math, os, sys, time, collections
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))

def evp(pw, salt, md='sha256', kl=32, il=16):
    if isinstance(pw, str): pw = pw.encode()
    dg = hashlib.sha256 if md == 'sha256' else hashlib.md5
    d = b''; out = b''
    while len(out) < kl+il:
        d = dg(d+pw+salt).digest(); out += d
    return out[:kl], out[kl:kl+il]
def load(f):
    b = base64.b64decode(b''.join(open(os.path.join(BASE, f), 'rb').read().split()))
    return b[8:16], b[16:]
def dec(k, iv, ct):
    return Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor().update(ct)
def unpad(pt):
    p = pt[-1] if pt else 0
    return pt[:-p] if 1 <= p <= 16 and pt[-p:] == bytes([p])*p else None
def racha(b):
    best = cur = 0
    for c in b:
        if 32 <= c <= 126 or c in (9,10,13): cur += 1; best = max(best, cur)
        else: cur = 0
    return best
def entropia(b):
    if not b: return 0
    c = collections.Counter(b); n = len(b)
    return -sum((v/n)*math.log2(v/n) for v in c.values())
MAGIC = [(b'\x89PNG','PNG'), (b'GIF8','GIF'), (b'\xff\xd8\xff','JPEG'), (b'BM','BMP'),
         (b'%PDF','PDF'), (b'PK\x03\x04','ZIP'), (b'Salted__','OpenSSL anidado'),
         (b'P1','PBM'), (b'P4','PBM bin'), (b'\x1f\x8b','GZIP'), (b'7z\xbc','7z')]

# umbrales CALIBRADOS por longitud con un nulo empirico (se rellena mas abajo)
UMBRAL = {}

def calibrar(n, muestras=4000):
    """nulo: bytes aleatorios de longitud n. Devuelve (ent_min, dist_min) a -6 sigma."""
    import random, statistics
    rnd = random.Random(321)
    es = []; ds = []
    for _ in range(muestras):
        b = bytes(rnd.getrandbits(8) for _ in range(n))
        es.append(entropia(b)); ds.append(len(set(b)))
    me, se = statistics.mean(es), statistics.pstdev(es)
    md, sd = statistics.mean(ds), statistics.pstdev(ds)
    return me - 6*se, md - 6*sd

def oraculo(b, n=None):
    """razones por las que este plano NO parece salida de AES. Umbrales por longitud."""
    r = []
    for m, nm in MAGIC:
        if b.startswith(m): r.append('MAGIC:'+nm)
    L = len(b)
    if L not in UMBRAL: UMBRAL[L] = calibrar(L)
    emin, dmin = UMBRAL[L]
    e = entropia(b); d = len(set(b))
    if e < emin: r.append('ENTROPIA=%.2f<%.2f' % (e, emin))
    if d < dmin: r.append('BYTES_DISTINTOS=%d<%.0f' % (d, dmin))
    ra = racha(b)
    if ra >= 24: r.append('RACHA=%d' % ra)
    return r

print('='*78); print('C1 - los 3 candados resueltos'); print('='*78)
HEXP=("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
      "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
      "6854")
FEN="B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok=0
for f,ans,nom in [("ct_phase2.txt","causality","fase 2"),
                  ("ct_phase3.txt","causalitySafenetLunaHSM11110"+HEXP+FEN,"fase 3"),
                  ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","fase 3.2 MIXTO")]:
    salt,ct=load(f); k,iv=evp(hashlib.sha256(ans.encode()).hexdigest(),salt)
    c=unpad(dec(k,iv,ct)); r=oraculo(c) if c else []
    print('  [%s] %-16s %s' % ('OK' if r else 'FALLA',nom,r)); ok+= bool(r)
if ok!=3: sys.exit('oraculo ciego, abortado')

# C2 - el oraculo ve una IMAGEN de dos colores?
import struct
taijitu = bytes(14*14)  # placeholder, se sustituye por un bitmap real 2 colores
bm = bytearray()
for y in range(32):
    for x in range(32):
        bm.append(0xFF if (x-16)**2+(y-16)**2 < 200 else 0x00)
print('\nC2 - control de IMAGEN: bitmap 32x32 de dos colores ->', oraculo(bytes(bm)))
assert oraculo(bytes(bm)), 'el oraculo no ve un bitmap de 2 colores'

FIL=[6,10,8,7,6,6,5,4,9,9,7,8,7,9]; COL=[8,10,8,10,8,7,3,6,7,5,9,6,6,8]
def escrituras(L):
    o={}
    o['ingenuo']=''.join(map(str,L)); o['pad2']=''.join('%02d'%v for v in L)
    o['coma']=','.join(map(str,L)); o['espacio']=' '.join(map(str,L))
    o['base15']=''.join('0123456789abcde'[v] for v in L)
    o['letras']=''.join(chr(96+v) for v in L); o['suma']=str(sum(L))
    o['sin10']=''.join(str(v) for v in L if v!=10)
    return o
EF,EC=escrituras(FIL),escrituras(COL)
MSL=set()
for k in EF:
    MSL |= {EF[k]+EC[k], EC[k]+EF[k], EF[k], EC[k]}
MSL.add('101'); MSL.add('matrixsumlist')
MSL=sorted(MSL)
YBP=['479484','484479','963','479','484','713','7-13','91','46','4-6','9/15','915',
     'yellowblueprimes','','143157','1113','23571317193137414353597183',
     '112329476167737989','11232947616773798923571317193137414353597183']
LW='ciaobellao'
SEPS=['','_','-']
cands=set()
for m in MSL:
    for y in YBP:
        for s in SEPS:
            pz=[p for p in (y,m,LW) if p]
            cands.add(s.join(pz)); cands.add(s.join(pz[::-1]))
            cands.add(s.join([m,y,LW] if y else [m,LW]))
cands=sorted(c for c in cands if c)
print('\n  msl %d formas x ybp %d = %d candidatos (receta de TRES)' % (len(MSL),len(YBP),len(cands)))

T={n:load(f) for f,n in [('ct_cosmic.txt','cosmic'),('ct_salphaseion.txt','salph_inner'),
                         ('ct_p32_trailing.txt','p32_trailing')]}
# control plantado: un candado cuyo plano es una IMAGEN de dos colores
cr=cands[len(cands)//2]; cpw=hashlib.sha256(cr.encode()).hexdigest()
csalt=bytes.fromhex('0011223344556677')
k,iv=evp(cpw,csalt); pad=16-len(bm)%16
e=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).encryptor()
T['CONTROL_IMAGEN']=(csalt,e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())

print('\n'+'='*78); print('BARRIDO con oraculo NO-TEXTO'); print('='*78)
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
                    if nom=='CONTROL_IMAGEN': visto=True
                    else: hits.append((nom,r[:60],md,raz,c[:60]))
print('  descifrados: %d | padding-ok: %d (esperados ~%.0f)' % (nd,npd,nd/256))
print('  control IMAGEN visto: %s' % visto)
print('  ACIERTOS REALES: %d' % len(hits))
for x in hits[:20]: print('   ',x)
print('  %.1fs' % (time.time()-t0))
