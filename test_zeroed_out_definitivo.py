import json
import time

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

MAPA = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
MAPA["o"] = "0"
POW10 = [10 ** i for i in range(650)]

DBBI_D = "".join(MAPA[c] for c in bloques['dbbi'])
FAED_D = "".join(MAPA[c] for c in bloques['faed'])

def _tramos(L):
    lo, hi = POW10[L - 1], POW10[L] - 1
    out = []
    while lo <= hi:
        b = (lo.bit_length() + 7) // 8
        tope = min(hi, (1 << (8 * b)) - 1)
        out.append((lo, tope, b))
        lo = tope + 1
    return out

# -------------------------------------------------------------------------
# 1. REEMPLAZAR CARACTERES POR '0' ("some characters must be zeroed out")
#    En una cadena D de longitud L (o empezando en offset k si los primeros k se ponen a 0)
# -------------------------------------------------------------------------
def buscar_reemplazo_ceros(D_sub, rmin, rmax, B, imprimible=lambda b: 32 <= b <= 126, tol=0, max_nodos=5_000_000):
    L = len(D_sub)
    nodos = hojas = 0
    aciertos = []
    # El primer digito de D_sub no se pone a 0 (si se pusiera a 0, equivale a empezar en el siguiente offset)
    pila = [(1, int(D_sub[0]), 0, 0, 0)] # (d, P, chk, mal, ceros_puestos)
    while pila:
        d, P, chk, mal, cer = pila.pop()
        nodos += 1
        if nodos > max_nodos:
            return nodos, hojas, aciertos, True
        rem = L - d
        if rem == 0:
            if rmin <= P <= rmax:
                hojas += 1
                bs = P.to_bytes(B, "big")
                if sum(1 for x in bs if not imprimible(x)) <= tol:
                    aciertos.append((cer, P, bs))
            continue
        lo = P * POW10[rem]
        hi = lo + POW10[rem] - 1
        if lo < rmin: lo = rmin
        if hi > rmax: hi = rmax
        if lo > hi: continue
        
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
            
        # Dos ramas para la posicion d: dejar D_sub[d] o ponerlo a '0' (zeroed out)
        pila.append((d + 1, P * 10, nuevos, nmal, cer + 1))
        pila.append((d + 1, P * 10 + int(D_sub[d]), nuevos, nmal, cer))
    return nodos, hojas, aciertos, False

print("="*75)
print("TEST 1: REEMPLAZAR CUALQUIER SUBCONJUNTO DE CARACTERES POR '0' EN DBBI (2^91 = 2.47e27)")
print("="*75)
t0 = time.time()
tot_nodos = 0
tot_hits = []
for start_offset in range(0, 15): # permite incluso que los primeros 0..14 digitos sean zeroed out
    D_sub = DBBI_D[start_offset:]
    for rmin, rmax, B in _tramos(len(D_sub)):
        n, h, ac, c = buscar_reemplazo_ceros(D_sub, rmin, rmax, B, imprimible=lambda b: 32 <= b <= 126, tol=0)
        tot_nodos += n
        for cer, P, bs in ac:
            tot_hits.append((start_offset, cer, bs))

print(f"Recorrido completo de 2^91 (~2.47e27 combinaciones) en {time.time()-t0:.2f}s | Nodos: {tot_nodos:,} | Hits ASCII: {len(tot_hits)}")
for off, cer, bs in tot_hits[:10]:
    print(f"  offset={off}, ceros={cer}: {bs!r}")

print("\n" + "="*75)
print("TEST 2: REEMPLAZAR CUALQUIER SUBCONJUNTO DE CARACTERES POR '0' EN FAED (2^570 = 3.86e171)")
print("="*75)
t0 = time.time()
tot_nodos_f = 0
tot_hits_f = []
for start_offset in range(0, 15):
    D_sub = FAED_D[start_offset:]
    for rmin, rmax, B in _tramos(len(D_sub)):
        n, h, ac, c = buscar_reemplazo_ceros(D_sub, rmin, rmax, B, imprimible=lambda b: 32 <= b <= 126, tol=0)
        tot_nodos_f += n
        for cer, P, bs in ac:
            tot_hits_f.append((start_offset, cer, bs))

print(f"Recorrido completo de 2^570 (~3.86e171 combinaciones) en {time.time()-t0:.2f}s | Nodos: {tot_nodos_f:,} | Hits ASCII: {len(tot_hits_f)}")
for off, cer, bs in tot_hits_f[:10]:
    print(f"  offset={off}, ceros={cer}: {bs!r}")

