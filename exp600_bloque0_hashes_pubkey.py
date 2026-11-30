"""
exp600_bloque0_hashes_pubkey.py
PRUEBA BLOQUE 0 (Parte 2) - Huella real del Bloque Genesis de Bitcoin:
Block Hash, Merkle Root, Coinbase Pubkey, Direccion 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa,
Timestamp, Nonce y Header 80B dentro de ct_salphaseion.txt, ct_p32_trailing.txt y ct_cosmic.txt.
"""

import os
import sys
import struct
import hashlib
import base64
import time

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

import gsmg_oracle
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# ==============================================================================
# 0. UTILIDADES BASE58CHECK Y CRIPTOGRAFICAS
# ==============================================================================
B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

def base58check_encode(version: int, payload: bytes) -> str:
    data = bytes([version]) + payload
    checksum = hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
    raw = data + checksum
    num = int.from_bytes(raw, "big")
    chars = []
    while num > 0:
        num, rem = divmod(num, 58)
        chars.append(B58_ALPHABET[rem])
    leading_zeros = len(raw) - len(raw.lstrip(b"\x00"))
    return ("1" * leading_zeros) + "".join(reversed(chars))

def double_sha256(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def load_ct(filename: str) -> bytes:
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))

def decrypt_with_key_iv(ct_enc: bytes, key: bytes, iv: bytes):
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)
    return pt_nopad, pt_unpadded

def evaluate_pt(pt_nopad: bytes, pt_unpadded):
    """Evalua un plaintext usando las mismas reglas del oraculo + metricas de ablacion."""
    hit = None
    # 1. secp256k1
    if pt_unpadded and len(pt_unpadded) >= 32:
        for off in range(len(pt_unpadded) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(pt_unpadded[off:off+32])
            if ok:
                hit = {"tipo": "SECP256K1_HIT", "wallet": w, "modo": "unpadded", "offset": off, "pt": pt_unpadded}
                break
    elif pt_nopad and len(pt_nopad) >= 32:
        offs = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for off in set(offs):
            ok, w = gsmg_oracle.check_secp256k1_privkey(pt_nopad[off:off+32])
            if ok:
                hit = {"tipo": "SECP256K1_HIT", "wallet": w, "modo": "nopad", "offset": off, "pt": pt_nopad}
                break

    r_unp = gsmg_oracle.racha_imprimible(pt_unpadded) if pt_unpadded is not None else 0
    r_nop = gsmg_oracle.racha_imprimible(pt_nopad)
    best_racha = max(r_unp, r_nop)

    if hit is None and best_racha >= 24:
        hit = {
            "tipo": "ASCII_TEXT",
            "racha": best_racha,
            "modo": "unpadded" if r_unp >= 24 else "nopad",
            "pt": pt_unpadded if r_unp >= 24 else pt_nopad,
        }
    return hit, best_racha, (pt_unpadded is not None)

# ==============================================================================
# 1. CONTROLES POSITIVOS OBLIGATORIOS
# ==============================================================================
print("=" * 78)
print("1. CONTROLES POSITIVOS OBLIGATORIOS")
print("=" * 78)

ct_p2 = load_ct("ct_phase2.txt")
pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2)
print(f"[CTRL-1] ct_phase2.txt (causality): {res_p2['tipo']} racha={res_p2['racha']} | sample={res_p2['pt'][:60]!r}")
assert res_p2 and res_p2["tipo"] == "ASCII_TEXT"

ct_p32 = load_ct("ct_phase32.txt")
pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode()
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32)
print(f"[CTRL-2] ct_phase32.txt (phase32):  {res_p32['tipo']} racha={res_p32['racha']} | sample={res_p32['pt'][:60]!r}")
assert res_p32 and res_p32["tipo"] == "ASCII_TEXT"

# Verificacion criptografica del Bloque Genesis (Bloque 0)
GENESIS_PUBKEY_HEX = "04678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5f"
GENESIS_ADDR_EXP = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
GENESIS_MERKLE_HEX = "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"
GENESIS_HASH_HEX = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"

pub_bytes = bytes.fromhex(GENESIS_PUBKEY_HEX)
assert len(pub_bytes) == 65 and pub_bytes[0] == 0x04
h160_uncomp = gsmg_oracle.pubkey_to_hash160(pub_bytes)
addr_uncomp = base58check_encode(0x00, h160_uncomp)
print(f"[CTRL-3] Genesis Pubkey -> Hash160={h160_uncomp.hex()} -> Addr={addr_uncomp}")
assert addr_uncomp == GENESIS_ADDR_EXP

# Comprimida (paridad de Y)
x_bytes = pub_bytes[1:33]
y_int = int.from_bytes(pub_bytes[33:65], "big")
comp_prefix = b"\x02" if (y_int % 2 == 0) else b"\x03"
pub_comp_bytes = comp_prefix + x_bytes
print(f"[CTRL-4] Genesis Pubkey Comprimida (Y%2={y_int%2}): {pub_comp_bytes.hex()}")

# Verificacion Header 80B del Bloque 0
merkle_le = bytes.fromhex(GENESIS_MERKLE_HEX)[::-1]
header_80 = struct.pack("<I32s32sIII", 1, b"\x00" * 32, merkle_le, 1231006505, 0x1d00ffff, 2083236893)
assert len(header_80) == 80
calc_hash_hex = double_sha256(header_80)[::-1].hex()
print(f"[CTRL-5] Genesis Header 80B double-SHA256 (BE): {calc_hash_hex}")
assert calc_hash_hex == GENESIS_HASH_HEX

# Control positivo sintetico Multi-KDF (-pbkdf2 y -K/-iv directo)
syn_key = bytes.fromhex(GENESIS_HASH_HEX)
syn_iv = b"\x11" * 16
syn_salt = b"\x22" * 8
syn_plain = b"SYNTHETIC_GENESIS_BLOCK_0_CONTROL_OK_1234567890"
pad_len = 16 - (len(syn_plain) % 16)
syn_padded = syn_plain + bytes([pad_len]) * pad_len

# PBKDF2
dk = hashlib.pbkdf2_hmac("sha256", b"genesis_test_pw", syn_salt, 10000, dklen=48)
enc_pbkdf2 = Cipher(algorithms.AES(dk[:32]), modes.CBC(dk[32:48]), backend=default_backend()).encryptor().update(syn_padded)
pt_np, pt_up = decrypt_with_key_iv(enc_pbkdf2, dk[:32], dk[32:48])
assert pt_up == syn_plain

# -K/-iv directo
enc_kiv = Cipher(algorithms.AES(syn_key), modes.CBC(syn_iv), backend=default_backend()).encryptor().update(syn_padded)
pt_np2, pt_up2 = decrypt_with_key_iv(enc_kiv, syn_key, syn_iv)
assert pt_up2 == syn_plain
print("[CTRL-6] Control positivo sintetico PBKDF2-SHA256-10000 y -K/-iv directo: EXITOSO")

# ==============================================================================
# 2. GENERACION DE FAMILIAS VIRGENES DEL BLOQUE 0 + CRUCES SHABEF
# ==============================================================================
candidates = {}  # bytes -> label

def add_cand(val: bytes, label: str):
    if val and val not in candidates:
        candidates[val] = label

def add_text_variants(s: str, label: str, include_upper: bool = True):
    add_cand(s.encode(), label)
    add_cand((s + "\n").encode(), f"{label}+LF")
    if include_upper:
        su = s.upper()
        if su != s:
            add_cand(su.encode(), f"{label}_UPPER")
            add_cand((su + "\n").encode(), f"{label}_UPPER+LF")

# Piezas base del Bloque 0
bh_no10 = GENESIS_HASH_HEX[10:]  # 54 hex
bh_le_hex = bytes.fromhex(GENESIS_HASH_HEX)[::-1].hex()
mr_le_hex = merkle_le.hex()
pk_no04 = GENESIS_PUBKEY_HEX[2:]
pk_comp_true = pub_comp_bytes.hex()
pk_comp_02 = "02" + x_bytes.hex()
pk_x_hex = x_bytes.hex()
hdr_hex = header_80.hex()

base_hex_pieces = [
    ("BlockHash", GENESIS_HASH_HEX),
    ("BlockHash_LE", bh_le_hex),
    ("BlockHash_no10zeros", bh_no10),
    ("MerkleRoot", GENESIS_MERKLE_HEX),
    ("MerkleRoot_LE", mr_le_hex),
    ("Pubkey_130", GENESIS_PUBKEY_HEX),
    ("Pubkey_no04_128", pk_no04),
    ("Pubkey_comp03_66", pk_comp_true),
    ("Pubkey_comp02_66", pk_comp_02),
    ("Pubkey_X_64", pk_x_hex),
    ("Header80_hex", hdr_hex),
]

for lbl, hx in base_hex_pieces:
    add_text_variants(hx, lbl, include_upper=True)
    add_text_variants("0x" + hx, f"{lbl}_0x", include_upper=True)

# Crudos (bytes)
add_cand(bytes.fromhex(GENESIS_HASH_HEX), "BlockHash_32B_raw")
add_cand(bytes.fromhex(bh_le_hex), "BlockHash_LE_32B_raw")
add_cand(bytes.fromhex(bh_no10), "BlockHash_no10zeros_27B_raw")
add_cand(bytes.fromhex(GENESIS_MERKLE_HEX), "MerkleRoot_32B_raw")
add_cand(merkle_le, "MerkleRoot_LE_32B_raw")
add_cand(pub_bytes, "Pubkey_65B_raw")
add_cand(pub_bytes[1:], "Pubkey_64B_raw")
add_cand(pub_comp_bytes, "Pubkey_comp03_33B_raw")
add_cand(bytes.fromhex(pk_comp_02), "Pubkey_comp02_33B_raw")
add_cand(x_bytes, "Pubkey_X_32B_raw")
add_cand(header_80, "Header80_raw")

# Direccion, timestamp, nonce, bits
scalar_pieces = [
    ("GenesisAddr", GENESIS_ADDR_EXP),
    ("Timestamp", "1231006505"),
    ("Nonce", "2083236893"),
    ("Bits_hex", "1d00ffff"),
    ("Bits_0x", "0x1d00ffff"),
    ("Bits_dec", str(0x1d00ffff)),
    ("Time_Nonce", "1231006505:2083236893"),
    ("Time_Nonce_sp", "1231006505 2083236893"),
]
for lbl, s in scalar_pieces:
    add_text_variants(s, lbl, include_upper=(lbl == "GenesisAddr" or "hex" in lbl))

# SHA256 y doble SHA256 de cada pieza sola del Bloque 0
solo_snapshot = list(candidates.items())
for val, lbl in solo_snapshot:
    h1 = hashlib.sha256(val).hexdigest()
    h2 = double_sha256(val).hex()
    add_cand(h1.encode(), f"sha256({lbl})")
    add_cand((h1 + "\n").encode(), f"sha256({lbl})+LF")
    add_cand(hashlib.sha256(val).digest(), f"sha256_raw({lbl})")
    add_cand(h2.encode(), f"dsha256({lbl})")
    add_cand(double_sha256(val), f"dsha256_raw({lbl})")

# Cruces dentro de salph_inner (shabef)
shabef_tokens = [
    ("ourfirsthint", "ourfirsthintisyourlastcommand"),
    ("anstoo", "anstoo"),
    ("ciaobellao", "ciaobellao"),
    ("theone", "theone"),
    ("salvation", "salvation"),
    ("theflower", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
    ("causality", "causality"),
    ("matrixsumlist", "matrixsumlist"),
    ("phase32_jacque", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ("theseed", "theseedisplanted"),
]

b0_cross_pieces = [
    ("BlockHash", GENESIS_HASH_HEX),
    ("BlockHash_LE", bh_le_hex),
    ("BlockHash_no10", bh_no10),
    ("MerkleRoot", GENESIS_MERKLE_HEX),
    ("MerkleRoot_LE", mr_le_hex),
    ("Pubkey_130", GENESIS_PUBKEY_HEX),
    ("Pubkey_comp03", pk_comp_true),
    ("Pubkey_comp02", pk_comp_02),
    ("Pubkey_X", pk_x_hex),
    ("GenesisAddr", GENESIS_ADDR_EXP),
    ("Timestamp", "1231006505"),
    ("Nonce", "2083236893"),
]

seps = [("", "none"), ("\n", "LF"), (" ", "SP")]

for t_lbl, t_str in shabef_tokens:
    t_sha = hashlib.sha256(t_str.encode()).hexdigest()
    for b_lbl, b_str in b0_cross_pieces:
        b_sha = hashlib.sha256(b_str.encode()).hexdigest()
        for sep, sep_lbl in seps:
            # Directos ambos ordenes
            c1 = (t_str + sep + b_str).encode()
            c2 = (b_str + sep + t_str).encode()
            add_cand(c1, f"{t_lbl}+{sep_lbl}+{b_lbl}")
            add_cand(c2, f"{b_lbl}+{sep_lbl}+{t_lbl}")
            # sha256 externo
            add_cand(hashlib.sha256(c1).hexdigest().encode(), f"sha256({t_lbl}+{sep_lbl}+{b_lbl})")
            add_cand(hashlib.sha256(c2).hexdigest().encode(), f"sha256({b_lbl}+{sep_lbl}+{t_lbl})")
            # shabef (sha256 antes de concatenar) ambos ordenes + sha256 externo
            s1 = (t_sha + sep + b_sha).encode()
            s2 = (b_sha + sep + t_sha).encode()
            add_cand(s1, f"shabef({t_lbl})+{sep_lbl}+shabef({b_lbl})")
            add_cand(s2, f"shabef({b_lbl})+{sep_lbl}+shabef({t_lbl})")
            add_cand(hashlib.sha256(s1).hexdigest().encode(), f"sha256(shabef({t_lbl})+{sep_lbl}+shabef({b_lbl}))")
            add_cand(hashlib.sha256(s2).hexdigest().encode(), f"sha256(shabef({b_lbl})+{sep_lbl}+shabef({t_lbl}))")

# Sandwiches clave: (ourfirsthintisyourlastcommand, anstoo) y (ourfirsthintisyourlastcommand, ciaobellao)
sandwiches = [
    ("ourfirsthint", "ourfirsthintisyourlastcommand", "anstoo", "anstoo"),
    ("ourfirsthint", "ourfirsthintisyourlastcommand", "ciaobellao", "ciaobellao"),
]
for l1, s1, l2, s2 in sandwiches:
    h1 = hashlib.sha256(s1.encode()).hexdigest()
    h2 = hashlib.sha256(s2.encode()).hexdigest()
    for b_lbl, b_str in b0_cross_pieces:
        hb = hashlib.sha256(b_str.encode()).hexdigest()
        for sep, sep_lbl in seps:
            raw_sw = (s1 + sep + b_str + sep + s2).encode()
            sha_sw = (h1 + sep + hb + sep + h2).encode()
            add_cand(raw_sw, f"sw({l1},{b_lbl},{l2},{sep_lbl})")
            add_cand(hashlib.sha256(raw_sw).hexdigest().encode(), f"sha256(sw({l1},{b_lbl},{l2},{sep_lbl}))")
            add_cand(sha_sw, f"shabef_sw({l1},{b_lbl},{l2},{sep_lbl})")
            add_cand(hashlib.sha256(sha_sw).hexdigest().encode(), f"sha256(shabef_sw({l1},{b_lbl},{l2},{sep_lbl}))")

print(f"\nTotal de candidatos unicos generados: {len(candidates)}")

# ==============================================================================
# 3. EVALUACION MULTI-KDF EN LOS 3 CIPHERTEXTS OBJETIVO
# ==============================================================================
targets = [
    ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
    ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
    ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
]

# Precomputar candidatos 32B para -K/-iv directo
kiv_candidates = []
for val, lbl in candidates.items():
    if len(val) == 32:
        kiv_candidates.append((val, lbl))
    elif len(val) == 64:
        try:
            b32 = bytes.fromhex(val.decode("ascii"))
            if len(b32) == 32:
                kiv_candidates.append((b32, f"hex2bytes({lbl})"))
        except Exception:
            pass
# Deduplicar kiv_candidates por bytes
kiv_dedup = {}
for b32, lbl in kiv_candidates:
    if b32 not in kiv_dedup:
        kiv_dedup[b32] = lbl
print(f"Candidatos de 32B unicos para -K/-iv directo: {len(kiv_dedup)}")

t0 = time.time()
total_aes_ops = 0
rachas_12_plus = []
hits_encontrados = []
stats_table = []

for t_name, ct_raw in targets:
    assert ct_raw.startswith(b"Salted__")
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]

    # 3A. EVP_sha256 & EVP_md5
    for md in ("sha256", "md5"):
        n_eval = 0
        n_pad = 0
        max_r = 0
        for pw, lbl in candidates.items():
            n_eval += 1
            total_aes_ops += 1
            key, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
            pt_np, pt_up = decrypt_with_key_iv(ct_enc, key, iv)
            hit, racha, is_pad = evaluate_pt(pt_np, pt_up)
            if is_pad:
                n_pad += 1
            if racha > max_r:
                max_r = racha
            if racha >= 12:
                rachas_12_plus.append((t_name, f"EVP_{md}", lbl, racha, pt_np[:48]))
            if hit:
                hits_encontrados.append((t_name, f"EVP_{md}", lbl, hit))
        stats_table.append((t_name, f"EVP_{md}", n_eval, n_pad, max_r))

    # 3B. PBKDF2_SHA256_10000
    n_eval = 0
    n_pad = 0
    max_r = 0
    for pw, lbl in candidates.items():
        n_eval += 1
        total_aes_ops += 1
        dk = hashlib.pbkdf2_hmac("sha256", pw, salt, 10000, dklen=48)
        pt_np, pt_up = decrypt_with_key_iv(ct_enc, dk[:32], dk[32:48])
        hit, racha, is_pad = evaluate_pt(pt_np, pt_up)
        if is_pad:
            n_pad += 1
        if racha > max_r:
            max_r = racha
        if racha >= 12:
            rachas_12_plus.append((t_name, "PBKDF2_10000", lbl, racha, pt_np[:48]))
        if hit:
            hits_encontrados.append((t_name, "PBKDF2_10000", lbl, hit))
    stats_table.append((t_name, "PBKDF2_10000", n_eval, n_pad, max_r))

    # 3C. -K/-iv directo (IV=0*16 y IV=salt+0*8)
    n_eval = 0
    n_pad = 0
    max_r = 0
    ivs = [("iv0", b"\x00" * 16), ("iv_salt0", salt + b"\x00" * 8)]
    for k32, lbl in kiv_dedup.items():
        for iv_lbl, iv16 in ivs:
            n_eval += 1
            total_aes_ops += 1
            pt_np, pt_up = decrypt_with_key_iv(ct_enc, k32, iv16)
            hit, racha, is_pad = evaluate_pt(pt_np, pt_up)
            if is_pad:
                n_pad += 1
            if racha > max_r:
                max_r = racha
            if racha >= 12:
                rachas_12_plus.append((t_name, f"K_IV_{iv_lbl}", lbl, racha, pt_np[:48]))
            if hit:
                hits_encontrados.append((t_name, f"K_IV_{iv_lbl}", lbl, hit))
    stats_table.append((t_name, "K_IV_direct", n_eval, n_pad, max_r))

elapsed = time.time() - t0

# ==============================================================================
# 4. REPORTE COMPLETO Y ABLACION
# ==============================================================================
print("\n" + "=" * 78)
print("2. TABLA DE RESULTADOS Y ABLACION ESTADISTICA")
print("=" * 78)
print(f"{'Target':<20} | {'KDF':<14} | {'Evals':>7} | {'PKCS7_OK':>8} | {'Exp(N/255)':>10} | {'MaxRacha':>8}")
print("-" * 78)
total_evals_check = 0
total_pads = 0
for t_name, kdf, n_eval, n_pad, max_r in stats_table:
    exp_pad = n_eval / 255.0
    total_evals_check += n_eval
    total_pads += n_pad
    print(f"{t_name:<20} | {kdf:<14} | {n_eval:>7} | {n_pad:>8} | {exp_pad:>10.2f} | {max_r:>8}")

print("-" * 78)
print(f"TOTAL OPERACIONES AES: {total_aes_ops} | TOTAL PKCS7_OK: {total_pads} (esperado aleatorio: {total_aes_ops/255.0:.2f}) | Tiempo: {elapsed:.2f}s")

print("\n" + "=" * 78)
print("3. HITS CRIPTOGRAFICOS / TEXTO >= 24")
print("=" * 78)
if hits_encontrados:
    for h in hits_encontrados:
        print("HIT:", h)
else:
    print("0 hits reales (SECP256K1_HIT o ASCII_TEXT >= 24).")

print("\n" + "=" * 78)
print("4. RACHAS IMPRIMIBLES >= 12")
print("=" * 78)
if rachas_12_plus:
    for r in rachas_12_plus:
        print(f"  {r[0]} | {r[1]} | racha={r[3]} | {r[2]} | sample={r[4]!r}")
else:
    print("0 rachas >= 12 observadas.")
