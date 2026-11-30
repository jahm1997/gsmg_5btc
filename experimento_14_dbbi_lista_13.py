# -*- coding: utf-8 -*-
"""
Experimento 14:
Ataque Uno por Uno: "The Two Final Blocks Are Lists, Not Numbers" + "¿91 y 570 valores de qué?"
Hallazgo formal de Hosterjack (@DaneelOlivaw, intento 0243):
- dbbi (91) y faed (570) tienen una distribución estadística que prueba que NO son números en base 9.
- Son LISTAS de 91 y 570 valores pequeños en escala 0..8 (a=0 o a=1..9).
- Exactamente como el bloque central `abba1` que está entre ellos, el cual es una lista de bits (104 bits)
  que codifica la palabra 'matrixsumlist'.

Hipótesis de decodificación de listas:
1. dbbi (91) como lista:
   - 91 valores en a..i. Si cada símbolo representa un desplazamiento, un salto de índice,
     o si mapeamos los valores según sustituciones simples de lista hacia caracteres.
   - ¿Qué pasa si dbbi es un cifrado de sustitución polialfabética o Vigenère/Beaufort
     donde la clave es la lista matrixsumlist (29 dígitos o 13 letras)?
   - O si dbbi es un mensaje cifrado con una clave fija que ya tenemos de fases anteriores:
     * 'theseedisplanted' (16)
     * 'theflowerblossomsthroughwhatseemstobeaconcretesurface' (52)
     * 'causality' (9)
     * 'thematrixhasyou' (15)
     * 'thechoiceisours' (15)
     * 'jacquefresco' (12)
     * 'matrixsumlist' (13) -> ¡91 es múltiplo de 13! 91 = 7 x 13!
     ¡OJO!: 'matrixsumlist' tiene EXACTAMENTE 13 letras.
     dbbi tiene EXACTAMENTE 91 caracteres = 7 x 13 caracteres!
     Si aplicas 'matrixsumlist' (13 letras) repetida 7 veces sobre dbbi (91 letras),
     ¡la longitud encaja EXACTAMENTE sin que sobre ni falte un solo carácter!
"""
import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(DBBI) == 91

def evp_sha256(password_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(password_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + password_bytes + salt).digest()
    return d1, d2[:16]

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    h1 = hashlib.sha256(b_utf8).hexdigest().encode("ascii")

    for mode, pwb in [
        ("ascii", b_utf8),
        ("sha1_hex", h1),
        ("sha1_raw", hashlib.sha256(b_utf8).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_sha256(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if pr >= 0.60:
                    print(f"\n[!!! AES HIT !!!] {bname} | {label} ({mode}): '{s[:60]}' -> {body}\n")
                    hits += 1

print("=== PROBANDO CLAVES DE 13 LETRAS SOBRE DBBI (91 = 7 x 13) ===")
# Clave 1: 'matrixsumlist' (13 letras)
# Alfabeto: a..i (9 letras) o a..z (26 letras)
KEY_13 = "matrixsumlist"

# Modulo 9 (alfabeto a..i):
c_vals = [ord(c) - ord('a') for c in DBBI] # 0..8
k_vals_9 = [ord(c) - ord('a') for c in KEY_13] # en mod 9
k_vals_26 = [ord(c) - ord('a') for c in KEY_13] # en mod 26

# Variantes Vigenere / Beaufort en mod 9:
v_sub9 = "".join(chr(((c - k_vals_9[i % 13]) % 9) + ord('a')) for i, c in enumerate(c_vals))
v_add9 = "".join(chr(((c + k_vals_9[i % 13]) % 9) + ord('a')) for i, c in enumerate(c_vals))
v_beau9 = "".join(chr(((k_vals_9[i % 13] - c) % 9) + ord('a')) for i, c in enumerate(c_vals))

print(f"  Vigenere (dbbi - matrixsumlist mod 9): {v_sub9}")
print(f"  Vigenere (dbbi + matrixsumlist mod 9): {v_add9}")
print(f"  Beaufort (matrixsumlist - dbbi mod 9): {v_beau9}")

for cand in [v_sub9, v_add9, v_beau9]:
    test_pw(cand, "dbbi_mod9_vigenere")
    # Probar shabef (int -> hex -> ascii)
    d_str = "".join(str(ord(ch) - ord('a') + 1) for ch in cand)
    try:
        val = int(d_str)
        h = hex(val)[2:]
        if len(h) % 2 == 1: h = "0" + h
        raw = bytes.fromhex(h)
        pr = sum(32 <= b < 127 for b in raw) / max(1, len(raw))
        if pr >= 0.60:
            txt = raw.decode("ascii", errors="ignore")
            print(f"    shabef decode: {txt}")
            test_pw(txt, "dbbi_shabef_mod9")
    except Exception:
        pass

# ¿Y si leemos dbbi como matriz 7x13 o 13x7 por columnas?
grid_7x13 = [DBBI[i*13:(i+1)*13] for i in range(7)]
cols_7x13 = "".join("".join(grid_7x13[r][c] for r in range(7)) for c in range(13))

grid_13x7 = [DBBI[i*7:(i+1)*7] for i in range(13)]
cols_13x7 = "".join("".join(grid_13x7[r][c] for r in range(13)) for c in range(7))

for tname, trans in [("cols_7x13", cols_7x13), ("cols_13x7", cols_13x7)]:
    test_pw(trans, tname)
    # y con shabef:
    d_str = "".join(str(ord(ch) - ord('a') + 1) for ch in trans)
    try:
        h = hex(int(d_str))[2:]
        if len(h) % 2 == 1: h = "0" + h
        raw = bytes.fromhex(h)
        pr = sum(32 <= b < 127 for b in raw) / max(1, len(raw))
        if pr >= 0.60:
            txt = raw.decode("ascii", errors="ignore")
            print(f"    shabef {tname}: {txt}")
            test_pw(txt, f"shabef_{tname}")
    except Exception:
        pass

print(f"\nTotal candidatos probados en Experimento 14: {len(tested)} | Hits AES: {hits}")

