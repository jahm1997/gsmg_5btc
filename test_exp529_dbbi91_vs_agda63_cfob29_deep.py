"""
Exp 529: Auditoria Profunda (/strict-compliance - Seccion 11) sobre dbbi (91) y el Calculo Mental:
  Familia 1: Acoplamiento agda (63) + cfob (29) = 92 <-> dbbi (91):
             - Los 91 intervalos/diferencias entre caracteres adyacentes de (agda+cfob) y (cfob+agda).
             - Los 92 recortes de longitud 91 de (agda+cfob) y (cfob+agda) alineados 1-a-1 con dbbi (91).
             - Inyeccion de los 10 ceros ('o') de (agda+cfob) en dbbi (91) (y reemplazo de las 10 'be', 10 'f', 10 'g',
               y las 10 'b' fuera de los muros C04,C06,C10 por '0') antes de dec -> hex -> ascii.
             - Suma y resta modular (mod 10 y mod 26) entre dbbi (91) y (agda+cfob)_91 -> dec -> hex -> ascii.
  Familia 2: El Espejo 63 <-> 63:
             - Los 63 tokens exactos de dbbi (tokenizado con escapes 'b' y 'e') alineados 1-a-1 contra los 63 chars de agda!
             - Extraccion en las 3 posiciones de 'o' de agda ([6, 31, 51]) y puesta a cero ('zeroed out') en dec -> hex -> ascii.
  Familia 3: El Espejo 26 <-> 26:
             - Las 25 'b' de dbbi parten dbbi en exactamente 26 segmentos <-> las 26 letras de 'lastwordsbeforearchichoice' (agda).
  Familia 4: El Espejo 29 <-> 29 <-> 29:
             - El segmento de 29 chars de dbbi.split('bb') ('ibfbhccbegbihabebeihbeggegebe') y las ventanas de 29 chars de dbbi
               enmascaradas con los 7 ceros 'o' de cfob ([2, 9, 13, 14, 19, 23, 24]) -> dec -> hex -> ascii y cruce con hint(29).
  Familia 5: El Espejo 13x7 (dbbi = 91) <-> 13x8 (abba1 = 104 = 'matrixsumlist', 13 letras de 7 bits ASCII utiles):
             - Lectura de dbbi (13x7 y 7x13) como 13 caracteres de 7 bits ASCII (mapeando primos {b,c,e,g}=1, {b,e}=1, etc.)
               y suma/resta de las 13 columnas de dbbi contra las 13 letras de 'matrixsumlist'.

Imprime TODOS los estados intermedios detallados + verificacion en el oraculo AES con controles positivos.
"""

import base64
import hashlib
import re
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))

t0 = time.time()
print("Hola jahm1997!")

# Control positivo obligatorio
ct_p2 = load_ct("ct_phase2.txt")
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
ct_p32 = load_ct("ct_phase32.txt")
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p2 and res_p32
print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = raw_soup.split("z")
dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
fhint = "ourfirsthintisyourlastcommand"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()

TRANS_DEC = str.maketrans("abcdefghio", "1234567890")

def to_dig_str(s: str) -> str:
    return s.translate(TRANS_DEC)

def dec_to_ascii_metrics(dec_s: str):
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

candidatos_aes = set()

# ==============================================================================
# FAMILIA 1: EL ACOPLAMIENTO MENTAL agda (63) + cfob (29) = 92 <-> dbbi (91)
# ==============================================================================
print("\n" + "="*85)
print("FAMILIA 1: ACOPLAMIENTO agda (63) + cfob (29) = 92 (CON 10 CEROS 'o') <-> dbbi (91)")
print("="*85)

AC = agda + cfob
CA = cfob + agda
dbbi_digs = [int(c) for c in to_dig_str(dbbi)]

f1_results = []

# 1A) Los 10 reemplazos exactos de '0' en dbbi (donde el conteo es exactamente 10!)
# - 10 ocurrencias del digrafo 'be' -> '0' (colapsa a 81 chars) o 'be' -> '00' / '20' / '05' (mantiene 91 chars)
# - 10 ocurrencias de 'f' -> '0'
# - 10 ocurrencias de 'g' -> '0'
# - 10 ocurrencias de 'b' fuera de los 3 muros C04,C06,C10 -> '0'
dbbi_d_str = to_dig_str(dbbi)
wall_cols = {4, 6, 10}
b_nonwall_zero = "".join(
    "0" if (dbbi[i] == "b" and (i % 13) not in wall_cols) else dbbi_d_str[i]
    for i in range(91)
)
b_wall_zero = "".join(
    "0" if (dbbi[i] == "b" and (i % 13) in wall_cols) else dbbi_d_str[i]
    for i in range(91)
)
b_wall_del = "".join(
    dbbi_d_str[i] for i in range(91) if not (dbbi[i] == "b" and (i % 13) in wall_cols)
)

special_10_variants = [
    ("be_to_0_len81", dbbi_d_str.replace("25", "0")),
    ("be_to_00_len91", dbbi_d_str.replace("25", "00")),
    ("be_to_20_len91", dbbi_d_str.replace("25", "20")),
    ("be_to_05_len91", dbbi_d_str.replace("25", "05")),
    ("be_deleted_len71", dbbi_d_str.replace("25", "")),
    ("10_b_nonwall_to_0", b_nonwall_zero),
    ("15_b_wall_to_0", b_wall_zero),
    ("15_b_wall_deleted_len76", b_wall_del),
]
for vname, ds in special_10_variants:
    run, ratio, bs = dec_to_ascii_metrics(ds)
    f1_results.append((vname, run, ratio, bs, ds))
    candidatos_aes.add(bs.decode("latin1"))
    candidatos_aes.add(ds)

# 1B) Las 92 formas de recortar 1 char de AC (92) y CA (92) para obtener longitud exacta 91:
for base_name, seq92 in [("AC", AC), ("CA", CA), ("AC_rev", AC[::-1]), ("CA_rev", CA[::-1])]:
    # Diferencias y sumas entre los 92 caracteres adyacentes -> 91 digitos exactos!
    d92 = [int(c) for c in to_dig_str(seq92)]
    diff_adj = [(d92[i+1] - d92[i]) % 10 for i in range(91)]
    sum_adj = [(d92[i+1] + d92[i]) % 10 for i in range(91)]
    for adj_name, adj_vec in [(f"{base_name}_diff_adj91", diff_adj), (f"{base_name}_sum_adj91", sum_adj)]:
        s_adj = "".join(str(x) for x in adj_vec)
        run, ratio, bs = dec_to_ascii_metrics(s_adj)
        f1_results.append((adj_name, run, ratio, bs, s_adj))
        # Operar contra dbbi (91):
        for op_name, op_vec in [
            (f"dbbi_minus_{adj_name}", [(dbbi_digs[i] - adj_vec[i]) % 10 for i in range(91)]),
            (f"dbbi_plus_{adj_name}", [(dbbi_digs[i] + adj_vec[i]) % 10 for i in range(91)]),
        ]:
            s_op = "".join(str(x) for x in op_vec)
            run_o, ratio_o, bs_o = dec_to_ascii_metrics(s_op)
            f1_results.append((op_name, run_o, ratio_o, bs_o, s_op))

    # Recortar 1 caracter en k in 0..91 (92 alineaciones exactas de longitud 91)
    for k in range(92):
        sub91 = seq92[:k] + seq92[k+1:]
        sub91_digs = [int(c) for c in to_dig_str(sub91)]
        # (1) Enmascarar dbbi poniendo '0' exactamente donde sub91 tiene 'o' (los 10 ceros!)
        masked_zero = "".join("0" if sub91[i] == "o" else str(dbbi_digs[i]) for i in range(91))
        run_m, ratio_m, bs_m = dec_to_ascii_metrics(masked_zero)
        f1_results.append((f"{base_name}_drop{k}_zero_mask", run_m, ratio_m, bs_m, masked_zero))
        # (2) Eliminar de dbbi las posiciones donde sub91 tiene 'o'
        del_zero = "".join(str(dbbi_digs[i]) for i in range(91) if sub91[i] != "o")
        run_d, ratio_d, bs_d = dec_to_ascii_metrics(del_zero)
        f1_results.append((f"{base_name}_drop{k}_zero_del", run_d, ratio_d, bs_d, del_zero))
        # (3) Resta y suma mod 10 digito a digito: (dbbi - sub91) % 10 y (dbbi + sub91) % 10
        sub_m10 = "".join(str((dbbi_digs[i] - sub91_digs[i]) % 10) for i in range(91))
        add_m10 = "".join(str((dbbi_digs[i] + sub91_digs[i]) % 10) for i in range(91))
        for lbl, s10 in [(f"{base_name}_drop{k}_sub10", sub_m10), (f"{base_name}_drop{k}_add10", add_m10)]:
            run_s, ratio_s, bs_s = dec_to_ascii_metrics(s10)
            f1_results.append((lbl, run_s, ratio_s, bs_s, s10))

f1_results.sort(key=lambda x: (x[1], x[2]), reverse=True)
print(f"Total variantes evaluadas en Familia 1 (92<->91): {len(f1_results)}")
print("Top 10 por racha ASCII imprimible en dec -> hex -> ascii:")
for vname, run, ratio, bs, _ in f1_results[:10]:
    print(f"  [{vname:34s}] run={run:2d}/{len(bs):2d} (alnum={ratio:.2f}) -> {repr(bs)}")
for _, _, _, bs, ds in f1_results[:40]:
    candidatos_aes.add(bs.decode("latin1"))
    candidatos_aes.add(ds)

print("\nVariantes especiales del Invariante 10 en dbbi:")
for vname, ds in special_10_variants:
    run, ratio, bs = dec_to_ascii_metrics(ds)
    print(f"  [{vname:26s}] len_digs={len(ds):2d} | run={run:2d}/{len(bs):2d} (alnum={ratio:.2f}) -> {repr(bs)}")

# ==============================================================================
# FAMILIA 2: EL ESPEJO 63 <-> 63 (LOS 63 TOKENS DE dbbi CONTRA LOS 63 CHARS DE agda)
# ==============================================================================
print("\n" + "="*85)
print("FAMILIA 2: EL ESPEJO 63 <-> 63 (63 TOKENS DE dbbi CONTRA 63 CARACTERES DE agda)")
print("="*85)

# Tokenizacion exacta de dbbi (91 chars) con escapes 'b' y 'e' -> 63 tokens:
tokens_63 = []
i = 0
while i < len(dbbi):
    if dbbi[i] in ("b", "e") and i + 1 < len(dbbi):
        tokens_63.append(dbbi[i:i+2])
        i += 2
    else:
        tokens_63.append(dbbi[i])
        i += 1

print(f"Numero exacto de tokens en dbbi (con escapes b/e): {len(tokens_63)} (len(agda) = {len(agda)})")
print(f"Primeros 20 tokens de dbbi: {tokens_63[:20]}")
agda_o_pos = [idx for idx, ch in enumerate(agda) if ch == "o"]
print(f"Posiciones donde agda == 'o' (0): {agda_o_pos} -> Tokens de dbbi en esas 3 posiciones: {[tokens_63[p] for p in agda_o_pos]}")

# ¿Que pasa si mapeamos cada token de 1 char ('a'..'i') a su digito 1..9, y cada token de 2 chars ('bx', 'ex')
# a la suma de sus digitos mod 10 (o su segundo digito, o 0 cuando agda tiene 'o')?
tok_sum_mod10 = "".join(str(sum(ord(c) - ord('a') + 1 for c in t) % 10) for t in tokens_63)
tok_second_dig = "".join(str(ord(t[-1]) - ord('a') + 1) for t in tokens_63)
tok_with_agda_o = "".join("0" if agda[idx] == "o" else str(ord(tokens_63[idx][-1]) - ord('a') + 1) for idx in range(63))
for tname, tds in [
    ("tok63_sum_mod10", tok_sum_mod10),
    ("tok63_last_dig", tok_second_dig),
    ("tok63_agda_o_zeroed", tok_with_agda_o),
]:
    run, ratio, bs = dec_to_ascii_metrics(tds)
    print(f"  [{tname:24s}] len={len(tds)} | run={run:2d}/{len(bs):2d} (alnum={ratio:.2f}) -> {repr(bs)}")
    candidatos_aes.add(bs.decode("latin1"))
    candidatos_aes.add(tds)

# ==============================================================================
# FAMILIA 3: EL ESPEJO 26 <-> 26 (dbbi.split('b') = 26 SEGMENTOS <-> 26 LETRAS DE agda)
# ==============================================================================
print("\n" + "="*85)
print("FAMILIA 3: EL ESPEJO 26 <-> 26 (dbbi.split('b') = 26 SEGMENTOS <-> 'lastwordsbeforearchichoice')")
print("="*85)

segs_26 = dbbi.split("b")
agda_plain = "lastwordsbeforearchichoice"
print(f"len(dbbi.split('b')) = {len(segs_26)} | len('lastwordsbeforearchichoice') = {len(agda_plain)}")
sums_26 = [sum(ord(c) - ord('a') + 1 for c in seg) for seg in segs_26]
lens_26 = [len(seg) for seg in segs_26]
print(f"Longitudes de los 26 segmentos: {lens_26}")
print(f"Sumas de los 26 segmentos:      {sums_26}")
# Convertir sumas > 0 a letras A..Z (1=a..26=z mod 26, y para 0 poner 'o' o '')
letters_from_sums = "".join("o" if s == 0 else chr((s - 1) % 26 + ord('a')) for s in sums_26)
letters_no_empty = "".join(chr((s - 1) % 26 + ord('a')) for s in sums_26 if s > 0)
# Desplazar lastwordsbeforearchichoice (26) por sums_26 o lens_26:
agda_plus_sums = "".join(chr((ord(agda_plain[i]) - ord('a') + sums_26[i]) % 26 + ord('a')) for i in range(26))
agda_minus_sums = "".join(chr((ord(agda_plain[i]) - ord('a') - sums_26[i]) % 26 + ord('a')) for i in range(26))
agda_plus_lens = "".join(chr((ord(agda_plain[i]) - ord('a') + lens_26[i]) % 26 + ord('a')) for i in range(26))
agda_minus_lens = "".join(chr((ord(agda_plain[i]) - ord('a') - lens_26[i]) % 26 + ord('a')) for i in range(26))
print(f"  Letras desde sums_26 (con 'o' en vacios): '{letters_from_sums}'")
print(f"  Letras desde sums_26 (sin vacios, 23 ch): '{letters_no_empty}'")
print(f"  lastwords... + sums_26 (mod 26):          '{agda_plus_sums}'")
print(f"  lastwords... - sums_26 (mod 26):          '{agda_minus_sums}'")
print(f"  lastwords... + lens_26 (mod 26):          '{agda_plus_lens}'")
print(f"  lastwords... - lens_26 (mod 26):          '{agda_minus_lens}'")
candidatos_aes.update([letters_from_sums, letters_no_empty, agda_plus_sums, agda_minus_sums, agda_plus_lens, agda_minus_lens])

# ==============================================================================
# FAMILIA 4: EL ESPEJO 29 <-> 29 <-> 29 (BLOQUE DE 29 DE dbbi CONTRA cfob Y fhint)
# ==============================================================================
print("\n" + "="*85)
print("FAMILIA 4: EL ESPEJO 29 <-> 29 <-> 29 (SEGMENTO DE 29 DE dbbi CONTRA cfob Y fhint)")
print("="*85)

bb_parts = dbbi.split("bb")
print(f"dbbi.split('bb') longitudes: {[len(p) for p in bb_parts]} -> partes: {bb_parts}")
seg29_dbbi = bb_parts[1]  # 'ibfbhccbegbihabebeihbeggegebe' (29 chars exactos!)
cfob_o_pos = [idx for idx, ch in enumerate(cfob) if ch == "o"]
# Inyectar los 7 ceros 'o' de cfob ([2, 9, 13, 14, 19, 23, 24]) dentro de seg29_dbbi (29 chars) y pasar por dec->hex->ascii!
seg29_zeroed = "".join("0" if idx in cfob_o_pos else str(ord(seg29_dbbi[idx]) - ord('a') + 1) for idx in range(29))
run29, ratio29, bs29 = dec_to_ascii_metrics(seg29_zeroed)
print(f"  seg29_dbbi:        '{seg29_dbbi}' (29 chars)")
print(f"  cfob:              '{cfob}' (29 chars)")
print(f"  seg29 con '0's de cfob -> '{seg29_zeroed}' -> dec->hex->ascii: run={run29}/{len(bs29)} (alnum={ratio29:.2f}) -> {repr(bs29)}")
# Tambien probamos las 63 ventanas deslizantes de longitud 29 en dbbi (91 chars) con la mascara de los 7 ceros de cfob!
best_win29 = []
for start in range(91 - 29 + 1):
    w29 = dbbi[start:start+29]
    w29_z = "".join("0" if idx in cfob_o_pos else str(ord(w29[idx]) - ord('a') + 1) for idx in range(29))
    r_w, rat_w, bs_w = dec_to_ascii_metrics(w29_z)
    best_win29.append((r_w, rat_w, start, bs_w, w29_z))
    candidatos_aes.add(bs_w.decode("latin1"))
best_win29.sort(key=lambda x: (x[0], x[1]), reverse=True)
print("  Top 5 ventanas de 29 chars en dbbi con los 7 ceros de cfob (dec->hex->ascii):")
for r_w, rat_w, st, bs_w, _ in best_win29[:5]:
    print(f"    [dbbi[{st:2d}:{st+29:2d}]] run={r_w:2d}/{len(bs_w):2d} (alnum={rat_w:.2f}) -> {repr(bs_w)}")

# ==============================================================================
# FAMILIA 5: EL ESPEJO 13x7 (dbbi = 91) <-> 13x8 (abba1 = 104 = 'matrixsumlist')
# ==============================================================================
print("\n" + "="*85)
print("FAMILIA 5: EL ESPEJO 13x7 (dbbi = 91) <-> 13x8 (abba1 = 104 = 'matrixsumlist' EN 7 BITS ASCII)")
print("="*85)

# En ASCII, 13 caracteres tienen 13 x 7 = 91 bits de informacion (el bit MSB siempre es 0)!
# Probamos leer dbbi en 13 filas de 7 cols y en 7 filas de 13 cols (transpuesta) convirtiendo cada celda a bit 0/1:
# Reglas binarias humanas:
#   - primos {b,c,e,g} = 1 (o 0)
#   - escapes {b,e} = 1 (o 0)
#   - paridad del digito (d % 2)
#   - umbral (d >= 5)
bit_rules = [
    ("primes_bceg_1", lambda ch: "1" if ch in "bceg" else "0"),
    ("primes_bceg_0", lambda ch: "0" if ch in "bceg" else "1"),
    ("escapes_be_1",  lambda ch: "1" if ch in "be" else "0"),
    ("escapes_be_0",  lambda ch: "0" if ch in "be" else "1"),
    ("odd_dig_1",     lambda ch: "1" if (ord(ch) - ord('a') + 1) % 2 == 1 else "0"),
    ("even_dig_1",    lambda ch: "1" if (ord(ch) - ord('a') + 1) % 2 == 0 else "0"),
    ("gt4_1",         lambda ch: "1" if (ord(ch) - ord('a') + 1) >= 5 else "0"),
]

for rname, rfn in bit_rules:
    # A) 13 bloques de 7 chars directos
    chars_13x7 = []
    for k in range(13):
        blk7 = "".join(rfn(ch) for ch in dbbi[k*7:(k+1)*7])
        chars_13x7.append(chr(int("0" + blk7, 2)))
    s_13x7 = "".join(chars_13x7)
    # B) 13 columnas de 7 filas (en la matriz 7x13 donde estan los muros C04,C06,C10!)
    chars_cols13 = []
    for col in range(13):
        blk7 = "".join(rfn(dbbi[row*13 + col]) for row in range(7))
        chars_cols13.append(chr(int("0" + blk7, 2)))
    s_cols13 = "".join(chars_cols13)
    print(f"  [{rname:15s}] 13x7 filas -> {repr(s_13x7)} | 7x13 cols -> {repr(s_cols13)}")
    candidatos_aes.update([s_13x7, s_cols13])

# Y suma de cada una de las 13 columnas de dbbi (7 filas x 13 cols) operada con 'matrixsumlist' (13 letras):
col_sums_13 = [sum(dbbi_digs[row*13 + col] for row in range(7)) for col in range(13)]
msl = "matrixsumlist"
msl_plus_cols = "".join(chr((ord(msl[c]) - ord('a') + col_sums_13[c]) % 26 + ord('a')) for c in range(13))
msl_minus_cols = "".join(chr((ord(msl[c]) - ord('a') - col_sums_13[c]) % 26 + ord('a')) for c in range(13))
cols_mod26 = "".join(chr((col_sums_13[c] - 1) % 26 + ord('a')) for c in range(13))
print(f"\n  Sumas de las 13 columnas de dbbi (7x13): {col_sums_13} (total={sum(col_sums_13)})")
print(f"  13 columnas mod 26 (A=1..Z=26):          '{cols_mod26}'")
print(f"  'matrixsumlist' + col_sums_13 (mod 26):  '{msl_plus_cols}'")
print(f"  'matrixsumlist' - col_sums_13 (mod 26):  '{msl_minus_cols}'")
candidatos_aes.update([cols_mod26, msl_plus_cols, msl_minus_cols, "".join(str(x) for x in col_sums_13)])

# Sumas de las 7 filas de dbbi (7x13):
row_sums_7 = [sum(dbbi_digs[row*13:(row+1)*13]) for row in range(7)]
rows_mod26 = "".join(chr((row_sums_7[r] - 1) % 26 + ord('a')) for r in range(7))
print(f"  Sumas de las 7 filas de dbbi (7x13):     {row_sums_7} -> mod 26: '{rows_mod26}'")
# ¡OJO! matrixsumlist en el tablero 14x14 era la concatenacion de sumas de filas + sumas de columnas!
# ¿Cual es la 'matrixsumlist' de la matriz 7x13 de dbbi (sumas de las 7 filas + sumas de las 13 columnas)?
dbbi_matrixsumlist_rc = "".join(str(x) for x in row_sums_7) + "".join(str(x) for x in col_sums_13)
dbbi_matrixsumlist_cr = "".join(str(x) for x in col_sums_13) + "".join(str(x) for x in row_sums_7)
print(f"  dbbi_matrixsumlist (7 filas + 13 cols):  '{dbbi_matrixsumlist_rc}'")
print(f"  dbbi_matrixsumlist (13 cols + 7 filas):  '{dbbi_matrixsumlist_cr}'")
candidatos_aes.update([rows_mod26, dbbi_matrixsumlist_rc, dbbi_matrixsumlist_cr])
for msl_var in [dbbi_matrixsumlist_rc, dbbi_matrixsumlist_cr]:
    candidatos_aes.add(msl_var + "lastwordsbeforearchichoicethispassword")
    candidatos_aes.add(msl_var + "ciaobellaothispassword")

# ==============================================================================
# EVALUACION ORACULO AES-256-CBC
# ==============================================================================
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

print(f"\n=== RESULTADOS EXP 529 (AUDITORIA PROFUNDA dbbi 91 <-> agda 63 + cfob 29 + abba1 13x8) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
