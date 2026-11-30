"""
EXPERIMENTO 311 — faed descifrado como tablero VIC, EXHAUSTIVO y CON NULO

Mismo método que el Exp 310 (que cerró dbbi), ahora sobre faed. Y aquí la prueba
es MUCHO más potente: faed da 436 letras de texto llano contra las 63 de dbbi.
Con 436 letras, si hubiera inglés, un conteo de palabras lo ve sin discusión.

SIN SOLVER. Se usa el tablero del propio autor, el de la Fase 3.2:
    FUBCDORA.LETHINGKYMVPS.JQZXW
y se recorren TODAS las asignaciones de letra a dígito con g e i como escapes
(los medidos: g a z=+5,82, i a z=+1,55).

Esto es exactamente lo que el Exp 106 intentó con hill-climbing contaminado,
hecho de forma que no se puede contaminar: sin búsqueda guiada, sin corpus del
puzzle, y con el nulo de barajados que aquel nunca tuvo.
"""
import json, os, random, sys, itertools, time
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

TAB = "FUBCDORA.LETHINGKYMVPS.JQZXW"
FILA0 = list(TAB[:8]); D0 = [0, 2, 3, 5, 6, 7, 8, 9]
FILA1 = list(TAB[8:18]); FILA4 = list(TAB[18:])
MAPA0 = {d: FILA0[i] for i, d in enumerate(D0)}

PALABRAS = set("""that this with have from they been were will would there their what
about which when make time just know take than into your over then them these only
come some more very like look first also after back other many well even want because
any give most find tell here thing where right good through should those still life
down work year people think much before great little world house place case point
government company number group problem fact hand part high keep last long same
password private keys bitcoin answer puzzle prime yellow blue reverse soviet point""".split())


def decodifica(dig):
    out = []; i = 0; n = len(dig)
    while i < n:
        d = dig[i]
        if d == 1:
            if i + 1 >= n: break
            out.append(FILA1[dig[i + 1]]); i += 2
        elif d == 4:
            if i + 1 >= n: break
            out.append(FILA4[dig[i + 1]]); i += 2
        else:
            c = MAPA0.get(d)
            if c is None: return None
            out.append(c); i += 1
    return "".join(out)


def puntua(t):
    t = t.lower().replace(".", "")
    return sum(1 for w in PALABRAS if w in t)


def barrido(s, escapes):
    letras = sorted(set(s))
    otras = [c for c in letras if c not in escapes]
    resto = [d for d in range(10) if d not in (1, 4)]
    mejor = (-1, None)
    for be in ((1, 4), (4, 1)):
        base = {escapes[0]: be[0], escapes[1]: be[1]}
        for perm in itertools.permutations(resto, len(otras)):
            asig = dict(base); asig.update(dict(zip(otras, perm)))
            dig = [asig[c] for c in s]
            t = decodifica(dig)
            if t is None: continue
            p = puntua(t)
            if p > mejor[0]: mejor = (p, t)
    return mejor


d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
FAED = d["faed"]
ESC = ("g", "i")

print("=" * 78)
print("faed · BARRIDO EXHAUSTIVO con el tablero del autor")
print("=" * 78)
letras = sorted(set(FAED))
otras = [c for c in letras if c not in ESC]
tot = 2
for k in range(len(otras)): tot *= (8 - k)
print(f"  570 símbolos · escapes {ESC} (medidos) · {len(otras)} letras reparten 8 dígitos")
print(f"  asignaciones a recorrer: {tot:,}")

t0 = time.time()
p_real, t_real = barrido(FAED, ESC)
print(f"\n  MEJOR REAL : puntuación {p_real}   ({time.time()-t0:.0f}s)")
print(f"  longitud del texto llano: {len(t_real)} letras")
print(f"  texto (primeros 120): {t_real[:120]!r}")

N = 12
print("\n" + "=" * 78)
print(f"EL NULO — la misma búsqueda sobre {N} barajados de faed")
print("=" * 78)
random.seed(7)
nulos = []
for k in range(N):
    sh = list(FAED); random.shuffle(sh)
    p, t = barrido("".join(sh), ESC)
    nulos.append(p)
    if k < 3:
        print(f"  barajado {k+1}: puntuación {p}  {t[:60]!r}")
m = sum(nulos) / len(nulos)
sd = (sum((x - m) ** 2 for x in nulos) / len(nulos)) ** .5
print(f"\n  barajados: media {m:.2f} · sd {sd:.2f} · máximo {max(nulos)}")
print(f"  real     : {p_real}")
if sd > 0:
    print(f"  z del real contra el nulo: {(p_real-m)/sd:+.2f}")
sup = sum(1 for x in nulos if x >= p_real)
print(f"  ¿cuántos barajados igualan o superan al real? {sup} de {N}")
print()
if p_real > max(nulos):
    print("  >>> el real SUPERA a todos los barajados. Mirar de cerca.")
else:
    print("  >>> el real NO supera a los barajados. Con 436 letras, si hubiera")
    print("      inglés se vería. No lo hay bajo este tablero.")
