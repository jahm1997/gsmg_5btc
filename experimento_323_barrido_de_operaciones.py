# -*- coding: utf-8 -*-
"""
Exp 323 - barrido de la OPERACION, no de los valores.

El walkthrough dice de la receta cosmica:
  "combine op + separators UNKNOWN ... it has never been shown to work"
  tabla: "Cosmic combine operation -> DISPUTED / UNPROVEN"
y al mismo tiempo confirma que el blob SI es autentico (Wayback: la pagina viva
89727c59 contenia exactamente esta sopa mas el blob U2FsdGVkX18tP2/g) y que la clave
"existe solo dentro del blob cosmic" (la direccion 1GSMG1 es vanity -> clave aleatoria).

Hasta hoy el corpus barrio VALORES siempre con la misma operacion:
    pw = hex(sha256(concat))  ->  EVP(sha256|md5)
Aqui se fija el valor a lo mejor conocido y se barre la OPERACION:
11 derivaciones de clave x 7 formas de combinar x 9 juegos de tokens.
Oraculo no-texto del Exp 321/322 (ve imagenes, planos mixtos y candados anidados).
"""
import base64, collections, hashlib, math, os, random, statistics, sys, time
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
    best = cur = 0
    for c in b:
        if 32 <= c <= 126 or c in (9,10,13): cur += 1; best = max(best, cur)
        else: cur = 0
    return best
def entropia(b):
    if not b: return 0
    c = collections.Counter(b); n = len(b)
    return -sum((v/n)*math.log2(v/n) for v in c.values())
MAGIC = [(b'\x89PNG','PNG'),(b'GIF8','GIF'),(b'\xff\xd8\xff','JPEG'),(b'BM','BMP'),
         (b'%PDF','PDF'),(b'PK\x03\x04','ZIP'),(b'Salted__','OpenSSL anidado'),
         (b'\x1f\x8b','GZIP'),(b'7z\xbc','7z')]
UMBRAL={}
def calibrar(n, muestras=4000):
    rnd=random.Random(323); es=[];ds=[]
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
            if len(b)<14: continue
            if struct.unpack('<I',b[2:6])[0]!=len(b): continue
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

def S(x): return hashlib.sha256(x.encode() if isinstance(x,str) else x).digest()

# ---- 11 derivaciones de clave: cada una devuelve (key32, iv16) a partir de (s, salt)
KDF = {
 'EVP_hexsha_sha256': lambda s,salt: evp(hashlib.sha256(s.encode()).hexdigest(),salt,'sha256'),
 'EVP_hexsha_md5':    lambda s,salt: evp(hashlib.sha256(s.encode()).hexdigest(),salt,'md5'),
 'EVP_plano_sha256':  lambda s,salt: evp(s,salt,'sha256'),
 'EVP_plano_md5':     lambda s,salt: evp(s,salt,'md5'),
 'EVP_hexHEX_sha256': lambda s,salt: evp(hashlib.sha256(s.encode()).hexdigest().upper(),salt,'sha256'),
 'EVP_doble_sha256':  lambda s,salt: evp(hashlib.sha256(S(s)).hexdigest(),salt,'sha256'),
 'EVP_digest_crudo':  lambda s,salt: evp(S(s),salt,'sha256'),
 'RAW_iv_ceros':      lambda s,salt: (S(s), bytes(16)),
 'RAW_iv_salt2':      lambda s,salt: (S(s), salt+salt),
 'RAW_iv_md5':        lambda s,salt: (S(s), hashlib.md5(s.encode()).digest()),
 'RAW_iv_sha2':       lambda s,salt: (S(s), S(S(s))[:16]),
}

def dec_cbc(k,iv,ct):
    return Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor().update(ct)
def dec_ecb(k,ct):
    return Cipher(algorithms.AES(k),modes.ECB(),backend=default_backend()).decryptor().update(ct)

# ---- 7 formas de combinar una lista de tokens
def combinar(L):
    o={}
    o['concat']=''.join(L)
    o['espacio']=' '.join(L)
    o['guion']='-'.join(L)
    o['bajo']='_'.join(L)
    o['hexdigests']=''.join(hashlib.sha256(t.encode()).hexdigest() for t in L)
    x=bytes(32)
    for t in L: x=bytes(a^b for a,b in zip(x,S(t)))
    o['xor_digests']=x.hex()
    o['sha_de_xor']=hashlib.sha256(x).hexdigest()
    return o

# ---- 9 juegos de tokens
YBP=['479484','484479','963','yellowblueprimes']
MSL='6108766549978798108108736759668'
LW='ciaobellao'
TOK8=['yellowblueprimes','matrixsumlist','lastwordsbeforearchichoice','yinyang',
      'wewontgiveawaythepassword','itsinfrontofyoureyesbutyourenotseeingit',
      'verylaststepisatruegiveaway','promised']
JUEGOS={}
for y in YBP:
    JUEGOS['3_'+y]=[y,MSL,LW]
    JUEGOS['4_'+y]=[y,MSL,LW,'yinyang']
JUEGOS['8_literales']=TOK8
JUEGOS['4_literales']=TOK8[:4]
JUEGOS['4_taunt']=TOK8[4:]
JUEGOS['8_mixto']=[YBP[0],MSL,LW,'yinyang']+TOK8[4:]

print('='*78); print('CONTROLES'); print('='*78)
HEXP=("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
      "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
      "6854")
FEN="B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok=0
for f,ans,nom in [("ct_phase2.txt","causality","fase 2"),
                  ("ct_phase3.txt","causalitySafenetLunaHSM11110"+HEXP+FEN,"fase 3"),
                  ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","fase 3.2")]:
    salt,ct=load(f); k,iv=KDF['EVP_hexsha_sha256'](ans,salt)
    c=unpad(dec_cbc(k,iv,ct)); r=oraculo(c) if c else []
    print('  [%s] %-9s %s'%('OK' if r else 'FALLA',nom,r)); ok+=bool(r)
assert ok==3, 'los controles reales deben pasar'

bm=bytearray()
for y in range(32):
    for x in range(32): bm.append(0xFF if (x-16)**2+(y-16)**2<200 else 0)
print('  [OK] imagen 2 colores', oraculo(bytes(bm)))

T={n:load(f) for f,n in [('ct_cosmic.txt','cosmic'),('ct_salphaseion.txt','salph_inner'),
                         ('ct_p32_trailing.txt','p32_trailing')]}
# control plantado: cifrado con una KDF RARA (RAW_iv_ceros) para probar que el barrido
# alcanza tambien las operaciones no canonicas
cs=bytes.fromhex('0011223344556677'); cstr='CONTROL-'+MSL
k,_=KDF['RAW_iv_ceros'](cstr,cs); pad=16-len(bm)%16
e=Cipher(algorithms.AES(k),modes.CBC(bytes(16)),backend=default_backend()).encryptor()
T['CONTROL_RAW']=(cs,e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())
JUEGOS['CONTROL']=[cstr]
for n,(s_,c_) in T.items(): UMBRAL.setdefault(len(c_),calibrar(len(c_)))

print('\n  juegos de tokens: %d | combinaciones: 7 | KDF: %d (+ECB)'%(len(JUEGOS),len(KDF)))
print('\n'+'='*78); print('BARRIDO DE OPERACIONES'); print('='*78)
nd=npd=0; hits=[]; visto=False; t0=time.time()
for jn,L in JUEGOS.items():
    for cn,s in combinar(L).items():
        for kn,kf in KDF.items():
            for nom,(salt,ct) in T.items():
                try: k,iv=kf(s,salt)
                except Exception: continue
                for modo in ('cbc','ecb'):
                    nd+=1
                    try:
                        pt=dec_cbc(k,iv,ct) if modo=='cbc' else dec_ecb(k,ct)
                    except Exception: continue
                    c=unpad(pt)
                    if not c: continue
                    npd+=1
                    raz=oraculo(c)
                    if raz:
                        if nom=='CONTROL_RAW': visto=True
                        else: hits.append((nom,jn,cn,kn,modo,raz,c[:80]))
print('  descifrados: %d | padding-ok: %d (esperados ~%.1f)'%(nd,npd,nd/256))
print('  control RAW (operacion no canonica) visto: %s'%visto)
print('  ACIERTOS REALES: %d'%len(hits))
for h in hits[:25]: print('   ',h)
print('  %.1fs'%(time.time()-t0))
