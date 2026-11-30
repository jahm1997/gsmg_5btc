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

def es_alfa(b):
    # Letras a-z, A-Z, digitos 0-9, espacio, guion bajo
    return (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b in (32, 95, 45, 46)

def es_minuscula(b):
    # Exactamente como agda (lastwordsbeforearchichoice) y cfob (thispassword)
    return (97 <= b <= 122) or b == 32

def buscar_reemplazo(D_sub, rmin, rmax, B, filtro, tol=0, max_nodos=10_000_000):
    L = len(D_sub)
    nodos = hojas = 0
    aciertos = []
    pila = [(1, int(D_sub[0]), 0, 0, 0)]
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
                if sum(1 for x in bs if not filtro(x)) <= tol:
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
            if not filtro(a & 0xFF):
                nmal += 1
                if nmal > tol:
                    break
            nuevos += 1
            i -= 1
        if nmal > tol:
            continue
            
        pila.append((d + 1, P * 10, nuevos, nmal, cer + 1))
        pila.append((d + 1, P * 10 + int(D_sub[d]), nuevos, nmal, cer))
    return nodos, hojas, aciertos, False

def buscar_insercion(D, z, rmin, rmax, B, filtro, tol=0, max_nodos=10_000_000):
    n = len(D)
    L = n + z
    nodos = hojas = 0
    aciertos = []
    pila = [(1, 1, 0, int(D[0]), 0, 0)]
    while pila:
        d, cons, cer, P, chk, mal = pila.pop()
        nodos += 1
        if nodos > max_nodos:
            return nodos, hojas, aciertos, True
        rem = L - d
        if rem == 0:
            if rmin <= P <= rmax:
                hojas += 1
                bs = P.to_bytes(B, "big")
                if sum(1 for x in bs if not filtro(x)) <= tol:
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
            if not filtro(a & 0xFF):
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

print("="*75)
print("1. REEMPLAZO POR '0' EN DBBI Y FAED (FILTRO ALFANUMERICO Y MINUSCULAS)")
print("="*75)
for blk_name, blk_d in [("dbbi", DBBI_D), ("faed", FAED_D)]:
    for f_name, f_fn in [("minusculas (a-z)", es_minuscula), ("alfanumerico (a-zA-Z0-9)", es_alfa)]:
        t0 = time.time()
        nodos_tot = 0
        hits_tot = []
        cortes = 0
        for off in range(0, 20):
            D_sub = blk_d[off:]
            for rmin, rmax, B in _tramos(len(D_sub)):
                n, h, ac, c = buscar_reemplazo(D_sub, rmin, rmax, B, f_fn, tol=0)
                nodos_tot += n
                if c: cortes += 1
                for cer, P, bs in ac:
                    hits_tot.append((off, cer, bs))
        print(f"  {blk_name:4s} | {f_name:24s} -> nodos={nodos_tot:9,d}, cortes={cortes}, hits={len(hits_tot)} ({time.time()-t0:.2f}s)")
        for off, cer, bs in hits_tot[:5]:
            print(f"    [HIT] off={off}, ceros={cer}: {bs!r}")

print("\n" + "="*75)
print("2. INSERCION DE z CEROS EN FAED (z = 0..60, FILTRO MINUSCULAS Y ALFANUMERICO)")
print("="*75)
for f_name, f_fn in [("minusculas (a-z)", es_minuscula), ("alfanumerico (a-zA-Z0-9)", es_alfa)]:
    t0 = time.time()
    nodos_tot = 0
    hits_tot = []
    cortes = 0
    for z in range(0, 61):
        for rmin, rmax, B in _tramos(len(FAED_D) + z):
            n, h, ac, c = buscar_insercion(FAED_D, z, rmin, rmax, B, f_fn, tol=0)
            nodos_tot += n
            if c: cortes += 1
            for cer, P, bs in ac:
                hits_tot.append((z, bs))
    print(f"  faed | {f_name:24s} (z=0..60) -> nodos={nodos_tot:9,d}, cortes={cortes}, hits={len(hits_tot)} ({time.time()-t0:.2f}s)")
    for z, bs in hits_tot[:5]:
        print(f"    [HIT] z={z}: {bs!r}")

