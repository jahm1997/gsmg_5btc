"""
EXPERIMENTO 306 — yinyang derivado del tablero, con la ley del NOMBRE

LA OBSERVACION DE JAHM1997
------------------------
Tres de los cuatro ingredientes salen del tablero Genesis:
  yellowblueprimes (tablero) · matrixsumlist (tablero) · yinyang (tablero)
y solo lastwordsbeforearchichoice viene de fuera (el monologo).
Y yellowblueprimes resulto tener una REGLA PRECISA, no un valor vago.
Luego yinyang deberia tener otra igual de precisa.

LA LEY DEL NOMBRE (lo que se ve al mirar los tres juntos)
---------------------------------------------------------
  yellowblue·PRIMES  -> lleva "primes" dentro: por eso se usan primos
  matrix·SUM·LIST    -> lleva la operacion dentro: la lista de sumas
  YINYANG            -> NO lleva "primes" ni "sum". Solo las dos mitades.
Asi que la regla de yinyang NO deberia usar primos. Medido abajo: la regla
analoga con primos da 43590 / 49869, que no son ni primos ni cuadrados,
mientras que ybp da 479 (primo) y 484 (22^2). La pauta no se repite.

DATOS VERIFICADOS EN ESTE SCRIPT
--------------------------------
  - tablero 14x14 extraido del PNG: K=86 W=85 B=15 Y=9 F=1  (exacto)
  - espiral antihoraria, 192 celdas sin el nucleo 2x2 -> 'gsmg.io/theseedisplanted'
  - la regla de jahm1997 reproducida: amarillas 479, azules 484
  - el equilibrio 86/86 es de las 196 celdas, NO de las 192 (el nucleo son 4 blancas)

Se prueban los candidatos contra LOS TRES candados, no solo cosmic: la receta
nunca se ha demostrado que abra cosmic (el walkthrough lo marca UNPROVEN).
"""
import base64, hashlib, json, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))


def isp(n):
    return n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))


def evp(pw, salt, md="sha256", kl=32, il=16):
    if isinstance(pw, str):
        pw = pw.encode("utf-8", "ignore")
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""; o = b""
    while len(o) < kl + il:
        d = dg(d + pw + salt).digest(); o += d
    return o[:kl], o[kl:kl + il]


def load(f):
    b = base64.b64decode(b"".join(open(os.path.join(BASE, f), "rb").read().split()))
    return b[8:16], b[16:]


def dec(k, iv, ct):
    return Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor().update(ct)


def unpad(pt):
    p = pt[-1] if pt else 0
    return pt[:-p] if 1 <= p <= 16 and pt[-p:] == bytes([p]) * p else None


def racha(b):
    best = cur = 0
    for c in b:
        if 32 <= c <= 126 or c in (9, 10, 13):
            cur += 1; best = max(best, cur)
        else:
            cur = 0
    return best


# ------------------------------------------------------------ tablero y espiral
g = json.load(open(os.path.join(BASE, "tablero_genesis_14x14.json")))


def esp(n=14):
    vis = [[False] * n for _ in range(n)]; out = []
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]; r = c = 0; d = 0
    for _ in range(n * n):
        out.append((r, c)); vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < n and 0 <= nc < n and not vis[nr][nc]):
            d = (d + 1) % 4; nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out


FULL = esp()
SP192 = [p for p in FULL if not (6 <= p[0] <= 7 and 6 <= p[1] <= 7)]
cls196 = [g[r][c] for r, c in FULL]
cls192 = [g[r][c] for r, c in SP192]

# control: la URL
bits = "".join("1" if ch in "KB" else "0" for ch in cls192)
url = "".join(chr(int(bits[i:i + 8], 2)) for i in range(0, 192, 8))
assert url == "gsmg.io/theseedisplanted", url
print(f"C1 — espiral validada contra la URL: {url!r} ✓")

# control: la regla de jahm1997
P = [n for n in range(2, 200) if isp(n)]
col = [ch for ch in cls192 if ch in "BY"]
amar = sum(P[i] for i, ch in enumerate(col) if ch == "Y")
azul = sum(P[i] for i, ch in enumerate(col) if ch == "B")
assert (amar, azul) == (479, 484)
print(f"C2 — regla de jahm1997 reproducida: amarillas {amar}, azules {azul} ✓\n")

# ------------------------------------------------- candidatos de yinyang
YIN = set()
# 1) los conteos (la lectura del mapa)
for a, b in [(86, 86), (86, 85), (85, 86)]:
    for s in ("", "/", "_", "-", " "):
        YIN.add(f"{a}{s}{b}")
YIN |= {"86", "172", "8686", "yinyang", "yin86yang86", "86yin86yang"}

# 2) SIN primos (la ley del nombre): las dos mitades como cadenas del tablero
yinyang196 = "".join("1" if ch == "K" else "0" for ch in cls196)
yinyang192 = "".join("1" if ch == "K" else "0" for ch in cls192)
YIN.add(yinyang196)
YIN.add(yinyang192)
YIN.add(hex(int(yinyang196, 2))[2:])
YIN.add(hex(int(yinyang192, 2))[2:])
YIN.add(str(int(yinyang196, 2)))
# yin y yang como listas de posiciones
posK = [i + 1 for i, ch in enumerate(cls196) if ch == "K"]
posW = [i + 1 for i, ch in enumerate(cls196) if ch in "WF"]
YIN.add("".join(map(str, posK)))
YIN.add("".join(map(str, posW)))
YIN.add(str(sum(posK)))
YIN.add(str(sum(posW)))
YIN.add(f"{sum(posK)}{sum(posW)}")

# 3) CON primos, para medir que no es (la regla analoga a ybp)
P196 = [n for n in range(2, 1200) if isp(n)][:196]
yp = sum(P196[i] for i, ch in enumerate(cls196) if ch == "K")
gp = sum(P196[i] for i, ch in enumerate(cls196) if ch in "WF")
YIN |= {str(yp), str(gp), f"{yp}{gp}", f"{gp}{yp}"}

# 4) matrixsumlist-style: sumas de filas y columnas por clase
filas = "".join(str(sum(1 for ch in row if ch == "K")) for row in g)
cols = "".join(str(sum(1 for row in g if row[i] == "K")) for i in range(14))
YIN |= {filas, cols, filas + cols, cols + filas}

YIN = sorted(YIN)
print(f"candidatos de yinyang: {len(YIN)}")
print(f"  (el 196-bit en hex: {hex(int(yinyang196,2))[2:][:40]}…)")
print(f"  sumas de posiciones: yin {sum(posK)}  yang {sum(posW)}")
print(f"  con primos (la que NO firma): {yp} / {gp}\n")

# --------------------------------------------------------------- la receta
YBP = ["479484", "484479", "963", "479", "484"]
MSL = "6108766549978798108108736759668"
LW = "ciaobellao"
cands = set()
for y in YIN:
    cands.add(y)
    for yb in YBP:
        for s in ("", " ", "_"):
            cands.add(s.join([yb, MSL, LW, y]))
cands = sorted(cands)
print(f"candidatos totales (sueltos + en la receta): {len(cands)}")

TARGETS = {n: load(f) for f, n in [("ct_salphaseion.txt", "salph_inner"),
                                   ("ct_p32_trailing.txt", "p32_trailing"),
                                   ("ct_cosmic.txt", "cosmic")]}
# control plantado
cr = cands[len(cands) // 2]
k, iv = evp(hashlib.sha256(cr.encode()).hexdigest(), bytes.fromhex("0011223344556677"))
pl = b"If you are reading this, the sweep reaches the right recipe."
pad = 16 - len(pl) % 16
e = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
TARGETS["CONTROL"] = (bytes.fromhex("0011223344556677"),
                      e.update(pl + bytes([pad]) * pad) + e.finalize())

n_dec = n_pad = 0
hits = []
visto = False
for c in cands:
    h = hashlib.sha256(c.encode()).hexdigest()
    for pw in (h, h.upper(), c):
        for md in ("sha256", "md5"):
            for tn, (salt, ct) in TARGETS.items():
                n_dec += 1
                try:
                    k, iv = evp(pw, salt, md)
                    clean = unpad(dec(k, iv, ct))
                except Exception:
                    continue
                if clean is None:
                    continue
                n_pad += 1
                if racha(clean) >= 24:
                    if tn == "CONTROL":
                        visto = True
                    else:
                        hits.append((tn, c, md, clean))

print("\n" + "=" * 78)
print(f"  descifrados      : {n_dec:,}")
print(f"  padding-ok       : {n_pad}  (esperados por azar: {n_dec/255:.1f})")
print(f"  control plantado : {'APARECE ✓' if visto else 'NO APARECE ✗'}")
print(f"  ACIERTOS reales  : {len(hits)}")
for tn, c, md, clean in hits[:10]:
    print(f"    >>> {tn} | {c[:70]!r} | {md}")
    print(f"        {clean[:150]!r}")
if not hits:
    print("    (ninguno)")
