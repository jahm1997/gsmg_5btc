"""
EXPERIMENTO 307 — yinyang buscado por FIRMA, no por fuerza bruta

EL METODO, definido ANTES de mirar nada
---------------------------------------
Cuando jahm1997 derivo yellowblueprimes, sus dos valores salieron FIRMADOS:
      479 = PRIMO        484 = 22^2 (CUADRADO PERFECTO)
Los dos. Eso no es casualidad del autor: es como se reconoce que una lectura es
la buena ANTES de probarla contra un candado.

Asi que en vez de barrer a ciegas, aqui se hace al reves:
  1. generar muchas lecturas del tablero para (yin, yang)
  2. quedarse SOLO con las que dan los dos valores firmados
  3. medir el NULO: cuantas lecturas al azar pasarian ese filtro
  4. probar contra los candados unicamente las que pasen

LA LEY DEL NOMBRE (del Exp 306, medida)
---------------------------------------
  yellowblue·PRIMES -> primos    matrix·SUM·LIST -> sumas
  YINYANG           -> ni primos ni sumas: solo las dos mitades.
Por eso las lecturas con primos y con sumas van marcadas como CONTROL
NEGATIVO: deberian fallar, y si fallan confirman la ley.

QUE ES "FIRMADO"
----------------
  primo · cuadrado perfecto · potencia de 2 · multiplo de 13 que al dividir da
  primo · capicua. Todos criterios fijados ANTES de correr.
"""
import json, os, sys
from math import isqrt

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(BASE, "tablero_genesis_14x14.json")))


def isp(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def firma(v):
    """Que tiene de notable este numero. Criterios fijados antes de correr."""
    t = []
    if v <= 0:
        return t
    if isp(v):
        t.append("primo")
    r = isqrt(v)
    if r * r == v:
        t.append(f"{r}²")
    if v & (v - 1) == 0:
        t.append("2^n")
    if v % 13 == 0 and isp(v // 13):
        t.append(f"13×{v//13}")
    s = str(v)
    if len(s) > 2 and s == s[::-1]:
        t.append("capicua")
    return t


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
rowmaj = [(r, c) for r in range(14) for c in range(14)]
colmaj = [(r, c) for c in range(14) for r in range(14)]

# ulam centrado en el conejo (7,6) — el indexado de jahm1997
def ulam(cx, cy, n=14):
    pos = {}
    x = y = 0; d = 0; paso = 1; i = 1
    dirs = [(1, 0), (0, -1), (-1, 0), (0, 1)]
    while i <= n * n * 4:
        for _ in range(2):
            dx, dy = dirs[d % 4]
            for _ in range(paso):
                if 0 <= cy + y < n and 0 <= cx + x < n:
                    pos.setdefault((cy + y, cx + x), i)
                i += 1; x += dx; y += dy
            d += 1
        paso += 1
    return pos


ULAM = ulam(6, 7)

ORDENES = {
    "espiral 196": FULL,
    "espiral 192": SP192,
    "filas": rowmaj,
    "columnas": colmaj,
    "ulam(7,6)": sorted(ULAM, key=lambda p: ULAM[p]),
}

YIN = lambda ch: ch == "K"
YANG = lambda ch: ch in "WF"

print("=" * 78)
print("BUSQUEDA POR FIRMA — el criterio, antes de mirar")
print("=" * 78)
print("  referencia: yellowblueprimes dio 479 =", firma(479), " y 484 =", firma(484))
print()

resultados = []


def prueba(nombre, yin, yang, control=False):
    fy, fg = firma(yin), firma(yang)
    resultados.append((nombre, yin, yang, fy, fg, control))
    return bool(fy) and bool(fg)


for on, orden in ORDENES.items():
    cls = [g[r][c] for r, c in orden]
    n = len(cls)
    # A) concatenar las POSICIONES (sin sumar: la ley del nombre)
    py = [i + 1 for i, ch in enumerate(cls) if YIN(ch)]
    pg = [i + 1 for i, ch in enumerate(cls) if YANG(ch)]
    prueba(f"{on} · nº de celdas", len(py), len(pg))
    prueba(f"{on} · suma posiciones [CONTROL sumas]", sum(py), sum(pg), True)
    # B) el patron como numero binario
    b1 = int("".join("1" if YIN(ch) else "0" for ch in cls), 2)
    b2 = int("".join("1" if YANG(ch) else "0" for ch in cls), 2)
    prueba(f"{on} · patron binario", b1, b2)
    # C) rachas: cuantos bloques seguidos de cada clase
    ry = rg = 0; prev = None
    for ch in cls:
        cur = "K" if YIN(ch) else ("W" if YANG(ch) else "C")
        if cur != prev:
            if cur == "K": ry += 1
            elif cur == "W": rg += 1
        prev = cur
    prueba(f"{on} · nº de rachas", ry, rg)

# D) conteos por fila y por columna (sin sumar)
fy = int("".join(str(sum(1 for ch in row if ch == "K")) for row in g))
fg = int("".join(str(sum(1 for ch in row if ch in "WF")) for row in g))
prueba("filas · conteos concatenados", fy, fg)
cy = int("".join(str(sum(1 for row in g if row[i] == "K")) for i in range(14)))
cg = int("".join(str(sum(1 for row in g if row[i] in "WF")) for i in range(14)))
prueba("columnas · conteos concatenados", cy, cg)

# E) con primos [CONTROL NEGATIVO: la ley del nombre dice que NO]
P = [x for x in range(2, 1300) if isp(x)]
for on, orden in ORDENES.items():
    cls = [g[r][c] for r, c in orden]
    prueba(f"{on} · n-ésimo primo [CONTROL primos]",
           sum(P[i] for i, ch in enumerate(cls) if YIN(ch)),
           sum(P[i] for i, ch in enumerate(cls) if YANG(ch)), True)

# ------------------------------------------------------------------ informe
print(f"{'lectura':46s} {'yin':>12s} {'yang':>12s}  firma")
firmadas = []
for nombre, yin, yang, fy_, fg_, ctrl in resultados:
    marca = ""
    if fy_ and fg_:
        marca = f"★★ {','.join(fy_)} | {','.join(fg_)}"
        if not ctrl:
            firmadas.append((nombre, yin, yang))
    elif fy_ or fg_:
        marca = f"·  {','.join(fy_ + fg_)}"
    y1 = str(yin) if yin < 10 ** 12 else f"{len(str(yin))} dígitos"
    y2 = str(yang) if yang < 10 ** 12 else f"{len(str(yang))} dígitos"
    print(f"{nombre:46s} {y1:>12s} {y2:>12s}  {marca}")

print()
print("=" * 78)
print(f"LECTURAS CON LOS DOS VALORES FIRMADOS: {len(firmadas)}")
for n_, a, b in firmadas:
    print(f"  ★★ {n_}: yin={a} {firma(a)} · yang={b} {firma(b)}")
if not firmadas:
    print("  ninguna")

# ------------------------------------------------------------------- el nulo
import random
random.seed(7)
hit = 0
N = 20000
for _ in range(N):
    a = random.randint(80, 100); b = random.randint(80, 100)
    if firma(a) and firma(b):
        hit += 1
print(f"\nNULO (pares al azar del tamaño de los conteos 86/86): "
      f"{hit}/{N} = {100*hit/N:.1f}% pasarían el filtro")
print("  -> una firma doble en numeros de 2 cifras NO es rara. En numeros grandes sí.")
