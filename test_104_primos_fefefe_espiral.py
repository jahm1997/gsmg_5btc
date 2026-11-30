import json

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91
faed = bloques['faed'] # 570
abba1 = bloques['abba1'] # 104

def is_prime(n):
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

# Primos 1-based (2..570) -> 104 primos exactos!
primes_1based_570 = [i - 1 for i in range(1, 571) if is_prime(i)]
# Primos 0-based (2..569) -> 104 primos exactos!
primes_0based_570 = [i for i in range(0, 570) if is_prime(i)]

primes_1based_91 = [i - 1 for i in range(1, 92) if is_prime(i)]
primes_0based_91 = [i for i in range(0, 91) if is_prime(i)]

print(f"Primos en 1..570: {len(primes_1based_570)} (104 bits = 13 bytes exactos!)")
print(f"Primos en 0..569: {len(primes_0based_570)} (104 bits = 13 bytes exactos!)")
print(f"Primos en 1..91:  {len(primes_1based_91)} (24 bits = 3 bytes exactos!)")
print(f"Primos en 0..90:  {len(primes_0based_91)} (24 bits = 3 bytes exactos!)")

# Generadores de indexado de array (como pide 'if you know how the array is indexed ofc')
def spiral_coords(R, C, dirs):
    visited = [[False]*C for _ in range(R)]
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

def get_indexed_arrays(s, dims):
    res = [("linear_fwd", s), ("linear_rev", s[::-1])]
    ccw_dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)] # matrix.js exacto
    cw_dirs  = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    for R, C in dims:
        # Filas serpiente (boustrophedon)
        snake = "".join(s[r*C:(r+1)*C] if r % 2 == 0 else s[r*C:(r+1)*C][::-1] for r in range(R))
        res.append((f"{R}x{C}_snake", snake))
        # Columnas
        cols = "".join(s[r*C + c] for c in range(C) for r in range(R))
        res.append((f"{R}x{C}_cols", cols))
        # Espirales CCW y CW (lectura y llenado)
        for dname, dirs in [("ccw", ccw_dirs), ("cw", cw_dirs)]:
            sp = spiral_coords(R, C, dirs)
            read_sp = "".join(s[r*C + c] for r, c in sp)
            res.append((f"{R}x{C}_read_{dname}", read_sp))
            res.append((f"{R}x{C}_read_{dname}_rev", read_sp[::-1]))
            grid = [['']*C for _ in range(R)]
            for idx, (r, c) in enumerate(sp):
                grid[r][c] = s[idx]
            fill_sp = "".join("".join(row) for row in grid)
            res.append((f"{R}x{C}_fill_{dname}", fill_sp))
            res.append((f"{R}x{C}_fill_{dname}_rev", fill_sp[::-1]))
    return res

# Reglas binarias de 'fefefe = 101 010' y 'primes zeroed out':
# 1. fefefe = 101010 -> primos {b,c,e,g}={2,3,5,7} -> '0', compuestos {a,d,f,h,i}={1,4,6,8,9} -> '1'
# 2. Inversa -> primos {b,c,e,g} -> '1', compuestos -> '0'
# 3. Paridad -> pares {b,d,f,h}={2,4,6,8} -> '1', impares {a,c,e,g,i}={1,3,5,7,9} -> '0' (nota: f=6->1, e=5->0 tambien cumple fefefe=101010!)
# 4. Vocales {a,e,i} -> '0', consonantes {b,c,d,f,g,h} -> '1' (nota: f->1, e->0 TAMBIEN cumple fefefe=101010!)
bit_rules = [
    ("primes_zeroed (b,c,e,g->0)", lambda c: '0' if c in 'bceg' else '1'),
    ("primes_ones   (b,c,e,g->1)", lambda c: '1' if c in 'bceg' else '0'),
    ("even_1_odd_0  (f=6->1,e=5->0)", lambda c: '1' if c in 'bdfh' else '0'),
    ("even_0_odd_1  (f=6->0,e=5->1)", lambda c: '0' if c in 'bdfh' else '1'),
    ("cons_1_vow_0  (f->1,e->0)", lambda c: '0' if c in 'aei' else '1'),
    ("cons_0_vow_1  (f->0,e->1)", lambda c: '1' if c in 'aei' else '0'),
]

def bits_to_bytes(bstr, lsb_first=False):
    out = []
    for i in range(0, len(bstr), 8):
        chunk = bstr[i:i+8]
        if len(chunk) == 8:
            if lsb_first:
                chunk = chunk[::-1]
            out.append(int(chunk, 2))
    return bytes(out)

faed_arrays = get_indexed_arrays(faed, [(19, 30), (30, 19), (15, 38), (38, 15), (10, 57), (57, 10), (6, 95), (95, 6), (5, 114), (114, 5)])
dbbi_arrays = get_indexed_arrays(dbbi, [(7, 13), (13, 7)])

print("\n=== BUSCANDO CADENAS LEGIBLES EN LOS 104 BITS PRIMOS DE FAED (13 BYTES) ===")
hits_13 = []
for aname, arr in faed_arrays:
    for pname, p_idx in [("1based", primes_1based_570), ("0based", primes_0based_570)]:
        sub_104 = "".join(arr[i] for i in p_idx)
        for rname, rfn in bit_rules:
            bstr = "".join(rfn(c) for c in sub_104)
            # Tambien probar XOR con abba1 (104 bits)!
            abba_bstr = "".join('0' if c == 'a' else '1' for c in abba1)
            bstr_xor = "".join('1' if b1 != b2 else '0' for b1, b2 in zip(bstr, abba_bstr))
            for xtag, bs_bits in [("direct", bstr), ("xor_abba1", bstr_xor)]:
                for lsb in (False, True):
                    raw = bits_to_bytes(bs_bits, lsb)
                    printable = sum(1 for b in raw if 32 <= b <= 126)
                    alpha_cnt = sum(1 for b in raw if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57))
                    if printable >= 12 or alpha_cnt >= 11:
                        hits_13.append((printable, alpha_cnt, aname, pname, rname, xtag, lsb, raw))

hits_13.sort(key=lambda x: (x[1], x[0]), reverse=True)
print(f"Candidatos con >=11 alfanumericos o >=12 imprimibles de 13 bytes: {len(hits_13)}")
for h in hits_13[:20]:
    print(f"  alpha={h[1]}/13, pr={h[0]}/13 | {h[2]} | {h[3]} | {h[4]} | {h[5]} | lsb={h[6]} -> {h[7]!r}")

print("\n=== BUSCANDO EN LOS 24 BITS PRIMOS DE DBBI (3 BYTES) ===")
hits_3 = []
for aname, arr in dbbi_arrays:
    for pname, p_idx in [("1based", primes_1based_91), ("0based", primes_0based_91)]:
        sub_24 = "".join(arr[i] for i in p_idx)
        for rname, rfn in bit_rules:
            bstr = "".join(rfn(c) for c in sub_24)
            for lsb in (False, True):
                raw = bits_to_bytes(bstr, lsb)
                if all((97 <= b <= 122) or (48 <= b <= 57) for b in raw):
                    hits_3.append((aname, pname, rname, lsb, raw))

print(f"Candidatos de 3 bytes 100% minusculas/digitos en dbbi: {len(hits_3)}")
for h in hits_3[:25]:
    print(f"  {h[0]:22s} | {h[1]} | {h[2]:30s} | lsb={str(h[3]):5s} -> {h[4]!r}")

