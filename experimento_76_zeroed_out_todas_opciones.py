# -*- coding: utf-8 -*-
"""
Experimento 76: Todas las opciones de 'Zeroed out', 'Array indexed',
posiciones primas vs valores primos, DEL (ASCII 127), y el patron 101010 / 42.
"""
import base64
import binascii
import hashlib
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
FAED = (
    "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaiheha"
    "hbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaiceb"
    "gbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibgggh"
    "hfbcgifdehedfdagicdbhicgaiedaeh"
    "ahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhahe"
    "agegecafehgcfggggcagfhhghbaihidiehhfdeggdgcih"
    "gggggh"
    "adahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhi"
    "eeeieeeci"
    "fdgdahdiggfhegfiaffigg"
    "bcbceh"
    "ceabfbed"
    "biibfbfdedee"
    "hgigfaaigg"
    "agbeiichiedifbehgbccahh"
    "biibibbib"
    "dcbaha"
    "idhfahiihic"
)
FULL_661 = DBBI + FAED

def is_prime(n):
    if n < 2: return False
    for k in range(2, int(n**0.5) + 1):
        if n % k == 0: return False
    return True

PRIMES_UP_TO_661 = [i for i in range(1, 662) if is_prime(i)]
PRIME_SET_661 = set(PRIMES_UP_TO_661)

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_str = set()
tested_bytes = set()
hits = 0

def test_raw_bytes(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested_bytes: return
    tested_bytes.add(pwb)
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.70:
                    print(f"[¡BINGO!] {bname} | {kdf_name} | {label} -> {body[:100]}")
                    hits += 1

def test_pw(s: str, label: str):
    if not s or s in tested_str: return
    tested_str.add(s)
    b = s.encode("utf-8")
    h1_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
    test_raw_bytes(b, f"{label}:raw")
    test_raw_bytes(h1_hex, f"{label}:sha256_hex")
    test_raw_bytes(h1_raw, f"{label}:sha256_raw")
    test_raw_bytes(h2_hex, f"{label}:sha256x2_hex")

def try_int_hex_decode(num_str: str, label: str):
    if not num_str or set(num_str) == {"0"}: return
    try:
        val = int(num_str)
        hx = hex(val)[2:]
        if len(hx) % 2 == 1: hx = "0" + hx
        raw_b = bytes.fromhex(hx)
        pr = sum(32 <= x < 127 for x in raw_b) / max(1, len(raw_b))
        if pr >= 0.70:
            print(f"  [INT->HEX TEXT FOUND!] {label}: {raw_b}")
            test_pw(raw_b.decode("latin1"), f"{label}_decoded")
        test_raw_bytes(raw_b, f"{label}_inthex_raw")
        test_pw(hx, f"{label}_inthex_str")
    except Exception:
        pass

print("=== 1. EXTRACCION DE CARACTERES EN POSICIONES PRIMAS (1-BASED Y 0-BASED) ===")
# En DBBI, FAED y FULL_661
for name, s in [("dbbi", DBBI), ("faed", FAED), ("full661", FULL_661)]:
    # 1-based primes
    p_chars_1b = "".join(s[i-1] for i in range(1, len(s)+1) if is_prime(i))
    # 0-based primes
    p_chars_0b = "".join(s[i] for i in range(len(s)) if is_prime(i))
    # Non-primes (composites)
    np_chars_1b = "".join(s[i-1] for i in range(1, len(s)+1) if not is_prime(i))
    np_chars_0b = "".join(s[i] for i in range(len(s)) if not is_prime(i))
    
    print(f"  {name} len={len(s)} -> primes_1b: {len(p_chars_1b)} chars, primes_0b: {len(p_chars_0b)} chars")
    test_pw(p_chars_1b, f"{name}_primes_1b")
    test_pw(p_chars_0b, f"{name}_primes_0b")
    test_pw(np_chars_1b, f"{name}_nonprimes_1b")
    test_pw(np_chars_0b, f"{name}_nonprimes_0b")
    
    # Probar conversion int -> hex -> ASCII mapeando a..i -> 1..9
    d_p1 = p_chars_1b.translate(str.maketrans("abcdefghi", "123456789"))
    try_int_hex_decode(d_p1, f"{name}_primes_1b")
    d_p0 = p_chars_0b.translate(str.maketrans("abcdefghi", "123456789"))
    try_int_hex_decode(d_p0, f"{name}_primes_0b")

print("\n=== 2. 'ZEROED OUT' SEGUN POSICIONES PRIMAS Y/O VALORES PRIMOS ===")
# Opcion A: En posiciones primas, cambiar a '0'
# Opcion B: Si el valor es primo {b,c,e,g} Y esta en posicion prima, cambiar a '0'
# Opcion C: Si esta en posicion prima, mantener el valor; si no, cambiar a '0'
# Opcion D: Eliminar (DEL / ASCII 127) las posiciones primas o no primas
for name, s in [("dbbi", DBBI), ("faed", FAED), ("full661", FULL_661)]:
    # A: Posiciones primas -> '0'
    s_a = "".join("0" if is_prime(i+1) else str(ord(c)-ord('a')+1) for i, c in enumerate(s))
    try_int_hex_decode(s_a, f"{name}_zero_at_prime_pos")
    test_pw(s_a, f"{name}_zero_at_prime_pos")
    
    # B: Solo primos {b,c,e,g} en posiciones primas -> '0'
    s_b = "".join("0" if (is_prime(i+1) and c in "bceg") else str(ord(c)-ord('a')+1) for i, c in enumerate(s))
    try_int_hex_decode(s_b, f"{name}_zero_prime_val_at_prime_pos")
    test_pw(s_b, f"{name}_zero_prime_val_at_prime_pos")

    # C: Solo primos {b,c,e,g} en posiciones NO primas -> '0'
    s_c = "".join("0" if (not is_prime(i+1) and c in "bceg") else str(ord(c)-ord('a')+1) for i, c in enumerate(s))
    try_int_hex_decode(s_c, f"{name}_zero_prime_val_at_nonprime_pos")
    test_pw(s_c, f"{name}_zero_prime_val_at_nonprime_pos")

    # D: Posiciones no primas -> '0' (dejar solo posiciones primas como digitos)
    s_d = "".join(str(ord(c)-ord('a')+1) if is_prime(i+1) else "0" for i, c in enumerate(s))
    try_int_hex_decode(s_d, f"{name}_zero_at_nonprime_pos")
    test_pw(s_d, f"{name}_zero_at_nonprime_pos")

print("\n=== 3. 'ZEROED OUT' SEGUN EL PATRON 101010 (42 / FEFEFE) ===")
# Patron 101010 aplicado periodicamente (longitud 6)
pat = "101010"
for name, s in [("dbbi", DBBI), ("faed", FAED)]:
    # Si pat[i % 6] == '0' -> '0', else digito
    s_p0 = "".join(str(ord(c)-ord('a')+1) if pat[i % 6] == '1' else "0" for i, c in enumerate(s))
    try_int_hex_decode(s_p0, f"{name}_pat101010_zeros")
    test_pw(s_p0, f"{name}_pat101010_zeros")
    # Inverso
    s_p1 = "".join("0" if pat[i % 6] == '1' else str(ord(c)-ord('a')+1) for i, c in enumerate(s))
    try_int_hex_decode(s_p1, f"{name}_pat101010_invzeros")
    test_pw(s_p1, f"{name}_pat101010_invzeros")

print("\n=== 4. LA PISTA '{1},{4},{21}' Y ASCII 127 (DEL) ===")
# 'another door might be found on {1},{4},{21}'
# Posiciones 1, 4, 21 (1-based -> indices 0, 3, 20)
# En DBBI:
print(f"DBBI[1]={DBBI[0]}, DBBI[4]={DBBI[3]}, DBBI[21]={DBBI[20]} -> '{DBBI[0]}{DBBI[3]}{DBBI[20]}'")
# Borrando 1, 4, 21:
dbbi_del_1421 = "".join(c for i, c in enumerate(DBBI) if (i+1) not in {1, 4, 21})
test_pw(dbbi_del_1421, "dbbi_del_1421")
d_del = dbbi_del_1421.translate(str.maketrans("abcdefghi", "123456789"))
try_int_hex_decode(d_del, "dbbi_del_1421")

# Y borrando periodicamente o cada 21 caracteres:
for step in [21, 14, 7]:
    del_step = "".join(c for i, c in enumerate(DBBI) if (i+1) % step != 0)
    test_pw(del_step, f"dbbi_del_mod{step}")

print("\n=== 5. INTEGRACION DIRECTA EN LA RECETA FINAL (YBP + MSL + LW + YY) CON LOS NUEVOS CANDIDATOS ===")
YBP_OPTS = [
    "yellowblueprimes", "BBBYBBBYBBY", "bbbybbbybby", "11101110110", "0x776", "776",
    "".join(DBBI[i-1] for i in range(1, len(DBBI)+1) if is_prime(i)), # dbbi primes
]
MSL_OPTS = ["matrixsumlist", "6108766549978798108108736759668", "610876654997879", "8108108736759668"]
LW_OPTS = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
YY_OPTS = [
    "yinyang", "yingyang", "42", "101010", "104", "fefefe",
    "".join(FAED[i-1] for i in range(1, len(FAED)+1) if is_prime(i)), # faed primes
    "".join(FAED[i-1] for i in range(1, len(FAED)+1) if not is_prime(i)), # faed composites
]

for ybp, msl, lw, yy in product(YBP_OPTS, MSL_OPTS, LW_OPTS, YY_OPTS):
    for sep in ("", " "):
        test_pw(sep.join([ybp, msl, lw, yy]), "cosmic_prime_pos")

print(f"\nFinal Experimento 76: Total strings={len(tested_str)} | Total bytes={len(tested_bytes)} ({len(tested_bytes)*8} AES) | Hits={hits}")

