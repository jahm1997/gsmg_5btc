# -*- coding: utf-8 -*-
"""
Exp 319b - la regla "primos + zeroed out" (pista #8000, del AUTOR) contra los candados.
Regla: de las 24 celdas de color (espiral 0-based == 7 mod 8), SOBREVIVEN las 11 de
posicion PRIMA y las otras 13 se ponen a cero. Derivado en el Exp 319.
Oraculo: racha imprimible >= 24 (el del Exp 304, que ve planos mixtos).
Controles: los 3 candados ya resueltos + un control plantado dentro del barrido.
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

print('='*78); print('C1 - CONTROL: los 3 candados resueltos'); print('='*78)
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
if ok!=3: print('oraculo ciego, abortado'); sys.exit(1)

URL='gsmg.io/theseedisplanted'
PR=[7,23,31,47,71,79,103,127,151,167,191]          # posiciones primas (sobreviven)
NP=[15,39,55,63,87,95,111,119,135,143,159,175,183]  # no primas (se anulan)
iv_pr=sorted({i//8 for i in PR}); iv_np=sorted({i//8 for i in NP})
viven=''.join(URL[i] for i in iv_pr)      # gmgitheilnd
mueren=''.join(URL[i] for i in iv_np)     # s.o/esedspate
cero0=''.join('0' if i in iv_np else c for i,c in enumerate(URL))
ceroDEL=''.join(chr(127) if i in iv_np else c for i,c in enumerate(URL))
quitados=''.join(c for i,c in enumerate(URL) if i not in iv_np)
print('\n  sobreviven: %r   se anulan: %r' % (viven,mueren))
print('  URL con 0: %r' % cero0)

BITV='11110011000'; BITM='1011111010101'
PIEZAS=[viven, mueren, cero0, ceroDEL, quitados, viven+mueren, mueren+viven,
        ''.join(str(p) for p in PR), ','.join(str(p) for p in PR),
        ''.join(str(p) for p in NP), BITV, BITM, BITV+BITM, str(int(BITV,2)),
        str(int(BITM,2)), '1944', '6101', '19446101', '11', '13', '1113',
        viven.upper(), cero0.upper(), 'gmgitheilnd', 'zeroedout', "zeroed out"]
MSL='6108766549978798108108736759668'
LW='ciaobellao'
YBP=['479484','484479','479','484']
SEPS=['','_','-',' ']
cands=set()
for p in PIEZAS:
    cands.add(p)
    for s in SEPS:
        cands.add(s.join([p,MSL,LW]))
        cands.add(s.join([MSL,LW,p]))
        for y in YBP:
            cands.add(s.join([y,MSL,LW,p]))
            cands.add(s.join([p,y,MSL,LW]))
cands=sorted(c for c in cands if c)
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
                    else: hits.append((nom,r,md,rr,c[:120]))
print('  descifrados: %d | padding-ok: %d (esperados ~%.0f)' % (nd,npd,nd/256))
print('  control plantado VISTO: %s' % visto)
print('  ACIERTOS REALES: %d' % len(hits))
for h in hits: print('   ',h)
print('  %.1fs' % (time.time()-t0))
