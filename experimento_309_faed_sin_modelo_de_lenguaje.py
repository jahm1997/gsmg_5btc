"""
EXPERIMENTO 309 — faed: la prueba que NO se puede contaminar

EL PROBLEMA DE FONDO
--------------------
El Exp 106 "ancló" el tablero VIC de faed y sacó FOR HERE EVEN SOVIET, POINT TO
YIN y BIT HERE REVERSE. Después se descubrió que el corpus del solver estaba
inyectado con esas mismas frases (50 veces cada una): el algoritmo estaba
premiado por producirlas. Se rehizo limpio y dio z = -1,18 (y antes z = 0,20).

Pero rehacerlo "sin contaminar" sigue dependiendo de un modelo de lenguaje, y
cualquier modelo puede fabricar frases si se le deja buscar bastante.

LA SALIDA: UNA PRUEBA SIN MODELO
--------------------------------
Una sustitución monoalfabética CONSERVA EL PERFIL DE FRECUENCIAS. Da igual qué
letra sea cada símbolo: si faed fuera inglés cifrado por sustitución sobre el
tablero VIC, la distribución de sus tokens tendría que ser TAN SESGADA como la
del inglés (E=12,7 %, T=9,1 % … Z=0,07 %; entropía ~4,18 bits).

Si faed es mucho más PLANO, no es inglés bajo NINGUNA sustitución. Y eso se
mide sin solver, sin diccionario y sin corpus: es imposible de contaminar.

CONTROL POSITIVO
----------------
Se coge inglés real (el monólogo del Arquitecto, texto del propio autor), se
cifra con el MISMO tablero VIC, se tokeniza igual, y se mide. Debe dar el perfil
del inglés. Si el control sale bien y faed sale plano, la vía está cerrada.
"""
import json, math, os, random, sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

TABLERO = "FUBCDORA.LETHINGKYMVPS.JQZXW"   # el alfabeto VIC del poema de ajedrez
ESCAPES = ("g", "i")                        # los prefijos 1 y 4


def tokeniza(s, escapes=ESCAPES):
    """Un símbolo = un token, salvo los escapes, que se llevan el siguiente."""
    out = []
    i = 0
    while i < len(s):
        if s[i] in escapes and i + 1 < len(s):
            out.append(s[i:i + 2]); i += 2
        else:
            out.append(s[i]); i += 1
    return out


def entropia(xs):
    c = Counter(xs); n = len(xs)
    return -sum(v / n * math.log2(v / n) for v in c.values())


# ----------------------------------------------------------- referencia: inglés
FREQ_EN = [12.70, 9.06, 8.17, 7.51, 6.97, 6.75, 6.33, 6.09, 5.99, 4.25, 4.03,
           2.78, 2.76, 2.41, 2.36, 2.23, 2.02, 1.97, 1.93, 1.49, 0.98, 0.77,
           0.15, 0.15, 0.10, 0.07]
H_EN = -sum(p / 100 * math.log2(p / 100) for p in FREQ_EN)

print("=" * 78)
print("LA REFERENCIA — una sustitución NO cambia estas cifras")
print("=" * 78)
print(f"  inglés, 26 letras      : entropía {H_EN:.3f} bits · la más frecuente {FREQ_EN[0]:.1f} %")
print(f"  uniforme sobre 26      : entropía {math.log2(26):.3f} bits · cada una 3,85 %")
print(f"  -> si faed es inglés cifrado, su perfil debe parecerse al PRIMERO.\n")

# --------------------------------------------------------- control positivo
MON = "".join(c for c in open(os.path.join(BASE, "architect_full_monologue.txt")).read().lower()
              if c.isalpha())


def vic_cifra(texto, tablero=TABLERO):
    """Cifra con el tablero VIC: fila 0 = 1 símbolo, filas de escape = 2."""
    fila0 = [c for c in tablero[:11] if c != "."]       # 10 primeros sin puntos
    r1 = list(tablero[11:22])
    r2 = list(tablero[22:])
    sal = []
    letras = "abcdefghij"
    for ch in texto.upper():
        if ch in fila0:
            sal.append(letras[fila0.index(ch)])
        elif ch in r1:
            sal.append(ESCAPES[0] + letras[r1.index(ch) % 10])
        elif ch in r2:
            sal.append(ESCAPES[1] + letras[r2.index(ch) % 10])
    return "".join(sal)


ctrl_cifrado = vic_cifra(MON)
ctrl_tokens = tokeniza(ctrl_cifrado)

# ------------------------------------------------------------------- los datos
d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
faed_t = tokeniza(d["faed"])
dbbi_t = tokeniza(d["dbbi"])

print("=" * 78)
print("LA MEDICIÓN")
print("=" * 78)
print(f"  {'qué':38s} {'tokens':>7s} {'únicos':>7s} {'entropía':>9s} {'top-1':>7s} {'top-3':>7s}")


def informe(nombre, toks):
    c = Counter(toks); n = len(toks)
    top = [v / n * 100 for _, v in c.most_common(3)]
    H = entropia(toks)
    print(f"  {nombre:38s} {n:7d} {len(c):7d} {H:9.3f} {top[0]:6.1f}% {sum(top):6.1f}%")
    return H, top[0]


H_ctrl, t1_ctrl = informe("CONTROL: el monólogo cifrado con VIC", ctrl_tokens)
H_faed, t1_faed = informe("faed real", faed_t)
H_dbbi, t1_dbbi = informe("dbbi real", dbbi_t)

# aleatorio del mismo tamaño y alfabeto
random.seed(11)
al = list(set(faed_t))
rnd = [random.choice(al) for _ in range(len(faed_t))]
H_rnd, t1_rnd = informe("aleatorio uniforme (mismo alfabeto)", rnd)

print()
print("=" * 78)
print("EL VEREDICTO")
print("=" * 78)
print(f"  inglés cifrado (control) : entropía {H_ctrl:.3f} · la más frecuente {t1_ctrl:.1f} %")
print(f"  faed                     : entropía {H_faed:.3f} · la más frecuente {t1_faed:.1f} %")
print(f"  ruido uniforme           : entropía {H_rnd:.3f} · la más frecuente {t1_rnd:.1f} %")
print()
d_ing = abs(H_faed - H_ctrl)
d_rui = abs(H_faed - H_rnd)
print(f"  distancia de faed al INGLÉS CIFRADO : {d_ing:.3f} bits")
print(f"  distancia de faed al RUIDO UNIFORME : {d_rui:.3f} bits")
print()
if d_rui < d_ing:
    print("  >>> faed se parece MÁS AL RUIDO que al inglés cifrado.")
    print("      Y como una sustitución no cambia el perfil de frecuencias,")
    print("      NINGUNA asignación de letras puede convertir faed en inglés.")
    print("      Esto NO depende de ningún solver: no se puede contaminar.")
else:
    print("  >>> faed se parece más al inglés cifrado. La vía sigue viva.")
