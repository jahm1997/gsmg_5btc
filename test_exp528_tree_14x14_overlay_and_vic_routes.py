"""
Exp 528: Complemento de Auditoria Estricta (/strict-compliance - Seccion 11) para los Puntos 1 y 4:
1) Cruce de Transposicion por Ruta (Relampago Flameante / Zigzag / Espiral / 3 Pilares Sefiroticos)
   CON "Zeroed Out" (reemplazar uno de los digitos {a..i} por '0', p.ej. 'g'->'0' en FAED donde 'g' aparece 107 veces,
   o 'b'/'d'/'i'->'0' en DBBI) ANTES de pasar por la tuberia humana exacta dec -> hex -> ascii!
   (En Exp 527 probamos la ruta sola sin '0', y en Exp 524 probamos el '0' sin la ruta en zigzag).
2) Esteganografia Geometrica (Punto 4): Superponer las 10 esferas del Arbol de la Vida (Portae Lucis) sobre
   el tablero 14x14 de puzzle.png y extraer las coordenadas/bits/caracteres en el orden del Relampago Flameante (1..10)
   y de los 3 Pilares.
"""

import base64
import hashlib
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))

t0 = time.time()
print("Hola jahm1997!")

ct_p2 = load_ct("ct_phase2.txt")
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
ct_p32 = load_ct("ct_phase32.txt")
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p2 and res_p32
print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = raw_soup.split("z")
DBBI, ABBA1, FAED = p0[:91], p0[91:195], p0[195:]

def dec_to_ascii_audit(dec_s: str):
    dec_clean = dec_s.lstrip("0")
    if not dec_clean:
        return 0, 0.0, b""
    val = int(dec_clean, 10)
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    bs = bytes.fromhex(hx)
    max_run = 0
    cur = 0
    alnum = 0
    for b in bs:
        if 32 <= b <= 126:
            cur += 1
            if cur > max_run:
                max_run = cur
        else:
            cur = 0
        if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122):
            alnum += 1
    return max_run, alnum / max(1, len(bs)), bs

def generate_routes(s: str, dims: list) -> list:
    routes = [("identity", s), ("reverse", s[::-1])]
    # Permutaciones de los 3 pilares en bloques de 9 y 10
    p_rcl_9 = [1, 3, 6, 0, 5, 8, 2, 4, 7]
    p_lcr_9 = [2, 4, 7, 0, 5, 8, 1, 3, 6]
    p_rcl_10 = [1, 3, 6, 0, 5, 8, 9, 2, 4, 7]
    for pname, perm in [("pillar_RCL9", p_rcl_9), ("pillar_LCR9", p_lcr_9), ("pillar_RCL10", p_rcl_10)]:
        k = len(perm)
        out = []
        for i in range(0, len(s), k):
            blk = s[i:i+k]
            out.append("".join(blk[j] for j in perm) if len(blk) == k else blk)
        routes.append((pname, "".join(out)))

    for rows, cols in dims:
        if len(s) != rows * cols:
            continue
        grid = [list(s[r*cols:(r+1)*cols]) for r in range(rows)]
        # 1) Col lectura directa
        cols_s = "".join(grid[r][c] for c in range(cols) for r in range(rows))
        routes.append((f"cols_{rows}x{cols}", cols_s))
        # 2) Zigzag horizontal L->R / R->L
        zz_lr = "".join("".join(grid[r] if r % 2 == 0 else grid[r][::-1]) for r in range(rows))
        zz_rl = "".join("".join(grid[r][::-1] if r % 2 == 0 else grid[r]) for r in range(rows))
        routes.append((f"zz_LR_{rows}x{cols}", zz_lr))
        routes.append((f"zz_RL_{rows}x{cols}", zz_rl))
        # 3) Zigzag por columnas
        zz_c = []
        for c in range(cols):
            col_vals = [grid[r][c] for r in range(rows)]
            if c % 2 == 1:
                col_vals.reverse()
            zz_c.extend(col_vals)
        routes.append((f"zz_cols_{rows}x{cols}", "".join(zz_c)))
        # 4) Diagonal Relampago
        diag = []
        for d in range(rows + cols - 1):
            pts = [(r, d - r) for r in range(rows) if 0 <= d - r < cols]
            if d % 2 == 1:
                pts.reverse()
            for r, c in pts:
                diag.append(grid[r][c])
        routes.append((f"diag_zz_{rows}x{cols}", "".join(diag)))
        # 5) Espiral desde afuera hacia adentro
        sp = []
        top, bot, left, right = 0, rows - 1, 0, cols - 1
        while top <= bot and left <= right:
            for c in range(left, right + 1):
                sp.append(grid[top][c])
            top += 1
            for r in range(top, bot + 1):
                sp.append(grid[r][right])
            right -= 1
            if top <= bot:
                for c in range(right, left - 1, -1):
                    sp.append(grid[bot][c])
                bot -= 1
            if left <= right:
                for r in range(bot, top - 1, -1):
                    sp.append(grid[r][left])
                left += 1
        routes.append((f"spiral_in_{rows}x{cols}", "".join(sp)))
        routes.append((f"spiral_out_{rows}x{cols}", "".join(sp[::-1])))
    return routes

print("\n" + "="*80)
print("1. CRUCE DE TRANSPOSICION POR RUTA (ZIGZAG/ESPIRAL/PILARES) + ZEROED-OUT -> DEC -> HEX -> ASCII")
print("="*80)

combined_results = []
for name, seq, dims in [
    ("DBBI", DBBI, [(7, 13), (13, 7)]),
    ("FAED", FAED, [(57, 10), (10, 57), (190, 3), (3, 190), (19, 30), (30, 19), (15, 38), (38, 15)]),
]:
    routes = generate_routes(seq, dims)
    # Probamos cada ruta sola y reemplazando cada letra c in 'a'..'i' por '0' (zeroed out)
    for rname, rseq in routes:
        # Sin zero-out
        dig0 = "".join(str(ord(ch) - ord('a') + 1) for ch in rseq)
        run, ratio, bs = dec_to_ascii_audit(dig0)
        combined_results.append((name, f"{rname}+no_zero", run, ratio, bs))
        # Con cada letra 'a'..'i' mapeada a '0'
        for zch in "abcdefghi":
            dig_z = "".join("0" if ch == zch else str(ord(ch) - ord('a') + 1) for ch in rseq)
            run_z, ratio_z, bs_z = dec_to_ascii_audit(dig_z)
            combined_results.append((name, f"{rname}+{zch}->0", run_z, ratio_z, bs_z))

combined_results.sort(key=lambda x: (x[2], x[3]), reverse=True)
print(f"Total combinaciones (Ruta x Zero-Out) evaluadas en dec->hex->ascii: {len(combined_results)}")
print("Top 10 por racha ASCII imprimible:")
for name, label, run, ratio, bs in combined_results[:10]:
    print(f"  [{name:4s} | {label:30s}] run={run:2d}/{len(bs):3d} (alnum={ratio:.2f}) -> {repr(bs[:50])}")

# ==============================================================================
# 2. PLANTILLA GEOMETRICA DE LAS 10 ESFERAS SOBRE EL TABLERO 14x14 (PUZZLE.PNG)
# ==============================================================================
print("\n" + "="*80)
print("2. PLANTILLA GEOMETRICA DE LAS 10 ESFERAS (PORTAE LVCIS) SOBRE EL TABLERO 14x14")
print("="*80)

# Tablero binario 14x14 de puzzle.png (0=negro, 1=blanco)
GRID_14x14 = [
    "00000000000000",
    "01111111111110",
    "01000000000010",
    "01011111110010",
    "01010000010010",
    "01010111010010",
    "01010101010010",
    "01010100010010",
    "01010111110010",
    "01010000000010",
    "01011111111110",
    "01000000000000",
    "01111111111111",
    "00000000000001",
]
# Coordenadas naturales de las 10 esferas en una rejilla 14x14 (7 niveles verticales, 3 columnas):
# Niveles verticales en 14 filas:
#   Variante A (filas pares 0,2,4,6,8,10,12) y Variante B (filas impares 1,3,5,7,9,11,13)
#   Variante C (centradas en filas 1..13: 1, 3, 5, 7, 9, 11, 13)
# Columnas (3 pilares):
#   Izquierda (Binah/Gevurah/Hod), Centro (Keter/Tiferet/Yesod/Malkuth), Derecha (Chokhmah/Chesed/Netzach)
candidatos_aes = set()
for _, _, _, _, bs in combined_results[:80]:
    candidatos_aes.add(bs.decode("latin1"))

for r_set_name, rows_7 in [("even_rows", [0,2,4,6,8,10,12]), ("odd_rows", [1,3,5,7,9,11,13]), ("mid_rows", [1,3,5,6,8,10,12])]:
    for c_set_name, (cL, cM, cR) in [("cols_3_7_11", (3,7,11)), ("cols_2_6_10", (2,6,10)), ("cols_4_7_10", (4,7,10)), ("cols_1_7_12", (1,7,12))]:
        # 10 esferas en orden del Relampago Flameante (1..10):
        # 1:Keter(L0,M), 2:Chokhmah(L1,R), 3:Binah(L1,L), 4:Chesed(L2,R), 5:Gevurah(L2,L),
        # 6:Tiferet(L3,M), 7:Netzach(L4,R), 8:Hod(L4,L), 9:Yesod(L5,M), 10:Malkuth(L6,M)
        coords_10 = [
            (rows_7[0], cM),
            (rows_7[1], cR), (rows_7[1], cL),
            (rows_7[2], cR), (rows_7[2], cL),
            (rows_7[3], cM),
            (rows_7[4], cR), (rows_7[4], cL),
            (rows_7[5], cM),
            (rows_7[6], cM),
        ]
        bits_10 = "".join(GRID_14x14[r][c] for r, c in coords_10)
        # Y usando las coordenadas lineales idx = r*14 + c para extraer caracteres de FAED, DBBI o la sopa!
        lin_idx = [r * 14 + c for r, c in coords_10]
        soup_10 = "".join(raw_soup[i] for i in lin_idx)
        faed_10 = "".join(FAED[i] for i in lin_idx)
        dbbi_10 = "".join(DBBI[i % len(DBBI)] for i in lin_idx)
        candidatos_aes.update([bits_10, soup_10, faed_10, dbbi_10])
        if r_set_name == "odd_rows" and c_set_name == "cols_3_7_11":
            print(f"  Muestra ({r_set_name}, {c_set_name}): idx={lin_idx} -> bits={bits_10}, soup='{soup_10}', faed='{faed_10}', dbbi='{dbbi_10}'")

cts = [
    ("salph_inner", load_ct("ct_salphaseion.txt")),
    ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ("cosmic", load_ct("ct_cosmic.txt")),
]
passphrases = set()
for cand in candidatos_aes:
    b = cand.encode("utf-8", errors="ignore")
    passphrases.add(b)
    passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

total_evals = 0
hits = 0
for pw in sorted(passphrases):
    for ct_name, ct_raw in cts:
        for md in ("sha256", "md5"):
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
            if res:
                hits += 1
                print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

print(f"\n=== RESULTADOS EXP 528 (RUTA SEFIROTICA + ZERO-OUT + PLANTILLA 14x14) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
