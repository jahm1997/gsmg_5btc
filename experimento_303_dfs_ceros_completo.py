"""
EXPERIMENTO 303 — dbbi con la REGLA DE LOS 10 CEROS, cerrado COMPLETO

EL PROBLEMA
-----------
El Exp 302 midio que a dbbi le faltan ~10 ceros, y que el espacio es
C(101,10) = 1,9e13. Eso no se recorre por fuerza bruta.

LA SALIDA: NO HAY QUE RECORRERLO
--------------------------------
Construyendo el numero de IZQUIERDA A DERECHA, cada digito decimal que se fija
determina log2(10)/8 = 0,415 bytes del resultado. Es decir: con 20 digitos
puestos ya estan determinados ~8 bytes, y si alguno no es ASCII imprimible,
TODA esa rama muere — millones de combinaciones de un golpe.

(De derecha a izquierda solo se determinan d/8 = 0,125 bytes por digito, que es
por que esa direccion no sirve: 6,6e9 nodos.)

Con poda por intervalos: el frente se queda en decenas de nodos y el arbol
entero cabe en segundos. Esto NO es una muestra: recorre el espacio COMPLETO
para cada z.

COMO SE PODA
------------
Con d digitos puestos formando el prefijo P, el numero final cumple
    N en [ P*10^(L-d) , (P+1)*10^(L-d) )
Todo byte que valga lo mismo en los dos extremos del intervalo ya esta
DETERMINADO, aunque falten 80 digitos. Se comprueba, y si no es imprimible se
corta la rama.

CONTROL POSITIVO
----------------
A agda y cfob (que SI descifran) se les quitan sus ceros y se le pide a la
busqueda que los vuelva a encontrar. Si los encuentra, el metodo sirve.
"""
import json, os, sys, time

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
MAPA = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
MAPA["o"] = "0"
POW10 = [10 ** i for i in range(800)]


def a_digitos(s):
    return "".join(MAPA[c] for c in s if c in MAPA)


def n_bytes(L):
    """Bytes de un numero de exactamente L digitos decimales (lider != 0)."""
    b1 = (int(POW10[L - 1]).bit_length() + 7) // 8
    b2 = ((POW10[L] - 1).bit_length() + 7) // 8
    return b1, b2


def _tramos(L):
    """Los numeros de L digitos NO siempre tienen el mismo numero de bytes.
    Se parte el rango [10^(L-1), 10^L-1] en tramos donde SI es constante.
    (Sin esto, la extraccion de bytes se desalinea y se pierden soluciones.)"""
    lo, hi = POW10[L - 1], POW10[L] - 1
    out = []
    while lo <= hi:
        b = (lo.bit_length() + 7) // 8
        tope = min(hi, (1 << (8 * b)) - 1)
        out.append((lo, tope, b))
        lo = tope + 1
    return out


def buscar_tramo(D, z, rmin, rmax, B, imprimible=lambda b: 32 <= b <= 126, tope=None,
                 tol=0):
    """Recorre COMPLETO el espacio de insertar exactamente z ceros en D
    (sin cero a la izquierda), restringido a N en [rmin, rmax], donde todos
    los numeros tienen exactamente B bytes."""
    n = len(D)
    L = n + z
    nodos = hojas = 0
    aciertos = []
    # pila: (digitos, consumidos, ceros, prefijo, bytes_comprobados, fallos_usados)
    pila = [(1, 1, 0, int(D[0]), 0, 0)]
    while pila:
        d, cons, cer, P, chk, mal = pila.pop()
        nodos += 1
        if tope and nodos > tope:
            return nodos, hojas, aciertos, True

        rem = L - d
        if rem == 0:
            if rmin <= P <= rmax:
                hojas += 1
                bs = P.to_bytes(B, "big")
                if sum(1 for x in bs if not imprimible(x)) <= tol:
                    aciertos.append((P, bs))
            continue

        lo = P * POW10[rem]
        hi = lo + POW10[rem] - 1
        if lo < rmin:
            lo = rmin
        if hi > rmax:
            hi = rmax
        if lo > hi:
            continue  # la rama entera cae fuera de este tramo

        i = B - 1 - chk
        nuevos, nmal = chk, mal
        while i >= 0:
            a = lo >> (8 * i)
            if a != (hi >> (8 * i)):
                break
            if not imprimible(a & 0xFF):
                nmal += 1
                if nmal > tol:
                    break
            nuevos += 1
            i -= 1
        if nmal > tol:
            continue

        if cer < z:
            pila.append((d + 1, cons, cer + 1, P * 10, nuevos, nmal))
        if cons < n:
            pila.append((d + 1, cons + 1, cer, P * 10 + int(D[cons]), nuevos, nmal))

    return nodos, hojas, aciertos, False


def buscar(digitos, z, imprimible=lambda b: 32 <= b <= 126, tope=None, tol=0):
    """Suma de todos los tramos de byte-longitud constante. Cobertura COMPLETA."""
    n_, h_, a_, c_ = 0, 0, [], False
    for rmin, rmax, B in _tramos(len(digitos) + z):
        a, b, c, d = buscar_tramo(digitos, z, rmin, rmax, B, imprimible, tope, tol)
        n_ += a
        h_ += b
        a_ += c
        c_ = c_ or d
    return n_, h_, a_, c_


# ----------------------------------------------------------------- CONTROLES
print("=" * 78)
print("C1 — CONTROL POSITIVO: quitarle los ceros a agda/cfob y hacer que los reencuentre")
print("=" * 78)
AGDA = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
CFOB = "cfobfdhgdobdgooiigdocdaoofidh"

ctrl_ok = 0
for nombre, blk, esperado in [("agda", AGDA, b"lastwordsbeforearchichoice"),
                              ("cfob", CFOB, b"thispassword")]:
    full = a_digitos(blk)
    sin = full.replace("0", "")
    z = len(full) - len(sin)
    t0 = time.time()
    nodos, hojas, hits, corte = buscar(sin, z)
    enc = any(bs == esperado for _, bs in hits)
    ctrl_ok += enc
    print(f"  {nombre}: {len(sin)} digitos sin cero, z={z} -> espacio C({len(full)},{z})")
    print(f"    nodos={nodos:,}  hojas={hojas:,}  soluciones={len(hits)}  ({time.time()-t0:.1f}s)")
    print(f"    [{'OK' if enc else 'FALLA'}] reencuentra {esperado!r}")
    for P, bs in hits[:4]:
        print(f"      · {bs!r}")

if ctrl_ok != 2:
    print("\n!! La busqueda no reencuentra los ceros conocidos. ABORTADO.")
    sys.exit(1)
print("  => el metodo reencuentra los ceros verdaderos. Seguimos.\n")

# ------------------------------------------------------------------- dbbi
d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
DBBI = a_digitos(d["dbbi"])

print("=" * 78)
print("dbbi — BARRIDO COMPLETO PARA CADA NUMERO DE CEROS")
print("=" * 78)
print("  (la regla de los 10 dice que la respuesta, si existe, esta cerca de z=10)")
print()
print(f"  {'z':>3s} {'L':>4s} {'espacio C(L,z)':>16s} {'nodos':>12s} {'hojas':>10s} {'aciertos':>9s} {'s':>6s}")

from math import comb
GRAN = []
for tol in (0, 1, 2, 3):
    print(f"\n  --- tolerancia: hasta {tol} byte(s) NO imprimible(s) ---")
    total_espacio = total_nodos = 0
    todos = []
    for z in range(0, 16):
        t0 = time.time()
        nodos, hojas, hits, corte = buscar(DBBI, z, tope=300_000_000, tol=tol)
        esp = comb(91 + z, z)
        total_espacio += esp
        total_nodos += nodos
        todos.extend(hits)
        if nodos > 5000 or hits or corte:
            print(f"  {z:3d} {91+z:4d} {esp:16,d} {nodos:12,d} {hojas:10,d} "
                  f"{len(hits):9d} {time.time()-t0:6.1f}{' CORTADO' if corte else ''}")
        for P, bs in hits[:3]:
            print(f"        >>> {bs!r}")
    print(f"    espacio cubierto {total_espacio:,} · nodos {total_nodos:,} "
          f"· ACIERTOS {len(todos)}")
    GRAN.append((tol, total_espacio, total_nodos, len(todos)))

print("\n" + "=" * 78)
print("RESUMEN")
print("=" * 78)
print(f"  {'tol':>4s} {'espacio cubierto':>26s} {'nodos':>13s} {'aciertos':>9s}")
for tol, esp, nod, nh in GRAN:
    print(f"  {tol:4d} {esp:26,d} {nod:13,d} {nh:9d}")
print(f"\n  El espacio es el mismo en las 4 filas ({GRAN[0][1]:,} candidatos);")
print("  lo que cambia es cuanta impureza se le permite al plano.")
