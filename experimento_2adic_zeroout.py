# -*- coding: utf-8 -*-
"""
Experimento 4: Analisis 2-adico (Hensel lifting) y por bloques de DBBI (91) y FAED (570)
bajo la transformacion exacta de SalPhaseIon (agda / cfob):
  letras (a..i -> 1..9, zeroed_out -> 0) -> int(base 10 o base 9) -> hex -> ASCII.
Tambien verifica si 'zeroed out' significa ELIMINAR (ASCII 127 = DEL) ciertos caracteres antes de decodificar.
"""
import binascii
import math
import re
from pathlib import Path

BASE_DIR = Path("puzzles/gsmg_5btc")
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)
AGDA = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
CFOB = "cfobfdhgdobdgooiigdocdaoofidh"

print("=== 1. ANATOMIA EXACTA DE AGDA Y CFOB (LOS DOS BLOQUES RESUELTOS DE SALPHASEION) ===")
for name, s in [("AGDA", AGDA), ("CFOB", CFOB)]:
    dec = s.translate(str.maketrans("abcdefghio", "1234567890"))
    val = int(dec, 10)
    hx = hex(val)[2:]
    txt = binascii.a2b_hex(hx).decode("ascii")
    o_pos0 = [i for i, ch in enumerate(s) if ch == "o"]
    o_pos1 = [i+1 for i, ch in enumerate(s) if ch == "o"]
    print(f"{name} (len={len(s)} -> {len(txt)} chars ASCII = '{txt}'):")
    print(f"  Cantidad de 'o' (0): {len(o_pos0)} en indices 0-based {o_pos0} | 1-based {o_pos1}")
    # ¿Que habria pasado si en AGDA o CFOB los '0's se hubieran eliminado o reemplazado?
    s_no_o = s.replace("o", "")
    print(f"  Longitud sin 'o': {len(s_no_o)}")

# 2. Analizar la longitud de DBBI (91) y FAED (570) en bytes si son enteros decimales:
# Para que un entero decimal D de longitud L codifique exactamente B bytes ASCII (2B digitos hex, con primer byte en 0x61..0x7a 'a'..'z'):
# El valor minimo es 0x61 * 256^(B-1) y el maximo es 0x7b * 256^(B-1).
print("\n=== 2. LONGITUDES EN BYTES COMPATIBLES CON 91 DIGITOS DECIMALES (DBBI) ===")
for B in range(30, 42):
    low = 0x61 * (256 ** (B - 1))
    high = 0x7b * (256 ** (B - 1)) - 1
    d_low = str(low)
    d_high = str(high)
    print(f"  B={B:2d} bytes ASCII ('a'..'z' al inicio): longitud decimal entre {len(d_low)} ({d_low[:6]}...) y {len(d_high)} ({d_high[:6]}...)")

# ¡MIRA ESO!
# En DBBI, el primer caracter es 'd' = 4 (4229262833...)!
# Veamos para cual B el rango [0x20 * 256^(B-1), 0x7f * 256^(B-1)] contiene un numero de 91 digitos que empiece por '4229...':
val_dbbi_raw = int(DBBI.translate(str.maketrans("abcdefghi", "123456789")))
hx_dbbi_raw = hex(val_dbbi_raw)[2:]
print(f"\nDBBI sin cambios (91 digitos, empieza por {str(val_dbbi_raw)[:10]}):")
print(f"  Hex len = {len(hx_dbbi_raw)} ({len(hx_dbbi_raw)/2:.1f} bytes), primeros digitos hex = {hx_dbbi_raw[:16]}")
# Notar que len(hx_dbbi_raw) = 76 hex digits = 38 bytes, y empieza por '1f63...' (0x1f = 31, NO es ASCII imprimible!).
# ¿Por que empieza por 0x1f63... en vez de 0x61..0x7a?!
# Porque 4.229 * 10^90 / 256^37 = 31.38 (0x1f)!
# ¿Y si la longitud decimal real NO es 91, sino que ALGUNOS CARACTERES FUERON INSERTADOS Y DEBEN ELIMINARSE (ASCII 127 = DEL)?!
print("\n=== 3. PRUEBA DE LONGITUD TRAS ELIMINAR K CARACTERES (ASCII 127 = DEL) EN DBBI ===")
for rem_len in range(10, 91):
    # Si un numero decimal empieza por ~4.229 * 10^(rem_len - 1), ¿cual es su primer byte en hex?
    approx_val = int(str(val_dbbi_raw)[:rem_len])
    hx_a = hex(approx_val)[2:]
    if len(hx_a) % 2 == 0:
        first_byte = int(hx_a[:2], 16)
        if 0x30 <= first_byte <= 0x7a:
            print(f"  Longitud decimal = {rem_len:2d} (eliminando {91-rem_len:2d} chars) -> {len(hx_a)//2:2d} bytes, 1er byte = 0x{first_byte:02x} ('{chr(first_byte)}')")

