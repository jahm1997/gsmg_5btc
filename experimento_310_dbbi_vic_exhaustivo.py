"""
EXPERIMENTO 310 — dbbi descifrado como tablero VIC, EXHAUSTIVO y CON NULO

POR QUE ASI Y NO CON UN SOLVER
------------------------------
El Exp 106 usó hill-climbing con modelo de lenguaje y fabricó frases (el corpus
estaba inyectado). Aquí NO se busca el tablero: se USA el del propio autor, el
de la Fase 3.2, ya verificado sobre los 149 dígitos:

    FUBCDORA.LETHINGKYMVPS.JQZXW      (28 = 8 + 10 + 10)
    fila 0 (1 dígito) : dígitos 0,2,3,5,6,7,8,9 -> F U B C D O R A
    fila 1 (escape 1) : 1x -> . L E T H I N G K Y
    fila 4 (escape 4) : 4x -> M V P S . J Q Z X W

Lo único desconocido es qué dígito es cada letra de dbbi. Como b y e son los
escapes medidos (z=+4,97 y +2,63, 1 entre 20.000), tienen que ser los dígitos
1 y 4. Las otras 7 letras reparten los 8 dígitos restantes.

    2 (cuál escape es 1) x 8!/1! = 80.640 asignaciones -> SE RECORREN TODAS.

EL ORACULO, FIJADO ANTES
------------------------
Número de palabras inglesas de >=4 letras de una lista corta y fija, encontradas
en el texto descifrado. Sin corpus del puzzle, sin frases objetivo, sin pesos.

EL NULO, QUE ES LO QUE DECIDE
-----------------------------
Se repite la MISMA búsqueda exhaustiva sobre 20 barajados de dbbi. Si el mejor
real no supera a los mejores barajados, no hay nada. Es el control que el
Exp 106 nunca tuvo.
"""
import json, os, random, sys, itertools
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

TAB = "FUBCDORA.LETHINGKYMVPS.JQZXW"
FILA0 = list(TAB[:8])          # dígitos 0,2,3,5,6,7,8,9
D0 = [0, 2, 3, 5, 6, 7, 8, 9]
FILA1 = list(TAB[8:18])        # escape 1
FILA4 = list(TAB[18:])         # escape 4
assert len(FILA0) == 8 and len(FILA1) == 10 and len(FILA4) == 10

MAPA0 = {d: FILA0[i] for i, d in enumerate(D0)}

PALABRAS = set("""that this with have from they been were will would there their what
about which when make time just know take than into your over then them these only
come some more very like look first also after back other many well even want because
any give most find tell here thing where right good through should those still life
down work year people think much before great little world house place case point
government company number group problem fact hand part high keep last long same
password private keys bitcoin answer puzzle prime yellow blue yin yang reverse""".split())


def decodifica(s, asig):
    """asig: letra -> dígito. Devuelve el texto llano según el tablero del autor."""
    dig = [asig[c] for c in s]
    out = []
    i = 0
    n = len(dig)
    while i < n:
        d = dig[i]
        if d == 1:
            if i + 1 >= n:
                return None
            out.append(FILA1[dig[i + 1]]); i += 2
        elif d == 4:
            if i + 1 >= n:
                return None
            out.append(FILA4[dig[i + 1]]); i += 2
        else:
            if d not in MAPA0:
                return None
            out.append(MAPA0[d]); i += 1
    return "".join(out)


def puntua(t):
    """Oráculo fijado antes: palabras de >=4 letras de la lista corta."""
    t = t.lower().replace(".", "")
    return sum(1 for w in PALABRAS if w in t)


def barrido(s):
    """Recorre TODAS las asignaciones. Devuelve (mejor_puntuacion, mejor_texto)."""
    letras = sorted(set(s))
    otras = [c for c in letras if c not in ("b", "e")]
    resto = [d for d in range(10) if d not in (1, 4)]
    mejor = (-1, None, None)
    for be in ((1, 4), (4, 1)):
        for perm in itertools.permutations(resto, len(otras)):
            asig = {"b": be[0], "e": be[1]}
            asig.update(dict(zip(otras, perm)))
            t = decodifica(s, asig)
            if t is None:
                continue
            p = puntua(t)
            if p > mejor[0]:
                mejor = (p, t, dict(asig))
    return mejor


d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
DBBI = d["dbbi"]

print("=" * 78)
print("EL BARRIDO EXHAUSTIVO")
print("=" * 78)
letras = sorted(set(DBBI))
otras = [c for c in letras if c not in ("b", "e")]
total = 2
for k in range(len(otras)):
    total *= (8 - k)
print(f"  letras distintas en dbbi : {len(letras)} -> {''.join(letras)}")
print(f"  b y e fijadas como escapes 1 y 4, las otras {len(otras)} reparten 8 dígitos")
print(f"  asignaciones a recorrer  : {total:,}\n")

p_real, t_real, asig_real = barrido(DBBI)
print(f"  MEJOR REAL : puntuación {p_real}")
print(f"  texto      : {t_real!r}")

print("\n" + "=" * 78)
print("EL NULO — la misma búsqueda sobre 20 barajados de dbbi")
print("=" * 78)
random.seed(42)
nulos = []
for k in range(20):
    sh = list(DBBI); random.shuffle(sh)
    p, t, _ = barrido("".join(sh))
    nulos.append(p)
    if k < 3:
        print(f"  barajado {k+1}: puntuación {p}  {t[:50]!r}")
m = sum(nulos) / len(nulos)
sd = (sum((x - m) ** 2 for x in nulos) / len(nulos)) ** .5
print(f"\n  barajados: media {m:.2f} · sd {sd:.2f} · máximo {max(nulos)}")
print(f"  real     : {p_real}")
if sd > 0:
    print(f"  z del real contra el nulo: {(p_real-m)/sd:+.2f}")
print(f"  ¿cuántos barajados igualan o superan al real? {sum(1 for x in nulos if x>=p_real)} de 20")
print()
if p_real > max(nulos):
    print("  >>> el real SUPERA a los 20 barajados. Merece mirarse de cerca.")
else:
    print("  >>> el real NO supera a los barajados: lo que sale es lo que sale")
    print("      de cualquier cadena con esas frecuencias. No hay texto ahí.")
