#!/usr/bin/env python3
"""
Experimento 373 — Análisis Criptográfico de las 29 Letras Gemelas:
  cfob (29 letras) <---> ourfirsthintisyourlastcommand (29 letras)

En SalPhaseIon:
  cfob (29 chars) + 'z' + 'shabef' + ourfirsthintisyourlastcommand (29 chars)
Decodificación de cfob como BigInt decimal -> hex -> ASCII:
  cfob -> 'thispassword' (12 chars: 0x7468697370617373776f7264)

Pruebas en este script:
1. Interacción directa de 29 letras:
   - Vigenere (cfob +/- hint mod 26) usando tanto valores a=0..z=25 como a=1..z=26
   - Beaufort (hint - cfob mod 26 y cfob - hint mod 26)
   - Desplazamiento por los dígitos decimales de cfob (0..9) sobre hint
2. Interacción con el significado 'thispassword' (12 chars):
   - Vigenere/Beaufort de 'ourfirsthintisyourlastcommand' con clave 'thispassword'
   - Vigenere/Beaufort con clave 'thispassword' repetida
3. Evaluación contra oráculos AES (salph_inner y p32_trailing):
   - Cada texto resultante, su hash SHA-256 (hex y raw), y concatenaciones sándwich.
"""

import sys
import hashlib
import binascii
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

CFOB = "cfobfdhgdobdgooiigdocdaoofidh"
HINT = "ourfirsthintisyourlastcommand"
THISPW = "thispassword"

assert len(CFOB) == 29
assert len(HINT) == 29

# Cargar candados
import base64
def load_ct(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", 'rb').read().strip()
    blob = base64.b64decode(raw) if not raw.startswith(b'Salted__') else raw
    return blob[8:16], blob[16:]

salt_salph, ct_salph = load_ct("ct_salphaseion.txt")
salt_p32, ct_p32 = load_ct("ct_p32_trailing.txt")

def evp_kdf(pw: bytes, salt: bytes, md='sha256'):
    dg = hashlib.md5 if md == 'md5' else hashlib.sha256
    d = b''; d_i = b''
    while len(d) < 48:
        h = dg()
        if d_i: h.update(d_i)
        h.update(pw); h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

def test_aes_key(cand: str, desc=""):
    for target_name, salt, ct in [("salph_inner", salt_salph, ct_salph), ("p32_trailing", salt_p32, ct_p32)]:
        for raw_cand in (cand.encode('utf-8'), cand.lower().encode('utf-8'), hashlib.sha256(cand.encode('utf-8')).hexdigest().encode('ascii'), hashlib.sha256(cand.encode('utf-8')).digest()):
            for md in ('sha256', 'md5'):
                k, iv = evp_kdf(raw_cand, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    pt_clean = pt[:-pad]
                    streak = 0; max_s = 0
                    for b in pt_clean:
                        if 32 <= b <= 126 or b in (9, 10, 13):
                            streak += 1
                            if streak > max_s: max_s = streak
                        else: streak = 0
                    if max_s >= 20:
                        print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN {target_name}!!! 🔥🔥🔥")
                        print(f"Desc: {desc}")
                        print(f"Cand: {cand!r}")
                        print(f"Plaintext: {pt_clean!r}")
                        return True
    return False

print("=" * 80)
print("EXPERIMENTO 373 — CRUCE CRIPTOGRÁFICO CFOB (29) <---> HINT (29)")
print("=" * 80)

def to_nums(s, base_a=0):
    return [ord(c) - ord('a') + base_a for c in s]

def to_str(nums, base_a=0):
    return "".join(chr(((n - base_a) % 26) + ord('a')) for n in nums)

n_cfob_0 = to_nums(CFOB, 0)
n_hint_0 = to_nums(HINT, 0)

# 1. Transformaciones de 29 letras
t1 = to_str([(c - h) % 26 for c, h in zip(n_cfob_0, n_hint_0)]) # Vigenere sub
t2 = to_str([(c + h) % 26 for c, h in zip(n_cfob_0, n_hint_0)]) # Vigenere add
t3 = to_str([(h - c) % 26 for c, h in zip(n_cfob_0, n_hint_0)]) # Beaufort

print(f"1. Vigenere (cfob - hint): {t1}")
print(f"2. Vigenere (cfob + hint): {t2}")
print(f"3. Beaufort (hint - cfob): {t3}")

test_aes_key(t1, "Vigenere cfob - hint")
test_aes_key(t2, "Vigenere cfob + hint")
test_aes_key(t3, "Beaufort hint - cfob")

# 2. Desplazamiento por los dígitos de cfob ('a'=1..'i'=9, 'o'=0)
cfob_digits_map = {'a':1, 'b':2, 'c':3, 'd':4, 'e':5, 'f':6, 'g':7, 'h':8, 'i':9, 'o':0}
d_cfob = [cfob_digits_map[c] for c in CFOB]
s_digits = "".join(map(str, d_cfob))
print(f"\ncfob dígitos (29): {s_digits}")

t4 = to_str([(h + d) % 26 for h, d in zip(n_hint_0, d_cfob)]) # Shift +
t5 = to_str([(h - d) % 26 for h, d in zip(n_hint_0, d_cfob)]) # Shift -
print(f"4. Hint + dígitos cfob:  {t4}")
print(f"5. Hint - dígitos cfob:  {t5}")

test_aes_key(t4, "Hint + digitos cfob")
test_aes_key(t5, "Hint - digitos cfob")

# 3. 'thispassword' aplicada como clave Vigenere/Beaufort sobre HINT
key_pw = [ord(c) - ord('a') for c in THISPW]
k_len = len(key_pw)

t6 = to_str([(h - key_pw[i % k_len]) % 26 for i, h in enumerate(n_hint_0)])
t7 = to_str([(h + key_pw[i % k_len]) % 26 for i, h in enumerate(n_hint_0)])
t8 = to_str([(key_pw[i % k_len] - h) % 26 for i, h in enumerate(n_hint_0)])

print(f"\n6. Hint decodificado con clave 'thispassword' (Vigenere sub): {t6}")
print(f"7. Hint codificado con clave 'thispassword' (Vigenere add):   {t7}")
print(f"8. Hint decodificado con clave 'thispassword' (Beaufort):       {t8}")

test_aes_key(t6, "Hint decodificado con thispassword (sub)")
test_aes_key(t7, "Hint con thispassword (add)")
test_aes_key(t8, "Hint con thispassword (beaufort)")

# 4. Inverso: 'thispassword' decodificado con clave HINT
t9 = to_str([(p - n_hint_0[i % 29]) % 26 for i, p in enumerate(key_pw)])
t10 = to_str([(p + n_hint_0[i % 29]) % 26 for i, p in enumerate(key_pw)])
print(f"\n9. 'thispassword' - Hint (sub): {t9}")
print(f"10. 'thispassword' + Hint (add): {t10}")

test_aes_key(t9, "thispassword - Hint")
test_aes_key(t10, "thispassword + Hint")

# 5. Evaluar si alguno de estos textos contiene palabras en inglés
vocab = {"the", "and", "key", "enter", "command", "hint", "first", "last", "seed", "sha", "ciao", "bella", "one", "half", "open", "pass", "door"}
for idx, txt in enumerate([t1, t2, t3, t4, t5, t6, t7, t8, t9, t10], 1):
    found = [w for w in vocab if w in txt]
    if found:
        print(f"  Texto t{idx} contiene palabras: {found}")

# 6. Sándwich estricto: shabef + (t1..t10 / thispassword / hint) + enter + shabef + anstoo
print("\nEvaluando combinaciones de sándwich con derivados de cfob/hint...")
answers = ["ciaobellao", "theone", "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF", "halfandbetterhalf", ""]
enters = ["\n", "\r\n", " ", ""]

count_sand = 0
for base_cand in [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, THISPW, HINT]:
    h_base = hashlib.sha256(base_cand.encode()).hexdigest()
    for ans in answers:
        h_ans = hashlib.sha256(ans.encode()).hexdigest() if ans else ""
        for ent in enters:
            cand1 = h_base + ent + h_ans
            cand2 = base_cand + ent + ans
            cand3 = h_base + ent + ans
            for c in (cand1, cand2, cand3):
                count_sand += 1
                test_aes_key(c, f"Sandwich {base_cand[:8]}+{ans[:8]}")

print(f"Evaluadas {count_sand} variantes de sándwich.")
print("=" * 80)
print("FIN EXPERIMENTO 373")
print("=" * 80)

