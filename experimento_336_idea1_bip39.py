# -*- coding: utf-8 -*-
"""
Exp 336 (IDEA NUEVA 1) - BIP39: "Yellow has a number and so does Blue".

La lista de 2048 palabras es nativa de Bitcoin, funciona offline y esta en la carpeta
del proyecto. En ella:
    yellow = 2041 (1-based)   blue = 195
y NI 'white' NI 'red' estan en la lista -- que es justo lo que dice el primer verso
del poema ("Roses are White but often Red" = los que NO tienen numero).
Control del encaje: de 30 colores comunes el 40% esta en BIP39, luego
P(los 2 "con numero" dentro y los 2 "sin numero" fuera) = 1 entre 17.

Dos pruebas:
  A. ¿Es el tablero una ENTROPIA BIP39 valida en offset 0? (prueba sin parametros libres)
  B. Barrido de las lecturas BIP39 contra los 3 candados.
"""
import base64, collections, hashlib, math, os, random, statistics, sys, time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
sys.stdout.reconfigure(encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))
LISTA = os.path.join(os.path.dirname(os.path.dirname(BASE)), 'bip39_english.txt')
W = [x.strip() for x in open(LISTA) if x.strip()]
assert len(W) == 2048
from PIL import Image
im = Image.open(os.path.join(BASE, 'puzzle.png')).convert('RGB'); px = im.load()
IW, IH = im.size; TOP = 1047; cw, ch = IW/14, TOP/14
def may(r, c):
    k = collections.Counter()
    for y in range(int(r*ch), int((r+1)*ch)):
        for x in range(int(c*cw), int((c+1)*cw)): k[px[x, y]] += 1
    return k.most_common(1)[0][0]
G = {(r, c): may(r, c) for r in range(14) for c in range(14)}
NEG = (0, 0, 0); AZU = (63, 72, 204)
def espiral():
    t, b, l, r = 0, 13, 0, 13; o = []
    while t <= b and l <= r:
        o += [(rr, l) for rr in range(t, b+1)]
        o += [(b, c) for c in range(l+1, r+1)]
        if l < r: o += [(rr, r) for rr in range(b-1, t-1, -1)]
        if t < b: o += [(t, c) for c in range(r-1, l, -1)]
        t += 1; b -= 1; l += 1; r -= 1
    return o
sp = espiral(); nuc = {(6, 6), (6, 7), (7, 6), (7, 7)}
b192 = ''.join('1' if G[p] in (NEG, AZU) else '0' for p in sp if p not in nuc)
b196 = ''.join('1' if G[p] in (NEG, AZU) else '0' for p in sp)
inv = lambda s: ''.join('1' if c == '0' else '0' for c in s)

print('=== A. ¿es el tablero una ENTROPIA BIP39 valida EN OFFSET 0? ===')
print('(prueba SIN parametros libres: el checksum cuadra o no cuadra)')
ok0 = 0; pruebas = 0
for nom, b in (('192', b192), ('196', b196), ('192inv', inv(b192)), ('196inv', inv(b196)),
               ('192rev', b192[::-1]), ('196rev', b196[::-1])):
    for ENT in (128, 160, 192):
        CS = ENT//32
        if len(b) < ENT+CS: continue
        pruebas += 1
        e = int(b[:ENT], 2).to_bytes(ENT//8, 'big')
        h = bin(int(hashlib.sha256(e).hexdigest(), 16))[2:].zfill(256)[:CS]
        if h == b[ENT:ENT+CS]:
            pal = [W[int(b[i*11:(i+1)*11], 2)] for i in range((ENT+CS)//11)]
            print('  OK %s ENT=%d -> %s' % (nom, ENT, ' '.join(pal))); ok0 += 1
esp = sum(1/2**(E//32) for E in (128, 160, 192))*len(['192','196','192inv','196inv','192rev','196rev'])/3
print('  validos en offset 0: %d de %d   (esperados por azar ~%.1f)' % (ok0, pruebas, esp))
print('  -> el tablero NO es una frase semilla.')

Y = W.index('yellow')+1; BL = W.index('blue')+1
print('\n=== B. barrido de las lecturas BIP39 (yellow=%d, blue=%d) ===' % (Y, BL))
def load(f):
    bb = base64.b64decode(b''.join(open(os.path.join(BASE, f), 'rb').read().split()))
    return bb[8:16], bb[16:]
def unpad(p):
    n = p[-1] if p else 0
    return p[:-n] if 1 <= n <= 16 and p[-n:] == bytes([n])*n else None
def racha(bb):
    m = c = 0
    for x in bb:
        if 32 <= x <= 126 or x in (9, 10, 13): c += 1; m = max(m, c)
        else: c = 0
    return m
def entro(bb):
    if not bb: return 0
    k = collections.Counter(bb); n = len(bb)
    return -sum((v/n)*math.log2(v/n) for v in k.values())
MG = [(b'\x89PNG', 'PNG'), (b'GIF8', 'GIF'), (b'\xff\xd8\xff', 'JPEG'), (b'%PDF', 'PDF'),
      (b'PK\x03\x04', 'ZIP'), (b'Salted__', 'anidado')]
U = {}
def cal(n, m=4000):
    r = random.Random(336); e = []; d = []
    for _ in range(m):
        bb = bytes(r.getrandbits(8) for _ in range(n)); e.append(entro(bb)); d.append(len(set(bb)))
    return (statistics.mean(e)-6*statistics.pstdev(e), statistics.mean(d)-6*statistics.pstdev(d))
def orac(bb):
    r = [m[1] for m in MG if bb.startswith(m[0])]
    L = len(bb)
    if L not in U: U[L] = cal(L)
    a, c = U[L]
    if entro(bb) < a: r.append('ENT')
    if len(set(bb)) < c: r.append('DIST')
    if racha(bb) >= 24: r.append('RACHA')
    return r
def evp(pw, s, md='sha256'):
    if isinstance(pw, str): pw = pw.encode()
    dg = hashlib.sha256 if md == 'sha256' else hashlib.md5
    d = b''; o = b''
    while len(o) < 48: d = dg(d+pw+s).digest(); o += d
    return o[:32], o[32:48]
def dec(k, iv, ct):
    return Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor().update(ct)
def nprimo(n):
    c = 0; i = 1
    while c < n:
        i += 1
        if all(i % d for d in range(2, int(i**.5)+1)): c += 1
    return i

P = set()
for y, b in ((Y, BL), (Y-1, BL-1)):
    for a, c in ((y, b), (b, y)):
        for s in ('', '-', '_', ' ', ','): P.add('%d%s%d' % (a, s, c))
        P.add(str(a+c)); P.add(str(a*c)); P.add(str(abs(a-c)))
P |= {'yellowblue', 'blueyellow', 'yearyellowyou', 'blouseblueblur',
      str(nprimo(BL)), str(nprimo(Y)), str(nprimo(BL))+str(nprimo(Y)),
      '157', '15', '15715', '2236', '397995'}
for i in (Y, BL):
    for d in (-1, 0, 1):
        if 1 <= i+d <= 2048: P.add(W[i+d-1])
P = {p for p in P if p}
MSL = '6108766549978798108108736759668'; LW = 'ciaobellao'
C = set()
for p in P:
    C.add(p)
    for s in ('', '_', '-'):
        C.add(s.join([p, MSL, LW]))
        for yy in ('479484', '484479', '963'): C.add(s.join([yy, MSL, LW, p]))
C = sorted(C)
print('  piezas %d -> candidatos %d' % (len(P), len(C)))
T = {k: load(f) for f, k in [('ct_cosmic.txt', 'cosmic'), ('ct_salphaseion.txt', 'salph_inner'),
                             ('ct_p32_trailing.txt', 'p32_trailing')]}
bm = bytearray()
for y in range(32):
    for x in range(32): bm.append(0xFF if (x-16)**2+(y-16)**2 < 200 else 0)
cs = bytes.fromhex('0011223344556677')
k, iv = evp(hashlib.sha256(C[len(C)//2].encode()).hexdigest(), cs)
pad = 16-len(bm) % 16
e = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
T['CONTROL'] = (cs, e.update(bytes(bm)+bytes([pad])*pad)+e.finalize())
for kk, (s_, c_) in T.items(): U.setdefault(len(c_), cal(len(c_)))
HX = ("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F"
      "20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420 65 6854".replace(' ', ''))
FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ok = 0
for f, a in [("ct_phase2.txt", "causality"),
             ("ct_phase3.txt", "causalitySafenetLunaHSM11110"+HX+FEN),
             ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple")]:
    s, ct = load(f); k, iv = evp(hashlib.sha256(a.encode()).hexdigest(), s)
    c = unpad(dec(k, iv, ct)); ok += bool(orac(c) if c else [])
print('  controles reales: %d/3' % ok)
assert ok == 3, 'los controles deben pasar'
nd = npd = 0; hits = []; vis = False; t = time.time()
for r in C:
    h = hashlib.sha256(r.encode()).hexdigest()
    for pw in (h, h.upper(), r):
        for md in ('sha256', 'md5'):
            for nom, (s, ct) in T.items():
                k, iv = evp(pw, s, md); nd += 1
                c = unpad(dec(k, iv, ct))
                if not c: continue
                npd += 1
                z = orac(c)
                if z:
                    if nom == 'CONTROL': vis = True
                    else: hits.append((nom, r[:50], md, z, c[:60]))
print('  descifrados %d | padding-ok %d (esp ~%.0f)' % (nd, npd, nd/256))
print('  control visto:', vis)
print('  ACIERTOS REALES: %d' % len(hits))
for x in hits[:15]: print('   ', x)
print('  %.1fs' % (time.time()-t))
