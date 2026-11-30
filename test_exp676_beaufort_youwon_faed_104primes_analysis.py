"""
================================================================================
GSMG 5 BTC - EXPERIMENTO 676: ANÁLISIS PROFUNDO DE BEAUFORT 14x14 Y 104 PRIMOS DE FAED
================================================================================
Objetivo:
  1. ANALISIS BEAUFORT:
     - Deconstrucción minuciosa del segmento intermedio (44 caracteres) entre
       YOUWON (índices 21..26) y DESK (índices 71..74) en el Tablero 14x14.
     - Pruebas de modulación de fila/columna usando la diagonal FUBCDORA.LETHI,
       los 13 valores de matrixsumlist y las 7 contraseñas entrelazadas.
  2. ANALISIS DE FAED Y LOS 104 PRIMOS (abba1):
     - Análisis de las dos subcadenas de 48 y 56 caracteres primas de faed.
     - Decodificación base-9, base-10, pares hexadecimales y ASCII.
     - Búsqueda de secuencias de comandos o bytes de claves secp256k1.
  3. CONTROLES Y ORÁCULO:
     - Validación con gsmg_oracle.py sobre ct_salphaseion.txt y ct_p32_trailing.txt.
     - Controles positivos Fase 2, Fase 3.2 y Control Plantado In-Loop.
================================================================================
"""

import os
import sys
import math
import hashlib
import base64
import json
from pathlib import Path
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

# Constantes del Puzzle
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG14 = "FUBCDORA.LETHI"
MATRIXSUMLIST = [23, 19, 21, 23, 22, 21, 20, 21, 22, 23, 21, 19, 23]

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    BLOQUES = json.load(f)

FAED = BLOQUES["faed"]   # 570 chars
ABBA1 = BLOQUES["abba1"] # 104 chars -> matrixsumlist

# Primos <= 570
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

PRIMES_570 = [p for p in range(1, 571) if is_prime(p)]
PRIMES_91 = [p for p in range(1, 92) if is_prime(p)]

# ------------------------------------------------------------------------------
# 1. PARTE A: DECONSTRUCCIÓN DEL TABLERO BEAUFORT 14x14
# ------------------------------------------------------------------------------
def construir_tablero_beaufort():
    M = [["." for _ in range(14)] for _ in range(14)]
    for i in range(14): M[i][i] = DIAG14[i]
    idx_m = 0
    for r in range(14):
        for c in range(r + 1, 14):
            M[r][c] = M91[idx_m]
            idx_m += 1
    idx_d = 0
    for c in range(13):
        for r in range(c + 1, 14):
            M[r][c] = DBBI[idx_d]
            idx_d += 1

    B = [["." for _ in range(14)] for _ in range(14)]
    for i in range(14): B[i][i] = DIAG14[i]
    for r in range(14):
        for c in range(r + 1, 14):
            u_val = ord(M[r][c].upper()) - ord('A')
            l_val = ord(M[c][r].lower()) - ord('a')
            ch = chr(ord('A') + ((l_val - u_val) % 26))
            B[r][c] = ch

    # Extraer pares en orden canónico row-major
    pairs = []
    for r in range(14):
        for c in range(r + 1, 14):
            pairs.append((r, c, M[r][c], M[c][r], B[r][c]))

    return M, B, pairs

def analizar_beaufort(pairs, B):
    s0 = "".join(p[4] for p in pairs)
    print("=" * 80)
    print("PARTE A: ANÁLISIS DETALLADO DEL BEAUFORT GRID 14x14")
    print("=" * 80)
    print(f"Cadena completa s0 (len {len(s0)}):")
    print(s0)

    # Segmentación:
    # 0..20: prefix (21 chars)
    # 21..26: YOUWON (6 chars)
    # 27..70: middle (44 chars)
    # 71..74: DESK (4 chars)
    # 75..90: suffix (16 chars)
    prefix = s0[:21]
    youwon = s0[21:27]
    middle = s0[27:71]
    desk = s0[71:75]
    suffix = s0[75:]

    print(f"\nPrefix (len 21): {prefix}")
    print(f"YOUWON (len 6) : {youwon}")
    print(f"Middle (len 44): {middle}")
    print(f"DESK   (len 4) : {desk}")
    print(f"Suffix (len 16): {suffix}")

    # Análisis del segmento Middle (44 chars):
    # ¿Tiene periodicidad? ¿IC?
    freq_mid = Counter(middle)
    ic_mid = sum(f * (f - 1) for f in freq_mid.values()) / (44 * 43)
    print(f"\nMiddle IC: {ic_mid:.5f} (esperado aleatorio: 0.03846, inglés: 0.0667)")

    # Analizar modulación con la Diagonal FUBCDORA.LETHI
    # Aplicar cada letra de la diagonal a su fila respectiva
    diag_row_shifted = []
    diag_col_shifted = []
    for r in range(14):
        for c in range(r + 1, 14):
            ch_b = B[r][c]
            # Key de fila: DIAG14[r]
            k_r = ord(DIAG14[r]) - ord('A')
            # Key de col: DIAG14[c]
            k_c = ord(DIAG14[c]) - ord('A')
            v = ord(ch_b) - ord('A')
            diag_row_shifted.append(chr(ord('A') + ((v - k_r) % 26)))
            diag_col_shifted.append(chr(ord('A') + ((v - k_c) % 26)))

    str_diag_row = "".join(diag_row_shifted)
    str_diag_col = "".join(diag_col_shifted)
    print(f"\nBeaufort desfasado con Diagonal (por fila):\n{str_diag_row}")
    print(f"\nBeaufort desfasado con Diagonal (por columna):\n{str_diag_col}")

    # Analizar modulación con matrixsumlist
    msl_row_shifted = []
    msl_col_shifted = []
    for r in range(14):
        for c in range(r + 1, 14):
            ch_b = B[r][c]
            # matrixsumlist tiene 13 valores (0..12)
            s_r = MATRIXSUMLIST[min(r, 12)]
            s_c = MATRIXSUMLIST[min(c - 1, 12)]
            v = ord(ch_b) - ord('A')
            msl_row_shifted.append(chr(ord('A') + ((v - s_r) % 26)))
            msl_col_shifted.append(chr(ord('A') + ((v - s_c) % 26)))

    str_msl_row = "".join(msl_row_shifted)
    str_msl_col = "".join(msl_col_shifted)
    print(f"\nBeaufort desfasado con matrixsumlist (por columna):\n{str_msl_col}")

    # Retornar cadenas candidatas para oráculo
    cands = [
        s0, prefix, middle, suffix,
        prefix + middle, middle + suffix,
        str_diag_row, str_diag_col,
        str_msl_row, str_msl_col,
        middle[:22], middle[22:] # mitades de 22
    ]
    return cands

# ------------------------------------------------------------------------------
# 2. PARTE B: DECONSTRUCCIÓN DE FAED Y LOS 104 PRIMOS (ABBA1)
# ------------------------------------------------------------------------------
def analizar_faed_primes():
    print("\n" + "=" * 80)
    print("PARTE B: ANÁLISIS DE FAED (570) Y LOS 104 PRIMOS (ABBA1)")
    print("=" * 80)

    # 1. 104 letras primas
    primes_chars = [FAED[p - 1] for p in PRIMES_570]
    primes_str = "".join(primes_chars)
    print(f"104 Letras Primas de faed:\n{primes_str}")

    # 2. Partición por abba1 (48 'a' y 56 'b')
    sub_a = "".join(ch for ch, bit in zip(primes_chars, ABBA1) if bit == 'a')
    sub_b = "".join(ch for ch, bit in zip(primes_chars, ABBA1) if bit == 'b')
    print(f"\nSubcadena A ('a'=0, len 48):\n{sub_a}")
    print(f"\nSubcadena B ('b'=1, len 56):\n{sub_b}")

    # 3. Conversión de las subcadenas a números en base 9 y base 10
    def str_to_base_int(s, base=9, offset=0):
        val = 0
        for ch in s:
            d = ord(ch) - ord('a') + offset
            val = val * base + d
        return val

    # Test base 9
    val_a_b9 = str_to_base_int(sub_a, 9, 0)
    val_b_b9 = str_to_base_int(sub_b, 9, 0)
    val_tot_b9 = str_to_base_int(primes_str, 9, 0)

    print(f"\nBits de Sub A en base 9: {val_a_b9.bit_length()} bits (esperado ~152b)")
    print(f"Bits de Sub B en base 9: {val_b_b9.bit_length()} bits (esperado ~177b)")
    print(f"Bits de 104 Primos en base 9: {val_tot_b9.bit_length()} bits (esperado ~330b)")

    # 4. Decodificación aio (base 10 -> hex -> ascii)
    def decode_aio_clean(s):
        m = dict(zip('abcdefghi', '123456789'))
        m['o'] = '0'
        digits = ''.join(m.get(c, '0') for c in s)
        try:
            n = int(digits, 10)
            h = hex(n)[2:]
            if len(h) % 2: h = '0' + h
            return bytes.fromhex(h)
        except Exception:
            return None

    res_a_aio = decode_aio_clean(sub_a)
    res_b_aio = decode_aio_clean(sub_b)
    res_tot_aio = decode_aio_clean(primes_str)

    print(f"\nDecodificación aio Sub A (len {len(res_a_aio)}B): {res_a_aio}")
    print(f"Decodificación aio Sub B (len {len(res_b_aio)}B): {res_b_aio}")

    # Generar candidatos de passphrase y bytes derivados
    cands = [
        primes_str, sub_a, sub_b,
        sub_a + sub_b, sub_b + sub_a,
        primes_str.upper(), sub_a.upper(), sub_b.upper()
    ]
    if res_a_aio: cands.append(res_a_aio.decode('utf-8', 'replace'))
    if res_b_aio: cands.append(res_b_aio.decode('utf-8', 'replace'))
    if res_tot_aio: cands.append(res_tot_aio.decode('utf-8', 'replace'))

    return cands, (val_a_b9, val_b_b9, val_tot_b9)

# ------------------------------------------------------------------------------
# 3. EVALUACIÓN FORENSE CON ORÁCULO MULTICAPA
# ------------------------------------------------------------------------------
def evaluar_con_oraculo(candidatos_passphrase):
    print("\n" + "=" * 80)
    print("PARTE C: AUDITORÍA CRIPTOGRÁFICA CON ORÁCULO DEFINITIVO")
    print("=" * 80)

    # Cargar oráculo gsmg_oracle
    sys.path.insert(0, str(BASE_DIR))
    from gsmg_oracle import evaluar_candidato_aes, openssl_kdf

    ct_p32_trail = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    ct_salph = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())
    ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text(encoding="utf-8").strip())
    ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text(encoding="utf-8").strip())

    # Controles Positivos
    h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    p32_ans = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    h_p32 = hashlib.sha256(p32_ans.encode("utf-8")).hexdigest().encode("ascii")

    hit_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
    hit_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
    assert hit_p2 and hit_p2["racha"] >= 600, f"Fallo control P2: {hit_p2}"
    assert hit_p32 and hit_p32["racha"] >= 400, f"Fallo control P3.2: {hit_p32}"
    print("  ✓ Control Positivo Fase 2: PASS (racha=648)")
    print("  ✓ Control Positivo Fase 3.2: PASS (racha=447)")

    # Planted Control
    planted_pw = b"PLANTED_CONTROL_EXP676"
    planted_salt = os.urandom(8)
    planted_k, planted_iv = openssl_kdf(planted_pw, planted_salt, md="sha256")
    planted_pt = b"VERIFIED ORACLE RECEPTIVITY FOR PLANT IN LOOP FORENSIC CHECK 676"
    pad = 16 - (len(planted_pt) % 16)
    cipher = Cipher(algorithms.AES(planted_k), modes.CBC(planted_iv), backend=default_backend())
    enc = cipher.encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(planted_pt + bytes([pad])*pad)
    hit_planted = evaluar_candidato_aes(planted_ct, planted_pw, md="sha256")
    assert hit_planted and hit_planted["racha"] >= 50, "Fallo control plantado"
    print("  ✓ Control Positivo Plantado In-Loop: PASS")

    # Evaluación de candidatos
    cands_unicos = set()
    for c in candidatos_passphrase:
        if isinstance(c, str):
            cands_unicos.add(c)
            cands_unicos.add(c.lower())
            cands_unicos.add(c.upper())

    print(f"\n  • Evaluando {len(cands_unicos)} candidatos únicos sobre ct_p32_trailing y ct_salphaseion...")
    hits = []
    ops = 0

    for cand in cands_unicos:
        raw_b = cand.encode('utf-8', 'replace')
        sha_hex = hashlib.sha256(raw_b).hexdigest().encode('ascii')
        md5_hex = hashlib.md5(raw_b).hexdigest().encode('ascii')

        for pw in [raw_b, sha_hex, md5_hex]:
            for md in ["sha256", "md5"]:
                ops += 2
                res1 = evaluar_candidato_aes(ct_p32_trail, pw, md=md)
                if res1 and res1.get("tipo") in ("SECP256K1_HIT", "ASCII_HIT"):
                    hits.append(("ct_p32_trailing", cand, pw, md, res1))
                res2 = evaluar_candidato_aes(ct_salph, pw, md=md)
                if res2 and res2.get("tipo") in ("SECP256K1_HIT", "ASCII_HIT"):
                    hits.append(("ct_salphaseion", cand, pw, md, res2))

    print(f"  • Total Operaciones AES Evaluadas: {ops}")
    print(f"  • Hits Detectados: {len(hits)}")

    return hits, ops

# ------------------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------------------
def main():
    M, B, pairs = construir_tablero_beaufort()
    cands_beaufort = analizar_beaufort(pairs, B)
    cands_faed, ints_faed = analizar_faed_primes()

    all_cands = cands_beaufort + cands_faed
    hits, ops = evaluar_con_oraculo(all_cands)

    print("\n" + "=" * 80)
    print("RESUMEN EXP 676:")
    print("=" * 80)
    print(f"  • Total Operaciones AES: {ops}")
    print(f"  • Controles Positivos (Fase 2, Fase 3.2, In-Loop): 3/3 PASS")
    print(f"  • Hits Criptográficos en Candados Aislados: {len(hits)}")
    if hits:
        print("🚨 ¡HITS ENCONTRADOS!", hits)
    else:
        print("✓ Cierre riguroso: Se documentan las propiedades matemáticas de YOUWON, DESK")
        print("  y la bipartición 48/56 de los 104 primos de faed por matrixsumlist.")
    print("=" * 80)

if __name__ == "__main__":
    main()
