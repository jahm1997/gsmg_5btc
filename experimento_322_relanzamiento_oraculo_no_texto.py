# -*- coding: utf-8 -*-
"""
Exp 322 - RELANZAMIENTO de los barridos grandes con el oraculo NO-TEXTO del Exp 321.

Por que: hasta hoy TODO el corpus (265 scripts de ratio + el de racha) exige que el plano
sea imprimible. El autor dice que yinyang es "la fase siguiente" a la que se LLEGA al
descifrar (#39237), y un yinyang puede ser una IMAGEN de dos colores. Cualquier acierto
de ese tipo se tiro. Aqui se repasa el espacio de recetas conocido con un oraculo que ve
texto, planos mixtos, imagenes, baja entropia y candados anidados.

Union de candidatos de yellowblueprimes: Exp 300 (35) + candidatos_yellowblueprimes.json
(10) + Exp 304 (15) + los derivados de hoy. matrixsumlist: las 156 escrituras del Exp 320.
"""
import base64, collections, hashlib, json, math, os, random, statistics, sys, time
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
         (b'P1','PBM'), (b'P4','PBMbin'), (b'\x1f\x8b','GZIP'), (b'7z\xbc','7z')]
UMBRAL = {}
def calibrar(n, muestras=4000):
    rnd = random.Random(322); es=[]; ds=[]
    for _ in range(muestras):
        b = bytes(rnd.getrandbits(8) for _ in range(n))
        es.append(entropia(b)); ds.append(len(set(b)))
    return (statistics.mean(es)-6*statistics.pstdev(es),
            statistics.mean(ds)-6*statistics.pstdev(ds))
def magia_valida(b):
    """magic numbers, con VALIDACION para los de 2 bytes (si no, son ruido:
       'BM' tiene p=1/65536 y en 10.588 planos se espera 0,16 por azar)."""
    out=[]
    for m,nm in MAGIC:
        if not b.startswith(m): continue
        if nm=='BMP':
            if len(b)<14: continue
            import struct
            size=struct.unpack('<I',b[2:6])[0]
            off=struct.unpack('<I',b[10:14])[0]
            if not (size==len(b) and 26<=off<=4096): continue   # cabecera coherente
        if nm in ('PBM','PBMbin'):
            if len(b)<16 or not chr(b[2]).isspace(): continue
            cab=''.join(ch for ch in b[3:14].decode('latin1') if not ch.isspace())
            if not cab.isdigit(): continue
        out.append('MAGIC:'+nm)
    return out

def oraculo(b):
    r=magia_valida(b)
    L=len(b)
    if L not in UMBRAL: UMBRAL[L]=calibrar(L)
    emin,dmin=UMBRAL[L]
    e=entropia(b); d=len(set(b))
    if e<emin: r.append('ENT=%.2f<%.2f'%(e,emin))
    if d<dmin: r.append('DIST=%d<%.0f'%(d,dmin))
    ra=racha(b)
    if ra>=24: r.append('RACHA=%d'%ra)
    return r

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
    print('  [%s] %-10s %s'%('OK' if r else 'FALLA',nom,r)); ok+=bool(r)
assert ok==3
bm=bytearray()
for y in range(32):
    for x in range(32): bm.append(0xFF if (x-16)**2+(y-16)**2<200 else 0x00)
print('  [OK] imagen 2 colores', oraculo(bytes(bm)))

# -------------------------------------------------- candidatos
FIL=[6,10,8,7,6,6,5,4,9,9,7,8,7,9]; COL=[8,10,8,10,8,7,3,6,7,5,9,6,6,8]
def escrituras(L):
    return {'ingenuo':''.join(map(str,L)),'pad2':''.join('%02d'%v for v in L),
            'coma':','.join(map(str,L)),'espacio':' '.join(map(str,L)),
            'guion':'-'.join(map(str,L)),'bajo':'_'.join(map(str,L)),
            'base15':''.join('0123456789abcde'[v] for v in L),
            'base15M':''.join('0123456789ABCDE'[v] for v in L),
            'letras':''.join(chr(96+v) for v in L),'letrasM':''.join(chr(64+v) for v in L),
            'suma':str(sum(L)),'sin10':''.join(str(v) for v in L if v!=10),
            'diez_a_0':''.join('0' if v==10 else str(v) for v in L)}
EF,EC=escrituras(FIL),escrituras(COL)
MSL=set()
for k in EF:
    f,c=EF[k],EC[k]
    MSL|={f+c,c+f,f,c}
    for s in ('','-','_',' ',','): MSL.add(s.join([f,c])); MSL.add(s.join([c,f]))
MSL.add(''.join(a+b for a,b in zip(('%02d'%v for v in FIL),('%02d'%v for v in COL))))
MSL|={'101','101101','202','matrixsumlist'}
MSL.add(''.join(map(str,FIL[::-1]))+''.join(map(str,COL[::-1])))
MSL.add(''.join(map(str,COL[::-1]))+''.join(map(str,FIL[::-1])))
MSL=sorted(x for x in MSL if x)

YBP=["479","484","479484","484479","963","7","13","713","137","91","1307","0713",
     "4","6","46","64","9","15","915","159","2415","143","157","143157","157143","300",
     "666646664466664664464464","5910151819212224","1234678111213141617 2023".replace(" ",""),
     "2357","23571113","711","1113","yellowblueprimes","",
     "479_484","479-484","479 484","7-13","9/15",
     "23571317193137414353597183","112329476167737989",
     "11232947616773798923571317193137414353597183"]
try:
    YBP += [x['valor'] for x in json.load(open(os.path.join(BASE,'candidatos_yellowblueprimes.json')))]
except Exception as e: print('  (json ybp no cargado:',e,')')
YBP=list(dict.fromkeys(YBP))
LW="ciaobellao"
SEPS=["","_","-"," ","z","\n"]
YIN=["86","8686","172","fefefe","yinyang","0","6886","8585","101010","42","64"]

print('\n  msl %d · ybp %d · seps %d'%(len(MSL),len(YBP),len(SEPS)))
cands=set()
for m in MSL:
    for y in YBP:
        pz=[p for p in (y,m,LW) if p]
        for s in SEPS:
            cands.add(s.join(pz)); cands.add(s.join(pz[::-1]))
# GRID B: receta de cuatro, msl reducido
MSL8=[EF['ingenuo']+EC['ingenuo'], EF['pad2']+EC['pad2'], EC['ingenuo']+EF['ingenuo'],
      EF['base15']+EC['base15'], EF['sin10']+EC['sin10'], '101','101101','matrixsumlist']
for m in MSL8:
    for y in YBP:
        for yy in YIN:
            for s in ("","_","-"):
                cands.add(s.join([p for p in (y,m,LW,yy) if p]))
cands=sorted(c for c in cands if c)
print('  candidatos totales: %d'%len(cands))

T={n:load(f) for f,n in [('ct_cosmic.txt','cosmic'),('ct_salphaseion.txt','salph_inner'),
                         ('ct_p32_trailing.txt','p32_trailing')]}
cr=cands[len(cands)//3]; cpw=hashlib.sha256(cr.encode()).hexdigest()
csalt=bytes.fromhex('0011223344556677')
k,iv=evp(cpw,csalt); pad=16-len(bm)%16
e=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).encryptor()
T['CONTROL_IMAGEN']=(csalt,e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())
for n,(s_,c_) in T.items():
    if n!='CONTROL_IMAGEN': UMBRAL.setdefault(len(c_),calibrar(len(c_)))

print('\n'+'='*78); print('BARRIDO'); print('='*78)
nd=npd=0; hits=[]; visto=False; t0=time.time()
for i,r in enumerate(cands):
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
                    else: hits.append((nom,r[:70],md,pw[:12],raz,c[:80]))
    if i%20000==0 and i: print('   ...%d/%d  %.0fs'%(i,len(cands),time.time()-t0))
print('\n  descifrados: %d | padding-ok: %d (esperados ~%.0f)'%(nd,npd,nd/256))
print('  control IMAGEN visto: %s'%visto)
print('  ACIERTOS REALES: %d'%len(hits))
for x in hits[:25]: print('   ',x)
print('  %.0fs'%(time.time()-t0))
