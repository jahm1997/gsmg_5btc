# -*- coding: utf-8 -*-
"""
Exp 320 - matrixsumlist: el unico ingrediente de valor seguro cuya ESCRITURA nunca se barrio.
En los Exps 134, 300, 304, 305, 306, 308 y 319b esta congelado a una sola constante.
El walkthrough avisa: el valor 10 hace que 610876... se lea de varias formas, y
"esta ambiguedad por si sola podria romper una receta cosmica por lo demas correcta".

Valor (verificado desde el tablero): filas [6,10,8,7,6,6,5,4,9,9,7,8,7,9] suma 101
                                    cols  [8,10,8,10,8,7,3,6,7,5,9,6,6,8] suma 101
Oraculo: racha imprimible >= 24 (Exp 304). Controles: 3 candados resueltos + plantado.
"""
import base64, hashlib, os, sys, time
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

print('='*78); print('C1 - los 3 candados resueltos vistos por el oraculo'); print('='*78)
HEXP=("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
      "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
      "6854")
FEN="B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok=0
for f,ans,nom in [("ct_phase2.txt","causality","fase 2"),
                  ("ct_phase3.txt","causalitySafenetLunaHSM11110"+HEXP+FEN,"fase 3"),
                  ("ct_phase32.txt","jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","fase 3.2 MIXTO")]:
    salt,ct=load(f); k,iv=evp(hashlib.sha256(ans.encode()).hexdigest(),salt)
    c=unpad(dec(k,iv,ct)); r=racha(c) if c else 0; ok+= r>=24
    print('  [%s] %s: racha=%d' % ('OK' if r>=24 else 'FALLA',nom,r))
if ok!=3: sys.exit('oraculo ciego, abortado')

FIL=[6,10,8,7,6,6,5,4,9,9,7,8,7,9]
COL=[8,10,8,10,8,7,3,6,7,5,9,6,6,8]

def escrituras(L):
    """todas las formas razonables de escribir una lista de sumas"""
    o={}
    o['ingenuo']=''.join(map(str,L))                      # 10 -> "10"
    o['pad2']=''.join('%02d'%v for v in L)                # 10 -> "10", 6 -> "06"
    o['coma']=','.join(map(str,L))
    o['espacio']=' '.join(map(str,L))
    o['guion']='-'.join(map(str,L))
    o['bajo']='_'.join(map(str,L))
    o['base15']=''.join('0123456789abcde'[v] for v in L) # 10 -> 'a'  (un digito!)
    o['base15M']=''.join('0123456789ABCDE'[v] for v in L)
    o['letras']=''.join(chr(96+v) for v in L)             # 1->a ... 10->j
    o['letrasM']=''.join(chr(64+v) for v in L)
    o['suma']=str(sum(L))
    o['sin10']=''.join(str(v) for v in L if v!=10)        # el 10 "zeroed out"
    o['diez_a_0']=''.join('0' if v==10 else str(v) for v in L)
    return o

E_F=escrituras(FIL); E_C=escrituras(COL)
MSL=set()
for k in E_F:
    f,c=E_F[k],E_C[k]
    MSL |= {f+c, c+f, f, c}
    for s in ('','-','_',' ',','):
        MSL.add(s.join([f,c])); MSL.add(s.join([c,f]))
# intercalado fila/columna
for k in ('ingenuo','pad2','base15','letras'):
    inter=''.join(a+b for a,b in zip([str(x) for x in FIL],[str(x) for x in COL])) if k=='ingenuo' else None
    if inter: MSL.add(inter)
MSL.add(''.join(a+b for a,b in zip(('%02d'%v for v in FIL),('%02d'%v for v in COL))))
MSL.add('101101'); MSL.add('101'); MSL.add('202'); MSL.add('matrixsumlist')
# invertidas
MSL.add(''.join(map(str,FIL[::-1]))+''.join(map(str,COL[::-1])))
MSL.add(''.join(map(str,COL[::-1]))+''.join(map(str,FIL[::-1])))
MSL=sorted(x for x in MSL if x)
CONG='6108766549978798108108736759668'
print('\n  formas de matrixsumlist: %d   (antes: 1)' % len(MSL))
print('  la congelada esta dentro: %s' % (CONG in MSL))
for m in MSL[:6]: print('    ej: %r' % m[:50])

YBP=['479484','484479','963','479','484']
LW='ciaobellao'
YIN=['','86','8686','172','fefefe']
SEPS=['','_','-']
cands=set()
for m in MSL:
    for y in YBP:
        for yy in YIN:
            for s in SEPS:
                pz=[y,m,LW]+([yy] if yy else [])
                cands.add(s.join(pz))
                cands.add(s.join([m,y,LW]+([yy] if yy else [])))
cands=sorted(cands)
print('  candidatos unicos: %d' % len(cands))

T={n:load(f) for f,n in [('ct_cosmic.txt','cosmic'),('ct_salphaseion.txt','salph_inner'),
                         ('ct_p32_trailing.txt','p32_trailing')]}
cr=cands[len(cands)//2]; cpw=hashlib.sha256(cr.encode()).hexdigest()
csalt=bytes.fromhex('0011223344556677')
cpl=(b'Congratulations. The private key is below, and the rest is binary: '+bytes(range(200,240))*3)
k,iv=evp(cpw,csalt); pad=16-len(cpl)%16
e=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).encryptor()
T['CONTROL']=(csalt,e.update(cpl+bytes([pad])*pad)+e.finalize())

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
                rr=racha(c)
                if rr>=24:
                    if nom=='CONTROL': visto=True
                    else: hits.append((nom,r[:70],md,rr,c[:100]))
print('  descifrados: %d | padding-ok: %d (esperados ~%.0f)' % (nd,npd,nd/256))
print('  control plantado VISTO: %s' % visto)
print('  ACIERTOS REALES: %d' % len(hits))
for h in hits: print('   ',h)
print('  %.1fs' % (time.time()-t0))
