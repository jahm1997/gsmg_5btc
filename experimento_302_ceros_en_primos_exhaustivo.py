"""
EXPERIMENTO 302 — "Prime numbers required; some characters must be zeroed out"
                   La lectura LITERAL, cerrada de forma EXHAUSTIVA.

POR QUE ESTE Y NO MAS FUERZA BRUTA CIEGA
----------------------------------------
El Exp 301 recorrio 6,45 M de candidatos (hasta 4 ceros) y dio 0. Pero midiendo
agda+cfob — los dos bloques que SI descifran — resulta que llevan 10 ceros en 92
simbolos, el 10,9 %, justo lo que se espera de un numero grande cualquiera.

Entonces a dbbi (91 simbolos, CERO ceros) no le faltan 3 ni 4: le faltan ~10.
Y el espacio real es C(101,10) = 1,9e13, tres millones de veces mayor que todo
lo que recorri. La fuerza bruta ciega esta MUERTA. Hace falta la regla.

LA REGLA QUE DA EL AUTOR
------------------------
    "PRIME NUMBERS required; SOME characters must be zeroed out"

Leido literal: los ceros van en posiciones PRIMAS, y "some" dice que es un
SUBCONJUNTO de ellas, no todas. Eso es exactamente 2^(numero de primos)
posibilidades — y eso SI cabe entero:

    dbbi: primos <= 91  -> 24 primos -> 2^24 = 16.777.216 subconjuntos

Este experimento recorre LOS 2^24 COMPLETOS, en los dos modos (reemplazar e
insertar), en indexado 1-based y 0-based. Al terminar, la lectura literal de la
pista del autor queda cerrada o resuelta. No muestreada: cerrada.

ORACULO: todos los bytes imprimibles. Para 38 bytes p = 0,371^38 ~ 2e-17, asi
que en 67 M de candidatos los falsos positivos esperados son ~1e-9.
Se registra ademas el mejor ratio alcanzado.
"""
import json, os, sys, time

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

MAPA = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
MAPA["o"] = "0"


def a_digitos(s):
    return "".join(MAPA[c] for c in s if c in MAPA)


def a_bytes(n):
    h = "%x" % n
    if len(h) % 2:
        h = "0" + h
    return bytes.fromhex(h)


def ratio(b):
    return sum(1 for x in b if 32 <= x <= 126) / len(b) if b else 0.0


# ------------------------------------------------------------------- control
AGDA = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
CFOB = "cfobfdhgdobdgooiigdocdaoofidh"
assert a_bytes(int(a_digitos(AGDA))) == b"lastwordsbeforearchichoice"
assert a_bytes(int(a_digitos(CFOB))) == b"thispassword"
print("C1 — control: agda y cfob decodifican bien. Metodo verificado.\n")

d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
DBBI = a_digitos(d["dbbi"])
N = len(DBBI)


def primos_hasta(n):
    return [x for x in range(2, n + 1) if all(x % y for y in range(2, int(x ** .5) + 1))]


print("=" * 78)
print("EL ESPACIO")
print("=" * 78)
for base, desc in [(1, "1-based ('first', su respuesta verificada)"), (0, "0-based ('zero')")]:
    ps = [p - base for p in primos_hasta(N)]
    ps = [p for p in ps if 0 <= p < N]
    print(f"  {desc:45s} {len(ps)} posiciones primas -> 2^{len(ps)} = {2**len(ps):,}")

# ------------------------------------------------------------------- barrido
POT = [10 ** i for i in range(N + 40)]


def barrido_reemplazo(posiciones):
    """Poner a 0 cualquier subconjunto de las posiciones dadas.
    N' = N - suma(d_i * 10^(n-1-i)). Codigo Gray: un solo +/- por paso."""
    base_n = int(DBBI)
    delta = [int(DBBI[i]) * POT[N - 1 - i] for i in posiciones]
    k = len(posiciones)
    cur = base_n
    mejor = (0.0, 0, None)
    hits = []
    prev = 0
    for g in range(1 << k):
        gray = g ^ (g >> 1)
        dif = gray ^ prev
        if dif:
            i = dif.bit_length() - 1
            cur += -delta[i] if (gray >> i) & 1 else delta[i]
            prev = gray
        b = a_bytes(cur)
        r = ratio(b)
        if r > mejor[0]:
            mejor = (r, gray, b)
        if r == 1.0:
            hits.append((gray, b))
    return (1 << k), mejor, hits


def barrido_insercion(posiciones):
    """Insertar un 0 antes de cualquier subconjunto de las posiciones dadas."""
    k = len(posiciones)
    mejor = (0.0, 0, None)
    hits = []
    for g in range(1 << k):
        s = DBBI
        for idx in range(k - 1, -1, -1):
            if (g >> idx) & 1:
                p = posiciones[idx]
                s = s[:p] + "0" + s[p:]
        b = a_bytes(int(s))
        r = ratio(b)
        if r > mejor[0]:
            mejor = (r, g, b)
        if r == 1.0:
            hits.append((g, b))
    return (1 << k), mejor, hits


print("\n" + "=" * 78)
print("BARRIDO EXHAUSTIVO SOBRE LOS SUBCONJUNTOS DE POSICIONES PRIMAS")
print("=" * 78)

RES = []
for base in (1, 0):
    ps = [p - base for p in primos_hasta(N)]
    ps = [p for p in ps if 0 <= p < N]
    for modo, fn in [("reemplazo", barrido_reemplazo), ("insercion", barrido_insercion)]:
        t0 = time.time()
        print(f"\n  dbbi · {modo} · primos {base}-based · 2^{len(ps)} ...", flush=True)
        total, mejor, hits = fn(ps)
        r, g, b = mejor
        dt = time.time() - t0
        print(f"    candidatos : {total:,}  ({dt:.0f}s)")
        print(f"    FP esperados: {total * (0.371 ** len(b)):.2e}")
        print(f"    mejor ratio : {r:.1%}  (mascara {g:#x}, {bin(g).count('1')} ceros)")
        print(f"    mejor bytes : {b[:44]!r}")
        print(f"    ACIERTOS    : {len(hits)}")
        for g2, bb in hits[:5]:
            print(f"      >>> mascara {g2:#x} -> {bb!r}")
        RES.append((base, modo, total, r, len(hits)))

print("\n" + "=" * 78)
print("RESUMEN")
print("=" * 78)
print(f"  {'base':6s} {'modo':11s} {'candidatos':>13s} {'mejor':>7s} {'aciertos':>9s}")
for base, modo, total, r, nh in RES:
    print(f"  {base}-based {modo:11s} {total:13,d} {r:6.1%} {nh:9d}")
print(f"\n  TOTAL: {sum(x[2] for x in RES):,} candidatos")
