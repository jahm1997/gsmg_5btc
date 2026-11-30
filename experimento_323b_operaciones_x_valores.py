# -*- coding: utf-8 -*-
"""Exp 323b - EL CRUCE: las 11 derivaciones de clave del Exp 323 contra el espacio de
VALORES entero del Exp 322 (112.572 candidatos). Hasta hoy ese espacio solo se habia
barrido con DOS operaciones (EVP-sha256 y EVP-md5 sobre hex(sha256)). Oraculo no-texto."""
import importlib.util, os, sys, time, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
BASE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location('m323','experimento_323_barrido_de_operaciones.py')
m=importlib.util.module_from_spec(sp); sys.modules['m323']=m
import io as _io, contextlib
_buf=_io.StringIO()
class _W:
    def write(self,x): _buf.write(x)
    def flush(self): pass
    def reconfigure(self,**k): pass
_old=sys.stdout; sys.stdout=_W()
sp.loader.exec_module(m)
sys.stdout=_old
oraculo=m.oraculo; KDF=m.KDF; dec_cbc=m.dec_cbc; dec_ecb=m.dec_ecb
unpad=m.unpad; load=m.load; calibrar=m.calibrar; UMBRAL=m.UMBRAL
print('oraculo y 11 KDF importados del Exp 323')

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
bm=bytearray()
for y in range(32):
    for x in range(32): bm.append(0xFF if (x-16)**2+(y-16)**2<200 else 0)
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
cs=bytes.fromhex('0011223344556677'); cstr=cands[len(cands)//3]
k,_=KDF['RAW_iv_ceros'](cstr,cs); pad=16-len(bm)%16
e=Cipher(algorithms.AES(k),modes.CBC(bytes(16)),backend=default_backend()).encryptor()
T['CONTROL_RAW']=(cs,e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())
for n,(s_,c_) in T.items(): UMBRAL.setdefault(len(c_),calibrar(len(c_)))
print('candidatos: %d | KDF: %d | dianas: %d'%(len(cands),len(KDF),len(T)))
nd=npd=0; hits=[]; visto=False; t0=time.time()
for i,r in enumerate(cands):
    for kn,kf in KDF.items():
        for nom,(salt,ct) in T.items():
            try: k,iv=kf(r,salt)
            except Exception: continue
            for modo in ('cbc','ecb'):
                nd+=1
                try: p=dec_cbc(k,iv,ct) if modo=='cbc' else dec_ecb(k,ct)
                except Exception: continue
                c=unpad(p)
                if not c: continue
                npd+=1
                raz=oraculo(c)
                if raz:
                    if nom=='CONTROL_RAW': visto=True
                    else: hits.append((nom,r[:60],kn,modo,raz,c[:70]))
    if i%20000==0 and i: print('  ...%d/%d %.0fs'%(i,len(cands),time.time()-t0))
print()
print('  descifrados: %d | padding-ok: %d (esperados ~%.0f)'%(nd,npd,nd/256))
print('  control RAW visto: %s'%visto)
print('  ACIERTOS REALES: %d'%len(hits))
for h in hits[:25]: print('   ',h)
print('  %.0fs'%(time.time()-t0))
