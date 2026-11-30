"""
Exp 509b — Profundización Matemática de Vía 2 (EBCDIC cp1141 + "First or zero" + Base-9/Base-10 -> Hex en dbbi 91 y faed 570):
En `sopa_salphaseion_cruda.txt`:
- `abba1` (104) y `abba2` (40) usan 2 letras (a,b) -> Base 2 -> Hex/ASCII.
- `agda` (63) y `cfob` (29) usan 10 letras (a..i, o) -> Base 10 -> To_Base(16) -> From_Hex (ASCII).
- `dbbi` (91) y `faed` (570) usan 9 letras (a..i, sin 'o').

¿Por qué `dbbi` (91) y `faed` (570) usan exactamente 9 letras (a..i) y el autor dio la pista `#4105` "First or zero"?
Probamos y analizamos rigurosamente:
1) "First or zero" (`a=0, b=1..i=8` vs `a=1..i=9` vs reemplazar una letra por `0`):
   - `int(digits, base=9)` -> `hex` -> ASCII / EBCDIC cp1141
   - `int(digits, base=10)` -> `hex` -> ASCII / EBCDIC cp1141
   - Bijective base-9 (`a=1..i=9`) -> `hex` -> ASCII / EBCDIC cp1141
2) Si `dbbi` o `faed` están divididos en sub-bloques (por ejemplo, separados por `'a'`="First or zero", o por `'b'` muros, o por filas de 13/7):
   aplicar `To_Base(16) -> From_Hex` a cada sub-bloque o a la concatenación.
3) Análisis de los 285 pares del `faed` real de 570 chars (y sus 190 tripletes / 114 quintetos) bajo EBCDIC cp1141 y homofonía.
4) Análisis de sustitución homofónica/monoalfabética sobre los 24 pares únicos de los 42 pares de `dbbi` (IC = 0.05343).
"""

import os
import sys
import hashlib
import base64
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes, racha_imprimible

def parse_sopa():
    p = os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt")
    s = open(p, encoding="utf-8").read().strip()
    parts = s.split("z")
    p0 = parts[0]  # 765 chars = dbbi(91) + abba1(104) + faed(570)
    dbbi = p0[:91]
    abba1 = p0[91:195]
    faed = p0[195:]
    agda = parts[1]
    cfob = parts[2]
    return dbbi, abba1, faed, agda, cfob

def int_to_bytes_safe(n: int) -> bytes:
    if n <= 0:
        return b""
    hex_s = hex(n)[2:]
    if len(hex_s) % 2 == 1:
        hex_s = "0" + hex_s
    return bytes.fromhex(hex_s)

def check_bytes_quality(b: bytes, label: str, cands: set):
    if not b:
        return
    r_asc = racha_imprimible(b)
    # También probamos si es texto ASCII imprimible en su mayoría
    printable_count = sum(1 for x in b if 32 <= x <= 126)
    ratio = printable_count / len(b)
    if r_asc >= 8 or ratio >= 0.75:
        txt = b.decode("latin1")
        print(f"  [ALTA IMPRIMIBILIDAD ASCII] {label}: len={len(b)}, racha={r_asc}, ratio={ratio:.2f} -> {txt!r}")
        cands.add(txt)
    # Chequeo en EBCDIC cp273 (cp1141)
    try:
        eb_txt = b.decode("cp273")
        eb_asc = eb_txt.encode("latin1", errors="ignore")
        r_eb = racha_imprimible(eb_asc)
        eb_print = sum(1 for x in eb_asc if 32 <= x <= 126) / max(1, len(eb_asc))
        if r_eb >= 8 or eb_print >= 0.75:
            print(f"  [ALTA IMPRIMIBILIDAD EBCDIC cp1141] {label}: len={len(b)}, racha={r_eb}, ratio={eb_print:.2f} -> {eb_txt!r}")
            cands.add(eb_txt)
    except Exception:
        pass

def main():
    dbbi, abba1, faed, agda, cfob = parse_sopa()
    print("=" * 76)
    print(f"EXP 509b: BASE-9 / 'FIRST OR ZERO' / EBCDIC cp1141 EN DBBI ({len(dbbi)}) Y FAED ({len(faed)})")
    print("=" * 76)

    # Control positivo: verificar que agda y cfob dan lastwordsbeforearchichoice y thispassword con int(base10) -> bytes
    agda_dec = int("".join("0" if c == "o" else str(ord(c) - 96) for c in agda), 10)
    cfob_dec = int("".join("0" if c == "o" else str(ord(c) - 96) for c in cfob), 10)
    print(f"[Control Sopa] agda -> {int_to_bytes_safe(agda_dec).decode('ascii')}")
    print(f"[Control Sopa] cfob -> {int_to_bytes_safe(cfob_dec).decode('ascii')}")

    cands = set()

    # =========================================================================
    # 1. PRUEBA EXHAUSTIVA DE "FIRST OR ZERO" Y CONVERSIÓN DE BASE A HEX/BYTES
    # =========================================================================
    print("\n[1] Prueba de 'First or zero' (mapeos a..i -> dígitos en Base 9, Base 10, Biyectiva -> Hex):")
    for target_name, s_raw in [("dbbi", dbbi), ("faed", faed), ("dbbi_rev", dbbi[::-1]), ("faed_rev", faed[::-1])]:
        # 1A: a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8 ("First [a] is zero [0]")
        s_08 = "".join(str(ord(c) - ord('a')) for c in s_raw)
        for base in [9, 10, 16]:
            b_out = int_to_bytes_safe(int(s_08, base))
            check_bytes_quality(b_out, f"{target_name}_a0i8_base{base}", cands)

        # 1B: i=8..a=0 invertido (a=8, b=7..i=0)
        s_80 = "".join(str(8 - (ord(c) - ord('a'))) for c in s_raw)
        for base in [9, 10]:
            b_out = int_to_bytes_safe(int(s_80, base))
            check_bytes_quality(b_out, f"{target_name}_a8i0_base{base}", cands)

        # 1C: a=1..i=9 en Base 10 directo -> Hex, y en Base 9 biyectiva -> Hex
        s_19 = "".join(str(ord(c) - ord('a') + 1) for c in s_raw)
        b_out10 = int_to_bytes_safe(int(s_19, 10))
        check_bytes_quality(b_out10, f"{target_name}_a1i9_base10", cands)

        val_bij9 = 0
        for ch in s_raw:
            val_bij9 = val_bij9 * 9 + (ord(ch) - ord('a') + 1)
        check_bytes_quality(int_to_bytes_safe(val_bij9), f"{target_name}_bij_base9", cands)

        # 1D: ¿Qué pasa si UNA de las 9 letras a..i representa '0' ('o') y las demás su valor a=1..i=9?
        for zero_ch in "abcdefghi":
            s_z = "".join("0" if c == zero_ch else str(ord(c) - ord('a') + 1) for c in s_raw)
            b_z10 = int_to_bytes_safe(int(s_z, 10))
            check_bytes_quality(b_z10, f"{target_name}_{zero_ch}=0_base10", cands)
            # Y si las 8 letras restantes son 1..8 en base 9:
            rem_chars = [c for c in "abcdefghi" if c != zero_ch]
            map_b9 = {zero_ch: "0"}
            for idx_c, rc in enumerate(rem_chars, 1):
                map_b9[rc] = str(idx_c)
            s_zb9 = "".join(map_b9[c] for c in s_raw)
            b_zb9 = int_to_bytes_safe(int(s_zb9, 9))
            check_bytes_quality(b_zb9, f"{target_name}_{zero_ch}=0_base9", cands)

    # =========================================================================
    # 2. ¿QUÉ PASA SI DBBI (91) EN 7x13 TIENE UN ENTERO BASE-10/BASE-9 POR FILA (13 CHARS) O POR COLUMNA (7 CHARS)?
    # =========================================================================
    print("\n[2] Prueba de conversión Base-10 / Base-9 -> Hex por filas (7x13), sin C12 (7x12) y sin muros (7x10):")
    rows_13 = [dbbi[r*13:(r+1)*13] for r in range(7)]
    rows_12 = [r[:12] for r in rows_13]
    rows_10 = ["".join(r[c] for c in range(13) if c not in {4, 6, 10}) for r in rows_13]

    for rname, rlist in [("rows_13", rows_13), ("rows_12_noC12", rows_12), ("rows_10_nowalls", rows_10)]:
        for base_mode, map_fn, b_num in [
            ("a0i8_b9",  lambda s: "".join(str(ord(c)-97) for c in s), 9),
            ("a0i8_b10", lambda s: "".join(str(ord(c)-97) for c in s), 10),
            ("a1i9_b10", lambda s: "".join(str(ord(c)-96) for c in s), 10),
            ("b=0_b10",  lambda s: "".join("0" if c=="b" else str(ord(c)-96) for c in s), 10),
        ]:
            concat_bytes = b"".join(int_to_bytes_safe(int(map_fn(r), b_num)) for r in rlist)
            check_bytes_quality(concat_bytes, f"dbbi_{rname}_{base_mode}", cands)

    # Y sobre el dbbi de 84 chars (sin C12) y de 70 chars (sin muros C04,C06,C10) completo:
    dbbi_84 = "".join(rows_12)
    dbbi_70 = "".join(rows_10)
    for sub_name, sub_s in [("dbbi_84_noC12", dbbi_84), ("dbbi_70_nowalls", dbbi_70)]:
        for zero_ch in ["none", "a", "b", "e", "i"]:
            if zero_ch == "none":
                s08 = "".join(str(ord(c)-97) for c in sub_s)
                check_bytes_quality(int_to_bytes_safe(int(s08, 9)), f"{sub_name}_a0i8_b9", cands)
                check_bytes_quality(int_to_bytes_safe(int(s08, 10)), f"{sub_name}_a0i8_b10", cands)
                s19 = "".join(str(ord(c)-96) for c in sub_s)
                check_bytes_quality(int_to_bytes_safe(int(s19, 10)), f"{sub_name}_a1i9_b10", cands)
            else:
                sz = "".join("0" if c == zero_ch else str(ord(c)-96) for c in sub_s)
                check_bytes_quality(int_to_bytes_safe(int(sz, 10)), f"{sub_name}_{zero_ch}=0_b10", cands)

    # =========================================================================
    # 3. DISECCIÓN PROFUNDA DEL FAED REAL DE 570 CHARS (285 PARES / 190 TRIPLETES / 114 QUINTETOS)
    # =========================================================================
    print("\n[3] Disección estructural de FAED real (570 chars):")
    f_cnt = Counter(faed)
    print(f"  Frecuencia letras en faed (570): {dict(f_cnt.most_common())}")
    f_pairs = [faed[i:i+2] for i in range(0, 570, 2)]
    fp_cnt = Counter(f_pairs)
    ic_fp = sum(v * (v - 1) for v in fp_cnt.values()) / (285 * 284)
    print(f"  285 pares de faed: únicos={len(fp_cnt)}/81 | IC={ic_fp:.5f} | Top 12: {fp_cnt.most_common(12)}")

    # Pares empezando en offset 1 (284 pares):
    f_pairs_off1 = [faed[i:i+2] for i in range(1, 569, 2)]
    fp1_cnt = Counter(f_pairs_off1)
    ic_fp1 = sum(v * (v - 1) for v in fp1_cnt.values()) / (284 * 283)
    print(f"  284 pares de faed (offset 1): únicos={len(fp1_cnt)}/81 | IC={ic_fp1:.5f} | Top 10: {fp1_cnt.most_common(10)}")

    # Tripletes de faed (190 tripletes):
    f_trips = [faed[i:i+3] for i in range(0, 570, 3)]
    ft_cnt = Counter(f_trips)
    ic_ft = sum(v * (v - 1) for v in ft_cnt.values()) / (190 * 189)
    print(f"  190 tripletes de faed: únicos={len(ft_cnt)}/729 | IC={ic_ft:.5f} | Top 10: {ft_cnt.most_common(10)}")

    # Quintetos de faed (114 quintetos de 5 chars):
    f_quints = [faed[i:i+5] for i in range(0, 570, 5)]
    fq_cnt = Counter(f_quints)
    print(f"  114 quintetos de faed: únicos={len(fq_cnt)} | Top 10: {fq_cnt.most_common(10)}")

    # Símbolos de 6 chars en faed (95 sextetos) y de 10 chars (57 decetos):
    for k_len in [4, 5, 6, 10, 15, 19, 30, 38, 57, 95]:
        if 570 % k_len == 0:
            chunks = [faed[i:i+k_len] for i in range(0, 570, k_len)]
            c_cnt = Counter(chunks)
            n_ch = len(chunks)
            ic_c = sum(v * (v - 1) for v in c_cnt.values()) / (n_ch * (n_ch - 1)) if n_ch > 1 else 0
            print(f"  faed en bloques de {k_len:2d} ({n_ch:3d} bloques): únicos={len(c_cnt)}/{n_ch} | IC={ic_c:.5f}")

    # =========================================================================
    # 4. ¿QUÉ PASA SI SEPARADOR '0' EN DBBI Y FAED VIENE DADO POR ABBA1 (104) O POR SUB-PALABRAS?
    # =========================================================================
    # En Exp 507 vimos que abba1 tiene 104 chars (52 'a' y 52 'b').
    # ¿Qué pasa si en dbbi (91 chars), insertamos '0' ('o') en las posiciones indicadas por una máscara
    # o dividimos dbbi por 'b' (los 30 'b's actúan como '0' -> ya probado en 1D, veamos qué hex dio)?
    s_b_zero = "".join("0" if c == "b" else str(ord(c) - 96) for c in dbbi)
    b_b_zero = int_to_bytes_safe(int(s_b_zero, 10))
    print(f"\n[4] dbbi con 'b'='0' -> int(base10) -> {len(b_b_zero)} bytes hex: {b_b_zero.hex()[:60]}...")
    # Y si cada token entre 'b's (los 33 fragmentos no-'b' de dbbi) se convierte de base 10 a hex/ASCII o se suma:
    frags_no_b = [f for f in dbbi.split("b") if f]
    frags_all_b = dbbi.split("b")
    print(f"  dbbi split('b'): {len(frags_all_b)} partes totales, {len(frags_no_b)} no vacías: {frags_no_b[:15]}...")
    # Sumas por fragmento entre 'b's:
    sums_no_b = [sum(ord(c) - 96 for c in f) for f in frags_no_b]
    sums_all_b = [sum(ord(c) - 96 for c in f) for f in frags_all_b]
    print(f"  Sumas de los 33 fragmentos no-'b': {sums_no_b}")
    print(f"  Max suma fragmento: {max(sums_no_b)}, Min: {min(sums_no_b)}")
    # ¡MIRA ESAS SUMAS DE LOS 33 FRAGMENTOS NO-'b'! ¿Están entre 1 y 33 (o 1..26 mod 26)?!
    s_sums_mod26_a1 = "".join(chr((x - 1) % 26 + 97) for x in sums_no_b)
    s_sums_mod26_a0 = "".join(chr(x % 26 + 97) for x in sums_no_b)
    print(f"  33 fragmentos sumados -> letras (a=1 mod 26): {s_sums_mod26_a1}")
    print(f"  33 fragmentos sumados -> letras (a=0 mod 26): {s_sums_mod26_a0}")
    cands.update([s_sums_mod26_a1, s_sums_mod26_a0])

    # ¿Y si cada fragmento entre 'b's en faed se suma igual?
    faed_frags_no_b = [f for f in faed.split("b") if f]
    print(f"  faed split('b'): {len(faed_frags_no_b)} fragmentos no vacíos.")

    print(f"\nTotal candidatos de alta calidad extraídos en Exp 509b: {len(cands)}")

if __name__ == "__main__":
    main()
