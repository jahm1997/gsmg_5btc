# -*- coding: utf-8 -*-
"""
Exp 337 - la prueba que SI decide: derivar direcciones Bitcoin de las frases BIP39
que salen del tablero y compararlas con las dos direcciones del puzzle.

Si alguna coincide, el puzzle esta resuelto. Si no, la via BIP39 queda cerrada de verdad,
no por un barrido de contraseñas sino por la unica comprobacion que no admite opinion.

Implementacion propia (sin dependencias): BIP39 seed (PBKDF2-HMAC-SHA512, 2048 iter,
salt "mnemonic"), BIP32 (HMAC-SHA512, derivacion endurecida y normal), secp256k1,
HASH160 y Base58Check. CONTROL: un vector de prueba oficial de BIP32.
"""
import hashlib, hmac, os, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- secp256k1
P  = 2**256 - 2**32 - 977
N  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
def inv(a, m=P): return pow(a, m-2, m)
def add(p, q):
    if p is None: return q
    if q is None: return p
    if p[0] == q[0] and (p[1]+q[1]) % P == 0: return None
    if p == q: l = (3*p[0]*p[0]) * inv(2*p[1]) % P
    else:      l = (q[1]-p[1]) * inv((q[0]-p[0]) % P) % P
    x = (l*l - p[0] - q[0]) % P
    return (x, (l*(p[0]-x) - p[1]) % P)
def mul(k, p=(GX, GY)):
    r = None
    while k:
        if k & 1: r = add(r, p)
        p = add(p, p); k >>= 1
    return r
def ser(p): return (b'\x02' if p[1] % 2 == 0 else b'\x03') + p[0].to_bytes(32, 'big')

# ---------------------------------------------------------------- base58 / direccion
A58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58c(b):
    b = b + hashlib.sha256(hashlib.sha256(b).digest()).digest()[:4]
    n = int.from_bytes(b, 'big'); s = ''
    while n: n, r = divmod(n, 58); s = A58[r] + s
    return '1'*(len(b)-len(b.lstrip(b'\x00'))) + s
def h160(b):
    return hashlib.new('ripemd160', hashlib.sha256(b).digest()).digest()
def p2pkh(pub): return b58c(b'\x00' + h160(pub))

# ---------------------------------------------------------------- BIP32
def master(seed):
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    return int.from_bytes(I[:32], 'big'), I[32:]
def ckd(k, c, i):
    if i >= 0x80000000:
        d = b'\x00' + k.to_bytes(32, 'big') + i.to_bytes(4, 'big')
    else:
        d = ser(mul(k)) + i.to_bytes(4, 'big')
    I = hmac.new(c, d, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % N, I[32:]
def ruta(seed, path):
    k, c = master(seed)
    for n in path: k, c = ckd(k, c, n)
    return k, c
H = lambda n: n + 0x80000000

# ---------------------------------------------------------------- CONTROL BIP32
seed_t = bytes.fromhex('000102030405060708090a0b0c0d0e0f')
k, c = ruta(seed_t, [])
assert p2pkh(ser(mul(k))) == '15mKKb2eos1hWa6tisdPwwDC1a5J1y9nma', 'control m FALLA'
k, c = ruta(seed_t, [H(0)])
assert p2pkh(ser(mul(k))) == '19Q2WoS5hSS6T8GjhK8KZLMgmWaq4neXrh', 'control m/0h FALLA'
print('CONTROL BIP32 (vector oficial 1): m y m/0h reproducen las direcciones correctas  OK')

# ---------------------------------------------------------------- frases del tablero
from PIL import Image
im = Image.open(os.path.join(BASE, 'puzzle.png')).convert('RGB'); px = im.load()
IW, IH = im.size; TOP = 1047; cw, ch = IW/14, TOP/14
def may(r, cc):
    kk = collections.Counter()
    for y in range(int(r*ch), int((r+1)*ch)):
        for x in range(int(cc*cw), int((cc+1)*cw)): kk[px[x, y]] += 1
    return kk.most_common(1)[0][0]
G = {(r, cc): may(r, cc) for r in range(14) for cc in range(14)}
NEG = (0, 0, 0); AZU = (63, 72, 204)
def espiral():
    t, b, l, r = 0, 13, 0, 13; o = []
    while t <= b and l <= r:
        o += [(rr, l) for rr in range(t, b+1)]; o += [(b, cc) for cc in range(l+1, r+1)]
        if l < r: o += [(rr, r) for rr in range(b-1, t-1, -1)]
        if t < b: o += [(t, cc) for cc in range(r-1, l, -1)]
        t += 1; b -= 1; l += 1; r -= 1
    return o
sp = espiral(); nuc = {(6, 6), (6, 7), (7, 6), (7, 7)}
b192 = ''.join('1' if G[p] in (NEG, AZU) else '0' for p in sp if p not in nuc)
b196 = ''.join('1' if G[p] in (NEG, AZU) else '0' for p in sp)
invb = lambda s: ''.join('1' if ch == '0' else '0' for ch in s)
LISTA = os.path.join(os.path.dirname(os.path.dirname(BASE)), 'bip39_english.txt')
W = [x.strip() for x in open(LISTA) if x.strip()]
frases = []
for nom, b in (('192', b192), ('196', b196), ('192inv', invb(b192)), ('196inv', invb(b196)),
               ('192rev', b192[::-1]), ('196rev', b196[::-1])):
    for ENT in (128, 160, 192):
        CS = ENT//32
        if len(b) < ENT+CS: continue
        for off in range(0, len(b)-(ENT+CS)+1):
            e = int(b[off:off+ENT], 2).to_bytes(ENT//8, 'big')
            h = bin(int(hashlib.sha256(e).hexdigest(), 16))[2:].zfill(256)[:CS]
            if h == b[off+ENT:off+ENT+CS]:
                bl = b[off:off+ENT+CS]
                pal = [W[int(bl[i*11:(i+1)*11], 2)] for i in range(len(bl)//11)]
                frases.append(('%s/ENT%d/off%d' % (nom, ENT, off), ' '.join(pal)))
print('frases BIP39 con checksum valido halladas en el tablero: %d' % len(frases))

OBJ = {'1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe', '17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa'}
RUTAS = ([[H(44), H(0), H(0), 0, i] for i in range(10)] +
         [[H(44), H(0), H(0), 1, i] for i in range(5)] +
         [[H(0), 0, i] for i in range(5)] +
         [[i] for i in range(5)] + [[]])
print('derivando %d rutas por frase (%d frases)...' % (len(RUTAS), len(frases)))
aciertos = []
for et, fr in frases:
    seed = hashlib.pbkdf2_hmac('sha512', fr.encode(), b'mnemonic', 2048, 64)
    for path in RUTAS:
        k, _ = ruta(seed, path)
        a = p2pkh(ser(mul(k)))
        if a in OBJ: aciertos.append((et, fr, path, a))
print()
print('=== RESULTADO ===')
print('direcciones derivadas: %d' % (len(frases)*len(RUTAS)))
print('COINCIDENCIAS con 1GSMG1... o 17ucy1...: %d' % len(aciertos))
for x in aciertos: print('  ', x)
if not aciertos:
    print('  -> ninguna frase BIP39 del tablero deriva a las direcciones del puzzle.')
    print('  Coherente con que 1GSMG1 sea una direccion VANITY (clave aleatoria).')
