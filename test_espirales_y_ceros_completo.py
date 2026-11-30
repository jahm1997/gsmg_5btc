import json
import time

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

MAPA = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
MAPA["o"] = "0"
POW10 = [10 ** i for i in range(660)]

dbbi_raw = bloques['dbbi']
faed_raw = bloques['faed']

def _tramos(L):
    lo, hi = POW10[L - 1], POW10[L] - 1
    out = []
    while lo <= hi:
        b = (lo.bit_length() + 7) // 8
        tope = min(hi, (1 << (8 * b)) - 1)
        out.append((lo, tope, b))
        lo = tope + 1
    return out

# Generador de espiral exacto de matrix.js (CCW empezando en [0,0] hacia abajo, derecha, arriba, izquierda)
def spiral_ccw_coords(R, C):
    visited = [[False]*C for _ in range(R)]
    # Direcciones CCW de matrix.js: Down (1,0), Right (0,1), Up (-1,0), Left (0,-1)
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r, c, d = 0, 0, 0
    coords = []
    for _ in range(R * C):
        coords.append((r, c))
        visited[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < R and 0 <= nc < C and not visited[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return coords

# Generador de espiral CW estandar: Right (0,1), Down (1,0), Left (0,-1), Up (-1,0)
def spiral_cw_coords(R, C):
    visited = [[False]*C for _ in range(R)]
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    r, c, d = 0, 0, 0
    coords = []
    for _ in range(R * C):
        coords.append((r, c))
        visited[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < R and 0 <= nc < C and not visited[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return coords

def generate_reindexings(s, dims):
    out = [("linear_fwd", s), ("linear_rev", s[::-1])]
    for R, C in dims:
        # 1. Leer por espiral de una matriz llenada por filas
        ccw = spiral_ccw_coords(R, C)
        cw  = spiral_cw_coords(R, C)
        s_read_ccw = "".join(s[r*C + c] for r, c in ccw)
        s_read_cw  = "".join(s[r*C + c] for r, c in cw)
        out.append((f"grid_{R}x{C}_read_ccw", s_read_ccw))
        out.append((f"grid_{R}x{C}_read_ccw_rev", s_read_ccw[::-1]))
        out.append((f"grid_{R}x{C}_read_cw", s_read_cw))
        
        # 2. Llenar la matriz en orden espiral y leer por filas (inversa del espiral)
        grid_ccw = [['']*C for _ in range(R)]
        for idx, (r, c) in enumerate(ccw):
            grid_ccw[r][c] = s[idx]
        s_fill_ccw = "".join("".join(row) for row in grid_ccw)
        out.append((f"grid_{R}x{C}_fill_ccw", s_fill_ccw))
        out.append((f"grid_{R}x{C}_fill_ccw_rev", s_fill_ccw[::-1]))
        
        # 3. Transpuesta (leer por columnas)
        s_cols = "".join(s[r*C + c] for c in range(C) for r in range(R))
        out.append((f"grid_{R}x{C}_cols", s_cols))
    return out

def buscar_insercion(D, z, rmin, rmax, B, filtro, max_nodos=500_000):
    n = len(D)
    L = n + z
    nodos = 0
    aciertos = []
    pila = [(1, 1, 0, int(D[0]), 0)]
    while pila:
        d, cons, cer, P, chk = pila.pop()
        nodos += 1
        if nodos > max_nodos:
            return nodos, aciertos, True
        rem = L - d
        if rem == 0:
            if rmin <= P <= rmax:
                bs = P.to_bytes(B, "big")
                if all(filtro(x) for x in bs):
                    aciertos.append(bs)
            continue
        lo = P * POW10[rem]
        hi = lo + POW10[rem] - 1
        if lo < rmin: lo = rmin
        if hi > rmax: hi = rmax
        if lo > hi: continue
        
        i = B - 1 - chk
        nuevos = chk
        ok = True
        while i >= 0:
            a = lo >> (8 * i)
            if a != (hi >> (8 * i)):
                break
            if not filtro(a & 0xFF):
                ok = False
                break
            nuevos += 1
            i -= 1
        if not ok:
            continue
            
        if cer < z:
            pila.append((d + 1, cons, cer + 1, P * 10, nuevos))
        if cons < n:
            pila.append((d + 1, cons + 1, cer, P * 10 + int(D[cons]), nuevos))
    return nodos, aciertos, False

def buscar_reemplazo(D, rmin, rmax, B, filtro, max_nodos=500_000):
    L = len(D)
    nodos = 0
    aciertos = []
    pila = [(1, int(D[0]), 0)]
    while pila:
        d, P, chk = pila.pop()
        nodos += 1
        if nodos > max_nodos:
            return nodos, aciertos, True
        rem = L - d
        if rem == 0:
            if rmin <= P <= rmax:
                bs = P.to_bytes(B, "big")
                if all(filtro(x) for x in bs):
                    aciertos.append(bs)
            continue
        lo = P * POW10[rem]
        hi = lo + POW10[rem] - 1
        if lo < rmin: lo = rmin
        if hi > rmax: hi = rmax
        if lo > hi: continue
        
        i = B - 1 - chk
        nuevos = chk
        ok = True
        while i >= 0:
            a = lo >> (8 * i)
            if a != (hi >> (8 * i)):
                break
            if not filtro(a & 0xFF):
                ok = False
                break
            nuevos += 1
            i -= 1
        if not ok:
            continue
            
        pila.append((d + 1, P * 10, nuevos))
        pila.append((d + 1, P * 10 + int(D[d]), nuevos))
    return nodos, aciertos, False

filtros = [
    ("lowercase_space", lambda b: (97 <= b <= 122) or b == 32),
    ("letters_space",   lambda b: (97 <= b <= 122) or (65 <= b <= 90) or b == 32),
    ("hex_lower",       lambda b: (48 <= b <= 57) or (97 <= b <= 102)),
    ("digits_only",     lambda b: (48 <= b <= 57)),
]

t0 = time.time()
print("=== PROBANDO TODAS LAS ESPIRALES CCW/CW DE MATRIX.JS + INSERCION/REEMPLAZO DE CEROS ===")

dbbi_variants = generate_reindexings(dbbi_raw, [(7, 13), (13, 7)])
faed_variants = generate_reindexings(faed_raw, [(19, 30), (30, 19), (15, 38), (38, 15), (10, 57), (57, 10), (6, 95), (95, 6)])

for blk_label, variants, max_z in [("dbbi", dbbi_variants, 25), ("faed", faed_variants, 60)]:
    tot_nodos = 0
    hits = []
    for vname, s in variants:
        D = "".join(MAPA[c] for c in s)
        for fname, ffn in filtros:
            # 1. Reemplazo
            for rmin, rmax, B in _tramos(len(D)):
                n, ac, _ = buscar_reemplazo(D, rmin, rmax, B, ffn)
                tot_nodos += n
                for bs in ac:
                    hits.append((vname, "replace", 0, fname, bs))
            # 2. Insercion z=0..max_z
            for z in range(0, max_z + 1):
                for rmin, rmax, B in _tramos(len(D) + z):
                    n, ac, _ = buscar_insercion(D, z, rmin, rmax, B, ffn)
                    tot_nodos += n
                    for bs in ac:
                        hits.append((vname, "insert", z, fname, bs))
    print(f"Bloque {blk_label:4s}: {len(variants)} geometrías × 4 filtros × (reemplazo + z=0..{max_z}) | Nodos={tot_nodos:,} | Hits={len(hits)} ({time.time()-t0:.2f}s)")
    for h in hits[:10]:
        print("  [HIT]", h)

