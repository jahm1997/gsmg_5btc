"""
Exp 509 — Ejecución Profunda de Vía 2 (Opción 1 de jahm1997: EBCDIC cp1141 nativo en dbbi y faed):
En EBCDIC (cp1141 / cp273), el alfabeto se parte de fábrica en bloques de 9 (Low Nibble 1..9 = a..i, sin ceros 'o'):
- Bloque 0 (Zona 0x8 / 0xC): a..i (0x81..0x89) -> Low Nibble 1..9
- Bloque 1 (Zona 0x9 / 0xD): j..r (0x91..0x99) -> Low Nibble 1..9
- Bloque 2 (Zona 0xA / 0xE): s..z (0xA2..0xA9) -> Low Nibble 2..9 (0xA1 = ß/~ en cp1141/cp273)

Este script investiga y ejecuta exhaustivamente:
1) Los 42 pares de dbbi en 7x13 (quitando C12, o quitando cada columna C00..C12, por filas y por columnas)
   como bytes EBCDIC (Zona, Dígito) y (Dígito, Zona), tanto directamente como mediante sustitución homofónica/monoalfabética
   de los 24 pares únicos (IC = 0.05343).
2) La interacción EBCDIC nativa entre dbbi (91 nibbles bajos 1..9) y M91 (91 letras con Zona EBCDIC {0,1,2} y Dígito EBCDIC {1..9}):
   - Reconstrucción de byte EBCDIC tomando la Zona de M91 y el Dígito de dbbi (y viceversa).
   - Resta / Suma / XOR en el espacio de bytes EBCDIC cp1141 entre dbbi y M91.
   - Resta / Suma modular en base 9 (Dígito EBCDIC 1..9) entre dbbi y el Dígito EBCDIC de M91.
3) Los 12 pares de faed (25 chars -> 12 pares + 1 char) bajo la misma lente EBCDIC cp1141.
4) Evaluación criptográfica contra salph_inner, p32_trailing y cosmic en gsmg_oracle.py.
"""

import os
import sys
import hashlib
import base64
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
FAED = "faedefifabcihgcdbaahechfg"

def get_exact_dbbi():
    return DBBI

def ebcdic_zone_and_digit(ch: str):
    """
    Devuelve (zona_0_1_2, digito_1_9, byte_ebcdic_lower, byte_ebcdic_upper) en cp273/cp1141 para una letra A..Z / a..z.
    En EBCDIC:
      A..I (a..i): zona=0 (0x8 / 0xC), dig=1..9
      J..R (j..r): zona=1 (0x9 / 0xD), dig=1..9
      S..Z (s..z): zona=2 (0xA / 0xE), dig=2..9
    """
    b_low = ch.lower().encode("cp273")[0]
    b_upp = ch.upper().encode("cp273")[0]
    hi = (b_low >> 4) & 0xF   # 8, 9, o 10 (0xA)
    lo = b_low & 0xF          # 1..9
    zone = hi - 8             # 0, 1, 2
    return zone, lo, b_low, b_upp

def ebcdic_from_zone_digit(zone_012: int, dig_1_9: int) -> str:
    """
    Convierte (zone in {0,1,2}, dig in {1..9}) a carácter usando cp273/cp1141:
      zone 0, dig 1..9 -> 0x81..0x89 -> a..i
      zone 1, dig 1..9 -> 0x91..0x99 -> j..r
      zone 2, dig 2..9 -> 0xA2..0xA9 -> s..z
      zone 2, dig 1    -> 0xA1 ('~' en cp037/cp500, 'ß' en cp273/cp1141, o mapeado a '_' / '0' / 's')
    """
    hi = 8 + (zone_012 % 3)
    b = (hi << 4) | (dig_1_9 & 0xF)
    try:
        ch = bytes([b]).decode("cp273")
        return ch
    except Exception:
        return "?"

def ebcdic_27_slot(zone_012: int, dig_1_9: int, slot19_char: str = ".") -> str:
    """
    Tabla EBCDIC 3x9 limpia:
      zone 0, dig 1..9 -> a..i (slots 1..9)
      zone 1, dig 1..9 -> j..r (slots 10..18)
      zone 2, dig 1    -> slot19_char (0xA1)
      zone 2, dig 2..9 -> s..z (slots 20..27)
    """
    z = zone_012 % 3
    d = ((dig_1_9 - 1) % 9) + 1
    if z == 0:
        return chr(ord('a') + d - 1)
    elif z == 1:
        return chr(ord('j') + d - 1)
    else:
        if d == 1:
            return slot19_char
        else:
            return chr(ord('s') + d - 2)

def ebcdic_26_shift(zone_012: int, dig_1_9: int) -> str:
    """
    Desplazamiento por bloques de 9 (+0, +9, +18):
    idx = zone*9 + (dig - 1) -> 0..26 (donde 26 envuelve o es espacio).
    """
    idx = (zone_012 % 3) * 9 + ((dig_1_9 - 1) % 9)
    if idx < 26:
        return chr(ord('a') + idx)
    return "_"

def load_ciphertexts():
    cts = {}
    salph_path = os.path.join(BASE_DIR, "ct_salphaseion.txt")
    if os.path.exists(salph_path):
        with open(salph_path, "rb") as f:
            raw = f.read().strip()
            cts["salph_inner"] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    p32_t_path = os.path.join(BASE_DIR, "ct_p32_trailing.txt")
    if os.path.exists(p32_t_path):
        with open(p32_t_path, "rb") as f:
            raw = f.read().strip()
            cts["p32_trailing"] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    cosmic_path = os.path.join(BASE_DIR, "ct_cosmic.txt")
    if os.path.exists(cosmic_path):
        with open(cosmic_path, "rb") as f:
            raw = f.read().strip()
            cts["cosmic"] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    return cts

def main():
    dbbi = get_exact_dbbi()
    assert len(dbbi) == 91 and len(M91) == 91, f"Longitudes: {len(dbbi)}, {len(M91)}"
    print("=" * 76)
    print("EXP 509: DISECCIÓN PROFUNDA VÍA 2 — EBCDIC cp1141 EN DBBI (91 / 42 PARES) Y FAED")
    print("=" * 76)

    cands = set()

    # =========================================================================
    # PARTE 1: INTERACCIÓN EBCDIC NATIVA 91 <-> 91 ENTRE DBBI Y M91
    # =========================================================================
    print("\n[PARTE 1] Interacción EBCDIC cp1141 entre dbbi (91) y M91 (91):")
    d_nums = [ord(c) - ord('a') + 1 for c in dbbi]   # 1..9
    m_ebcdic = [ebcdic_zone_and_digit(c) for c in M91]
    m_zones = [x[0] for x in m_ebcdic]               # 0, 1, 2
    m_digs  = [x[1] for x in m_ebcdic]               # 1..9

    # 1.1: Zona de M91 (0,1,2) + Dígito de dbbi (1..9)
    s_zM_dD_27 = "".join(ebcdic_27_slot(z, d, ".") for z, d in zip(m_zones, d_nums))
    s_zM_dD_26 = "".join(ebcdic_26_shift(z, d) for z, d in zip(m_zones, d_nums))
    print(f"  1.1a Zona(M91) + Dig(dbbi) [3x9 EBCDIC]: {s_zM_dD_27}")
    print(f"  1.1b Zona(M91) + Dig(dbbi) [+0/+9/+18] : {s_zM_dD_26}")

    # 1.2: Zona de M91 + Dígito restado/sumado en mod 9 entre dbbi y Dig(M91)
    # En EBCDIC cada bloque tiene exactamente 9 posiciones (1..9).
    # ¿Qué pasa si restamos/sumamos los dígitos bajos (1..9) dentro del bloque EBCDIC de M91?
    for mode_name, fn_d in [
        ("dD_minus_dM_mod9", lambda d, m: ((d - m) % 9) + 1),
        ("dM_minus_dD_mod9", lambda d, m: ((m - d) % 9) + 1),
        ("dD_plus_dM_mod9",  lambda d, m: ((d + m - 2) % 9) + 1),
        ("dD_xor_dM",        lambda d, m: (((d ^ m) - 1) % 9) + 1),
    ]:
        s27 = "".join(ebcdic_27_slot(z, fn_d(d, m), ".") for z, m, d in zip(m_zones, m_digs, d_nums))
        s26 = "".join(ebcdic_26_shift(z, fn_d(d, m)) for z, m, d in zip(m_zones, m_digs, d_nums))
        print(f"  1.2 [{mode_name:17s}] (3x9): {s27}")
        print(f"  1.2 [{mode_name:17s}] (26) : {s26}")
        cands.update([s27, s26, s27.replace(".", "")])

    # 1.3: ¿Y si dbbi[i] (1..9) codifica TANTO un cambio de zona ((d-1)//3 in 0..2) COMO un cambio de dígito ((d-1)%3 in 0..2)?
    # ¡OJO! 9 valores (1..9) = 3 x 3 = producto cartesiano exacto de {0,1,2} x {0,1,2}!
    print("\n[HALLAZGO MATEMÁTICO] 9 letras (a..i = 0..8) es 3 x 3 (base 3 de 2 trits: trit_alto in {0,1,2}, trit_bajo in {0,1,2})!")
    for name_t, fn_z, fn_d in [
        ("zM+tritHi_dM+tritLo", lambda z, d: (z + (d-1)//3) % 3, lambda m, d: ((m - 1 + (d-1)%3) % 9) + 1),
        ("zM-tritHi_dM-tritLo", lambda z, d: (z - (d-1)//3) % 3, lambda m, d: ((m - 1 - (d-1)%3) % 9) + 1),
        ("zM+tritLo_dM+tritHi", lambda z, d: (z + (d-1)%3) % 3,  lambda m, d: ((m - 1 + (d-1)//3) % 9) + 1),
        ("zM-tritLo_dM-tritHi", lambda z, d: (z - (d-1)%3) % 3,  lambda m, d: ((m - 1 - (d-1)//3) % 9) + 1),
    ]:
        s27 = "".join(ebcdic_27_slot(fn_z(z, d), fn_d(m, d), ".") for z, m, d in zip(m_zones, m_digs, d_nums))
        s26 = "".join(ebcdic_26_shift(fn_z(z, d), fn_d(m, d)) for z, m, d in zip(m_zones, m_digs, d_nums))
        print(f"  1.3 [{name_t:20s}]: {s26}")
        cands.update([s27, s26])

    # 1.4: Resta / Suma en bytes EBCDIC directos cp273:
    # En cp273, dbbi son bytes en 0x81..0x89 y M91 son bytes en 0xC1..0xE9 (o minúsculas 0x81..0xA9).
    dbbi_eb_bytes = dbbi.encode("cp273")
    m91_eb_low = M91.lower().encode("cp273")
    m91_eb_upp = M91.upper().encode("cp273")
    # Diferencia entre m91_eb_low y dbbi_eb_bytes
    diff_eb = [m - d for m, d in zip(m91_eb_low, dbbi_eb_bytes)]
    print(f"  1.4 Diferencias byte EBCDIC (M91_low - dbbi) primeros 20: {diff_eb[:20]}")

    # =========================================================================
    # PARTE 2: LOS 42 PARES DE DBBI EN 7x13 (QUITANDO C12) COMO BYTES EBCDIC
    # =========================================================================
    print("\n[PARTE 2] Los 42 pares de dbbi en 7x13 (sin C12) bajo decodificación EBCDIC cp1141:")
    rows_7x13 = [dbbi[r*13:(r+1)*13] for r in range(7)]
    c12_col = "".join(r[12] for r in rows_7x13)   # "ggebffe" -> espera: veamos cuál es C12 real
    print(f"  Columna C12 (7 chars): {c12_col} -> digs {[ord(c)-96 for c in c12_col]}")

    pairs_42_row = []
    for r in rows_7x13:
        for c in range(0, 12, 2):
            pairs_42_row.append(r[c:c+2])

    pairs_42_col = []
    # Si leemos por pares verticales o por columnas de 12x7
    flat_no_c12 = "".join(r[:12] for r in rows_7x13)
    col_flat_no_c12 = "".join(rows_7x13[r][c] for c in range(12) for r in range(7))
    pairs_42_col = [col_flat_no_c12[i:i+2] for i in range(0, 84, 2)]

    print(f"  42 pares por fila (sin C12): {' '.join(pairs_42_row[:14])} ...")
    cnt_42 = Counter(pairs_42_row)
    print(f"  Pares únicos: {len(cnt_42)} / 42 | Top 10: {cnt_42.most_common(10)}")

    # Análisis de primera letra vs segunda letra de los 42 pares
    first_chars = [p[0] for p in pairs_42_row]
    second_chars = [p[1] for p in pairs_42_row]
    print(f"  Frecuencia 1ra letra del par (Zona?): {dict(Counter(first_chars).most_common())}")
    print(f"  Frecuencia 2da letra del par (Dígito?): {dict(Counter(second_chars).most_common())}")

    # ¿Qué pasa si mapeamos el primer elemento x in 1..9 a Zona {0,1,2} de todas las formas naturales:
    #   z_mod3 = (x - 1) % 3
    #   z_div3 = (x - 1) // 3
    #   z_b_is_0 = 0 si x==2 ('b'), 1 si x in {5,6,7} ('e','f','g'), 2 en otro caso
    # y el segundo elemento y in 1..9 es directamente el Dígito EBCDIC 1..9 (¡o viceversa: y es Zona y x es Dígito!)?
    zone_maps = {
        "z_mod3_012": lambda x: (x - 1) % 3,
        "z_mod3_120": lambda x: x % 3,
        "z_mod3_201": lambda x: (x + 1) % 3,
        "z_div3_012": lambda x: (x - 1) // 3,
        "z_div3_210": lambda x: 2 - ((x - 1) // 3),
        "z_b0_ef1_gh2": lambda x: 0 if x <= 2 else (1 if x <= 6 else 2),
        "z_b1_ef0_gh2": lambda x: 1 if x == 2 else (0 if x <= 5 else 2),
    }

    print("\n  Decodificaciones EBCDIC directas de los 42 pares (Zona, Dígito) y (Dígito, Zona):")
    for zname, zfn in zone_maps.items():
        # (Zona=p[0], Dig=p[1])
        dec_xy_27 = "".join(ebcdic_27_slot(zfn(ord(p[0])-96), ord(p[1])-96, ".") for p in pairs_42_row)
        dec_xy_26 = "".join(ebcdic_26_shift(zfn(ord(p[0])-96), ord(p[1])-96) for p in pairs_42_row)
        # (Dig=p[0], Zona=p[1])
        dec_yx_27 = "".join(ebcdic_27_slot(zfn(ord(p[1])-96), ord(p[0])-96, ".") for p in pairs_42_row)
        dec_yx_26 = "".join(ebcdic_26_shift(zfn(ord(p[1])-96), ord(p[0])-96) for p in pairs_42_row)

        print(f"    [{zname:14s}] XY(3x9): {dec_xy_27} | YX(3x9): {dec_yx_27}")
        cands.update([dec_xy_27, dec_xy_26, dec_yx_27, dec_yx_26])

        # También sobre pairs_42_col (leídos por columna)
        dec_col_xy = "".join(ebcdic_27_slot(zfn(ord(p[0])-96), ord(p[1])-96, ".") for p in pairs_42_col)
        dec_col_yx = "".join(ebcdic_27_slot(zfn(ord(p[1])-96), ord(p[0])-96, ".") for p in pairs_42_col)
        cands.update([dec_col_xy, dec_col_yx])

    # =========================================================================
    # PARTE 3: ¿Y SI C12 ES EL SELECTOR POR FILA DE LOS 42 PARES, O QUITAMOS OTRA COLUMNA?
    # =========================================================================
    print("\n[PARTE 3] Comparación de IC de 42 pares al omitir cada una de las 13 columnas C00..C12:")
    for drop_c in range(13):
        p42 = []
        for r in rows_7x13:
            rem = r[:drop_c] + r[drop_c+1:]
            for c in range(0, 12, 2):
                p42.append(rem[c:c+2])
        cnt = Counter(p42)
        ic = sum(v * (v - 1) for v in cnt.values()) / (42 * 41)
        print(f"  Drop C{drop_c:02d} ({''.join(r[drop_c] for r in rows_7x13)}): IC={ic:.5f} | únicos={len(cnt)}/42 | top={cnt.most_common(4)}")

    # =========================================================================
    # PARTE 4: ¿Y SI QUITAMOS LAS 3 COLUMNAS MURO DE 'b' (C04, C06, C10) -> 7x10 = 70 (35 PARES)?
    # =========================================================================
    print("\n[PARTE 4] Quitando los 3 muros de 'b' (C04, C06, C10) -> 7x10 = 70 chars (35 pares):")
    wall_cols = {4, 6, 10}
    rows_7x10 = ["".join(r[c] for c in range(13) if c not in wall_cols) for r in rows_7x13]
    pairs_35 = [r[c:c+2] for r in rows_7x10 for c in range(0, 10, 2)]
    cnt_35 = Counter(pairs_35)
    ic_35 = sum(v * (v - 1) for v in cnt_35.values()) / (35 * 34)
    print(f"  35 pares (sin C04,C06,C10): IC={ic_35:.5f} | únicos={len(cnt_35)}/35 | top={cnt_35.most_common(6)}")
    for zname, zfn in zone_maps.items():
        d35_xy = "".join(ebcdic_27_slot(zfn(ord(p[0])-96), ord(p[1])-96, ".") for p in pairs_35)
        d35_yx = "".join(ebcdic_27_slot(zfn(ord(p[1])-96), ord(p[0])-96, ".") for p in pairs_35)
        cands.update([d35_xy, d35_yx])

    # =========================================================================
    # PARTE 5: FAED (25 chars -> 12 pares) BAJO EBCDIC cp1141
    # =========================================================================
    print("\n[PARTE 5] FAED (25 chars) bajo EBCDIC cp1141 (12 pares quitando idx 0 o idx 24):")
    for drop_idx in [0, 12, 24]:
        f24 = FAED[:drop_idx] + FAED[drop_idx+1:]
        p12 = [f24[i:i+2] for i in range(0, 24, 2)]
        for zname, zfn in list(zone_maps.items())[:3]:
            f_xy = "".join(ebcdic_27_slot(zfn(ord(p[0])-96), ord(p[1])-96, ".") for p in p12)
            f_yx = "".join(ebcdic_27_slot(zfn(ord(p[1])-96), ord(p[0])-96, ".") for p in p12)
            print(f"  faed (drop {drop_idx:2d}, {zname}): XY={f_xy} | YX={f_yx}")
            cands.update([f_xy, f_yx])

    # Evaluar todos los candidatos contra el Oráculo
    cts = load_ciphertexts()
    hits = []
    tested = 0
    for cand in sorted(cands):
        for pw_bytes in [hashlib.sha256(cand.encode()).hexdigest().encode(), cand.encode()]:
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes)
                if res:
                    hits.append((ct_name, cand, res))
                    print(f"[HIT!] {ct_name}: {cand} -> {res}")

    print(f"\nTotal evaluaciones AES-256-CBC en Vía 2 (primera pasada): {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
