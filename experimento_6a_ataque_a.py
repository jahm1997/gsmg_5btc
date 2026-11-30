# -*- coding: utf-8 -*-
"""
Experimento 6A (Ataque A):
1. Prueba de fronteras de byte superior (MSB) y solucionador 2-adico (LSB, Hensel lifting)
   para DBBI (91) y FAED (570) bajo el esquema SalPhaseIon (agda/cfob):
   - Con reemplazo de {b,c,e,g} -> 0 (parcial o por subconjuntos de {2,3,5,7}).
   - Con eliminacion (ASCII 127 = DEL) de subconjuntos de {b,c,e,g} o posiciones primas.
   - En direccion directa e inversa.
   - Dividiendo DBBI en sus 3 letras 'a' ([17, 45, 89] 1-based -> segmentos de 16, 27, 43, 2)
     y en sus 4 letras 'd' o 5 letras 'i'.
2. Prueba de decodificacion decimal por bloques (2 y 3 digitos ASCII decimal/octal/hex)
   donde 'g' (en faed) o 'b'/'e' (en dbbi) representan '0'.
"""
import base64
import binascii
import hashlib
import math
import re
from itertools import combinations, product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_bytes_to_key(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    for mode, pwb in [
        ("ascii", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if pr >= 0.72:
                    print(f"[!!! AES HIT !!!] {bname} | {label} ({mode}): {s[:60]} -> {body[:90]}")
                    hits += 1

def check_int_to_ascii(val: int, label: str):
    if val <= 0:
        return
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    raw = binascii.a2b_hex(hx)
    pr = sum(32 <= b < 127 for b in raw) / max(1, len(raw))
    alnum = sum(chr(b).isalnum() for b in raw) / max(1, len(raw))
    if pr >= 0.75 or (len(raw) >= 4 and alnum >= 0.80):
        print(f"  [READABLE INT->HEX] {label} (len={len(raw)}B, pr={pr:.2f}): {raw}")
        s_txt = raw.decode("latin1")
        test_pw(s_txt, label)
        test_pw(s_txt.lower(), label + "_low")

print("=== 1. SUBCONJUNTOS DE PRIMOS {2,3,5,7} ({b,c,e,g}) ZEROED-OUT (A '0') O ELIMINADOS (DEL) ===")
# Hay 16 subconjuntos de {'b','c','e','g'}. Para cada letra en {'b','c','e','g'}, puede:
# (0) quedarse con su digito (2,3,5,7), (1) volverse '0', o (2) eliminarse (DEL)!
# Eso da 3^4 = 81 combinaciones exactas sobre cualquier bloque!
prime_letters = ['b', 'c', 'e', 'g']
base_map = {ch: str(i+1) for i, ch in enumerate("abcdefghi")}

for blk_name, blk_str in [
    ("dbbi_fwd", DBBI),
    ("dbbi_rev", DBBI[::-1]),
    ("faed_fwd", FAED),
    ("faed_rev", FAED[::-1]),
    ("dbbi_faed", DBBI + FAED),
    ("faed_dbbi", FAED + DBBI),
]:
    for actions in product(["keep", "zero", "del"], repeat=4):
        trans = dict(base_map)
        for p_ch, act in zip(prime_letters, actions):
            if act == "zero":
                trans[p_ch] = "0"
            elif act == "del":
                trans[p_ch] = ""
        d_str = "".join(trans[ch] for ch in blk_str)
        if not d_str or set(d_str) == {"0"}:
            continue
        lbl = f"{blk_name}_{''.join(a[0] for a in actions)}"
        # Probar la cadena de digitos directamente como password o ingrediente
        test_pw(d_str, lbl)
        # Probar conversion int -> hex -> ASCII (base 10, base 9, base 8, base 6, base 5)
        for base in (10, 9, 8, 6, 5):
            if all(int(ch) < base for ch in d_str):
                check_int_to_ascii(int(d_str, base), f"{lbl}_b{base}")

print("\n=== 2. SEGMENTACION DE DBBI POR SUS LETRAS ESCASAS ('a'=3 veces, 'd'=4 veces, 'i'=5 veces) ===")
# En DBBI:
# 'a' aparece 3 veces -> divide en 4 segmentos (longitudes 16, 27, 43, 2)
# 'd' aparece 4 veces -> divide en segmentos
# 'i' aparece 5 veces -> divide en segmentos
for sep_ch in ['a', 'd', 'i', 'c', 'h']:
    parts = [p for p in DBBI.split(sep_ch) if p]
    print(f"Split DBBI por '{sep_ch}' ({DBBI.count(sep_ch)} ocurrencias) -> {len(parts)} partes de longitudes {[len(p) for p in parts]}")
    for idx_p, part in enumerate(parts):
        for actions in product(["keep", "zero", "del"], repeat=4):
            trans = dict(base_map)
            for p_ch, act in zip(prime_letters, actions):
                if act == "zero": trans[p_ch] = "0"
                elif act == "del": trans[p_ch] = ""
            d_str = "".join(trans[ch] for ch in part)
            if d_str and set(d_str) != {"0"}:
                check_int_to_ascii(int(d_str, 10), f"seg_{sep_ch}{idx_p}_{''.join(a[0] for a in actions)}")

print("\n=== 3. SOLUCIONADOR 2-ADICO (HENSEL LIFTING DERECHA A IZQUIERDA) SOBRE DBBI Y FAED ===")
# En cualquier entero decimal N cuyo hex-decode sea texto ASCII en 'a'..'z' (o '0'..'9', 'A'..'Z'):
# Como 10^8 es multiplo de 256, los ultimos 8 digitos decimales determinan EXACTAMENTE el ultimo byte (N mod 256);
# los ultimos 16 digitos determinan los ultimos 2 bytes (N mod 65536), etc.!
# Si en DBBI o FAED algunos digitos primos {b,c,e,g} (2,3,5,7) fueron originalmente '0',
# busquemos de derecha a izquierda (de 8 en 8 digitos) que asignaciones {keep vs zero} producen bytes ASCII validos ('a'..'z')!
def solve_2adic_rtl(sym_str: str, allowed_zero_syms: set, name: str, max_bytes: int = 8):
    n = len(sym_str)
    # Trabajamos con los ultimos 8 * max_bytes caracteres
    # Estado en el paso k (k = 1..max_bytes): tupla de los ultimos 8*k digitos (como entero y como string)
    # que produce k bytes finales todos en 'a'..'z' (97..122)
    valid_ascii = set(range(ord('a'), ord('z') + 1))
    states = [(0, "")] # (valor_acumulado, sufijo_digitos)
    for step in range(1, max_bytes + 1):
        start_idx = n - 8 * step
        end_idx = n - 8 * (step - 1)
        if start_idx < 0:
            break
        chunk = sym_str[start_idx:end_idx] # 8 simbolos
        # Generar las 2^(#allowed) variantes de este bloque de 8 simbolos
        choices_per_pos = []
        for ch in chunk:
            d = str(ord(ch) - ord('a') + 1)
            if ch in allowed_zero_syms:
                choices_per_pos.append([d, "0"])
            else:
                choices_per_pos.append([d])
        chunk_variants = ["".join(p) for p in product(*choices_per_pos)]
        next_states = []
        mod_curr = 1 << (8 * step)
        shift_prev = 8 * (step - 1)
        mul_dec = 10 ** (8 * (step - 1))
        for prev_val, prev_str in states:
            for cv in chunk_variants:
                new_val = int(cv) * mul_dec + prev_val
                # El byte 'step'-esimo desde el final es (new_val >> shift_prev) & 0xFF
                byte_val = (new_val >> shift_prev) & 0xFF
                if byte_val in valid_ascii:
                    next_states.append((new_val, cv + prev_str))
        states = next_states
        print(f"  [{name} | zero={''.join(sorted(allowed_zero_syms))}] Paso {step} ({8*step} digitos finales -> {step} letras 'a-z'): {len(states)} ramas vivas")
        if not states or len(states) > 25000:
            break
    # Mostrar ejemplos de sufijos de texto recuperados en el ultimo paso alcanzado
    if states:
        print(f"    Ejemplos de sufijos ASCII recuperados para {name}:")
        seen_tails = set()
        for val, d_s in states[:30]:
            # extraer los ultimos `step` bytes
            b_tail = bytes((val >> (8 * k)) & 0xFF for k in range(step - 1, -1, -1))
            if b_tail not in seen_tails:
                seen_tails.add(b_tail)
                if len(seen_tails) <= 8:
                    print(f"      sufijo ASCII: {b_tail.decode('ascii')} (digitos: ...{d_s[-16:]})")

solve_2adic_rtl(DBBI, {'b', 'e'}, "DBBI_be", max_bytes=6)
solve_2adic_rtl(DBBI, {'b', 'c', 'e', 'g'}, "DBBI_bceg", max_bytes=4)
solve_2adic_rtl(FAED, {'g'}, "FAED_g", max_bytes=7)
solve_2adic_rtl(FAED, {'e', 'g'}, "FAED_eg", max_bytes=5)

print(f"\nTotal candidatos AES probados en Experimento 6A: {len(tested)} | Hits AES: {hits}")

