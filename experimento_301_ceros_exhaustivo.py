"""
EXPERIMENTO 301 — "Some characters must be zeroed out", EXHAUSTIVO

LA PISTA (oficial, Navidad 2021):
    "Prime numbers required; some characters must be zeroed out"

LA OBSERVACION DE JAHM1997 (la buena):
    agda y cfob TIENEN el simbolo 'o' (=0) y SI descifran.
    dbbi y faed NO lo tienen y NO descifran.
    => a dbbi y faed les faltan ceros.

EL HUECO QUE LLENA ESTE EXPERIMENTO:
    Los 21 scripts previos de "zeroed out" probaron PATRONES CONCRETOS:
    las posiciones de 'o' de agda/cfob, las posiciones primas, mascaras de
    coprimos, el 101010... Todos son MUESTRAS de un espacio grande.
    Nadie lo recorrio ENTERO. Y el espacio es pequeno:

        dbbi, reemplazar k caracteres por 0 : C(91,k)   -> k<=4: 2.798.342
        dbbi, insertar k ceros              : C(91+k,k) -> k<=4: 3.321.960

    Esto lo recorre COMPLETO. El resultado no es una muestra: es un cierre.

METODO DE DECODIFICACION (el verificado de agda/cfob):
    simbolos abcdefghio -> digitos 1234567890
    leer como DECIMAL -> pasar a hex -> decodificar como ASCII

ORACULO:
    Primario: TODOS los bytes imprimibles. Para 38 bytes, p = 0.371^38 ~ 2e-17.
    En 6,1 M de candidatos los falsos positivos esperados son ~1e-10. Es decir:
    si algo pasa, es real.
    Secundario: se guarda el mejor ratio alcanzado, para saber cuan cerca
    estuvo lo mejor y no confundir "no hay nada" con "no mire bien".
"""
import json, os, sys, itertools
from math import comb

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

MAPA = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
MAPA["o"] = "0"


def a_digitos(s):
    return "".join(MAPA[c] for c in s if c in MAPA)


def decodifica(digitos):
    """decimal -> hex -> bytes. El metodo verificado de agda/cfob."""
    n = int(digitos)
    h = "%x" % n
    if len(h) % 2:
        h = "0" + h
    return bytes.fromhex(h)


def ratio(b):
    if not b:
        return 0.0
    return sum(1 for x in b if 32 <= x <= 126) / len(b)


# ----------------------------------------------------------------- C1 control
print("=" * 78)
print("C1 — CONTROL: los dos bloques que SI descifran")
print("=" * 78)
AGDA = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
CFOB = "cfobfdhgdobdgooiigdocdaoofidh"

ok = 0
for nombre, blk, esperado in [("agda", AGDA, b"lastwordsbeforearchichoice"),
                              ("cfob", CFOB, b"thispassword")]:
    got = decodifica(a_digitos(blk))
    bien = got == esperado
    ok += bien
    print(f"  [{'OK' if bien else 'FALLA'}] {nombre}: {len(blk)} simbolos -> {got!r}")

if ok != 2:
    print("\n!! El metodo de decodificacion no reproduce agda/cfob. ABORTADO.")
    sys.exit(1)
print("  => metodo verificado. Seguimos.\n")

# ------------------------------------------------------- frontera de bytes
d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
DBBI = a_digitos(d["dbbi"])
FAED = a_digitos(d["faed"])

print("=" * 78)
print("LA FRONTERA DE BYTES — por que agda/cfob cierran y dbbi/faed no")
print("=" * 78)
print(f"  {'bloque':8s} {'simb':>5s} {'bytes reales':>13s} {'byte lider':>11s}  imprimible?")
for nombre, blk in [("agda", AGDA), ("cfob", CFOB),
                    ("dbbi", d["dbbi"]), ("faed", d["faed"])]:
    b = decodifica(a_digitos(blk))
    lider = b[0]
    print(f"  {nombre:8s} {len(blk):5d} {len(b):13d} {lider:11d}  "
          f"{'SI' if 32 <= lider <= 126 else 'NO'}  ratio={ratio(b):.0%}")

# ------------------------------------------------------------ barrido exhaustivo
POT = [10 ** i for i in range(max(len(DBBI), len(FAED)) + 8)]


def barrido_reemplazo(digitos, kmax, etiqueta):
    """Reemplazar k digitos por 0. N' = N - d_i * 10^(n-1-i). Aritmetica pura."""
    n = len(digitos)
    N = int(digitos)
    val = [int(c) * POT[n - 1 - i] for i, c in enumerate(digitos)]
    total = 0
    mejor = (0.0, None, None)
    hits = []
    for k in range(kmax + 1):
        for combo in itertools.combinations(range(n), k):
            total += 1
            m = N
            for i in combo:
                m -= val[i]
            h = "%x" % m
            if len(h) % 2:
                h = "0" + h
            b = bytes.fromhex(h)
            r = ratio(b)
            if r > mejor[0]:
                mejor = (r, combo, b)
            if r == 1.0:
                hits.append((combo, b))
    return total, mejor, hits


def barrido_insercion(digitos, kmax, etiqueta):
    """Insertar k ceros. Se construye la cadena: C(n+k,k) variantes distintas."""
    n = len(digitos)
    total = 0
    mejor = (0.0, None, None)
    hits = []
    for k in range(kmax + 1):
        for slots in itertools.combinations_with_replacement(range(n + 1), k):
            total += 1
            s = digitos
            for p in reversed(slots):
                s = s[:p] + "0" + s[p:]
            b = decodifica(s)
            r = ratio(b)
            if r > mejor[0]:
                mejor = (r, slots, b)
            if r == 1.0:
                hits.append((slots, b))
    return total, mejor, hits


print("\n" + "=" * 78)
print("BARRIDO EXHAUSTIVO")
print("=" * 78)

RESUMEN = []
for nombre, digitos, kmax_r, kmax_i in [("dbbi", DBBI, 4, 4), ("faed", FAED, 2, 2)]:
    for modo, fn, kmax in [("reemplazo", barrido_reemplazo, kmax_r),
                           ("insercion", barrido_insercion, kmax_i)]:
        print(f"\n  {nombre} · {modo} · k=0..{kmax} ...", flush=True)
        total, mejor, hits = fn(digitos, kmax, nombre)
        r, donde, b = mejor
        print(f"    candidatos : {total:,}")
        print(f"    FP esperados (todo imprimible): {total * (0.371 ** len(b)):.2e}")
        print(f"    mejor ratio: {r:.1%}   en {donde}")
        print(f"    mejor bytes: {b[:48]!r}")
        print(f"    ACIERTOS (100% imprimible): {len(hits)}")
        for donde, bb in hits[:5]:
            print(f"      >>> {donde} -> {bb!r}")
        RESUMEN.append((nombre, modo, kmax, total, r, len(hits)))

print("\n" + "=" * 78)
print("RESUMEN")
print("=" * 78)
print(f"  {'bloque':8s} {'modo':11s} {'k':>3s} {'candidatos':>12s} {'mejor':>7s} {'aciertos':>9s}")
for nombre, modo, kmax, total, r, nh in RESUMEN:
    print(f"  {nombre:8s} {modo:11s} {kmax:3d} {total:12,d} {r:6.1%} {nh:9d}")
print(f"\n  TOTAL candidatos recorridos: {sum(x[3] for x in RESUMEN):,}")
