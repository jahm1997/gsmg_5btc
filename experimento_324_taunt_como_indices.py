# -*- coding: utf-8 -*-
"""
Exp 324 - los 4 tokens del "taunt" como INDICES, no como contrasena.

El walkthrough avisa: "The remaining four tokens are a taunt ... estos NO estan probados
como solo-taunt; sus longitudes [25,39,27,8] (y las 8: [16,13,26,7,25,39,27,8]) se han
propuesto como offsets o indices, pero nada ha aterrizado."
Como contrasena ya estan a cero (Exp 323). Como INDICES: sin probar hasta hoy.

Y el token 6 dice literalmente "its in front of your eyes but youre not seeing it":
lo que esta delante de los ojos ES la propia cadena del mensaje maestro.

Nota: las 8 longitudes suman 161 = 7 x 23  -> "seven intertwined passwords",
"twenty-three ciphers" del discurso del Arquitecto.
"""
import base64, collections, hashlib, itertools, math, os, random, statistics, sys, time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))

def load(f):
    b = base64.b64decode(b''.join(open(os.path.join(BASE, f), 'rb').read().split()))
    return b[8:16], b[16:]
def unpad(pt):
    p = pt[-1] if pt else 0
    return pt[:-p] if 1 <= p <= 16 and pt[-p:] == bytes([p])*p else None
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
       (b'%PDF','PDF'),(b'PK\x03\x04','ZIP'),(b'Salted__','OpenSSL anidado'),
       (b'\x1f\x8b','GZIP'),(b'7z\xbc','7z')]
UMBRAL={}
def calibrar(n,muestras=4000):
    rnd=random.Random(324); es=[];ds=[]
    for _ in range(muestras):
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
for f,ans,nom in [("ct_phase2.txt","causality","fase 2"),
                  ("ct_phase3.txt","causalitySafenetLunaHSM11110"+HEXP+FEN,"fase 3"),
                  ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","fase 3.2")]:
    salt,ct=load(f); k,iv=evp(hashlib.sha256(ans.encode()).hexdigest(),salt)
    c=unpad(dec(k,iv,ct)); r=oraculo(c) if c else []
    print('  [%s] %-9s %s'%('OK' if r else 'FALLA',nom,r)); ok+=bool(r)
assert ok==3

# ------------------------------------------------------------------ fuentes
TOK=['yellowblueprimes','matrixsumlist','lastwordsbeforearchichoice','yinyang',
     'wewontgiveawaythepassword','itsinfrontofyoureyesbutyourenotseeingit',
     'verylaststepisatruegiveaway','promised']
MAESTRO=''.join(TOK)
DBBI="dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
import re, glob
FAED=''
for f in glob.glob(os.path.join(BASE,'*.py')):
    try: s=open(f,encoding='utf-8',errors='replace').read()
    except Exception: continue
    for m in re.finditer(r'["\']([a-i]{400,})["\']', s):
        if len(m.group(1))>len(FAED): FAED=m.group(1)
URL='gsmg.io/theseedisplanted'
try: MONO=open(os.path.join(BASE,'architect_full_monologue.txt'),encoding='utf-8',errors='replace').read()
except Exception: MONO=''
COSMIC_B64=''.join(open(os.path.join(BASE,'ct_cosmic.txt')).read().split())
FUENTES={'maestro':MAESTRO,'maestro_esp':' '.join(TOK),'dbbi':DBBI,'faed':FAED,
         'url':URL,'cosmic_b64':COSMIC_B64,'ciaobellao':'ciaobellao',
         'monologo':re.sub(r'[^a-z]','',MONO.lower())[:5000]}
FUENTES={k:v for k,v in FUENTES.items() if v}
print('\n  fuentes: %s'%{k:len(v) for k,v in FUENTES.items()})

# ------------------------------------------------------------------ indices
L8=[16,13,26,7,25,39,27,8]; LT=L8[4:]; LR=L8[:4]
def acum(x): return list(itertools.accumulate(x))
IDX={'taunt':LT,'ocho':L8,'receta':LR,
     'taunt_ac':acum(LT),'ocho_ac':acum(L8),'receta_ac':acum(LR),
     'taunt_inv':LT[::-1],'ocho_inv':L8[::-1],
     'taunt_ac_inv':acum(LT[::-1]),'ocho_ac_inv':acum(L8[::-1])}
print('  juegos de indices: %d  (taunt=%s, acumuladas=%s)'%(len(IDX),LT,acum(LT)))

def extraer(src, idx):
    """todas las lecturas razonables de 'usar idx como indices sobre src'"""
    o={}
    n=len(src)
    for base in (0,1):
        ii=[i-base for i in idx]
        if all(0<=i<n for i in ii):
            o['car_%d'%base]=''.join(src[i] for i in ii)
    # troceado: cortar src en trozos de esas longitudes y tomar 1.er/ultimo caracter
    pos=0; pri=[]; ult=[]; trozos=[]
    for l in idx:
        if pos+l<=n:
            t=src[pos:pos+l]; trozos.append(t); pri.append(t[0]); ult.append(t[-1]); pos+=l
    if trozos:
        o['trozo_primeros']=''.join(pri); o['trozo_ultimos']=''.join(ult)
        o['trozos']=''.join(trozos)
    # subcadenas que empiezan en cada indice, de longitud fija 8 y 16
    for l in (8,16):
        s=''.join(src[i:i+l] for i in idx if i+l<=n)
        if s: o['sub%d'%l]=s
    # cada N-esimo caracter
    for N in set(idx):
        if 1<N<n: o['cada%d'%N]=src[::N]
    return o

cands=set()
for sn,src in FUENTES.items():
    for inm,idx in IDX.items():
        for en,val in extraer(src,idx).items():
            if 3<=len(val)<=400: cands.add(val)
cands=sorted(cands)
print('  candidatos extraidos: %d'%len(cands))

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
for x in hits[:25]: print('   ',x)
print('  %.1fs'%(time.time()-t0))
