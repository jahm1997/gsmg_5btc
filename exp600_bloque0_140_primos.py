"""
exp600_bloque0_140_primos.py
PRUEBA BLOQUE 0 (Parte 1) - Bloque exacto de 140 chars de Fase 3 (PHASE31_HEXG),
"worth hundred fourty", "reinserting the prime basics" y #8000 ("some characters need to be zeroed out").

Protocolo strict-compliance:
- Reutiliza gsmg_oracle.py, bloques_salphaseion.json y tablero_genesis_14x14.json.
- Controles positivos reales (ct_phase2.txt, ct_phase32.txt) y sintéticos.
- Análisis estructural completo + 3 familias ortogonales (A: Zero-out/Eliminación, B: Reinserción prime basics, C: Cruce dbbi/ciaobellao).
- Evaluación en ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt (EVP_sha256, EVP_md5, PBKDF2_SHA256_10000 top curado).
- Registro de anomalías suaves (racha >= 12) y ablación estadística.
"""

import os
import sys
import json
import math
import time
import base64
import hashlib
from collections import Counter

REPO_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, REPO_DIR)

import gsmg_oracle

# ==============================================================================
# CONSTANTES CANÓNICAS VERIFICADAS
# ==============================================================================
PHASE31_HEXG = (
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
)
PHASE31_HEXG_ASCII_REV = "sknab rof tuoliab dnoces fo knirb no rollecnahC 9002/naJ/30 semiT ehT"
PHASE31_HEXG_ASCII_FWD = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
PHASE31_FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
PHASE31_ANS = "causalitySafenetLunaHSM11110" + PHASE31_HEXG + PHASE31_FEN
PHASE31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"

PRIME_BASICS = [2, 3, 5, 7]
PRIME_BASICS_CHARS = set("2357")


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def index_of_coincidence(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    counts = Counter(s)
    num = sum(c * (c - 1) for c in counts.values())
    return num / (n * (n - 1))


def shannon_entropy_str(s: str) -> float:
    if not s:
        return 0.0
    n = len(s)
    counts = Counter(s)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def load_ct(filename: str) -> bytes:
    path = os.path.join(REPO_DIR, filename)
    with open(path, "rb") as f:
        raw = f.read()
    return base64.b64decode(b"".join(raw.split()))


def eval_pbkdf2_sha256_10000(ct_raw: bytes, passphrase: bytes):
    """Evalúa PBKDF2-HMAC-SHA256 (10000 iters, 48 bytes -> key 32 + iv 16) usando helpers de gsmg_oracle."""
    if len(ct_raw) < 16 or not ct_raw.startswith(b"Salted__"):
        return None, 0, False
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    dk = hashlib.pbkdf2_hmac("sha256", passphrase, salt, 10000, 48)
    key, iv = dk[:32], dk[32:48]
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)

    # Check secp256k1
    if pt_unpadded and len(pt_unpadded) >= 32:
        for offset in range(len(pt_unpadded) - 31):
            is_prize, wallet = gsmg_oracle.check_secp256k1_privkey(pt_unpadded[offset:offset + 32])
            if is_prize:
                return {"tipo": "SECP256K1_HIT", "wallet": wallet, "modo": "unpadded", "offset": offset, "pt": pt_unpadded}, 999, True
    elif pt_nopad and len(pt_nopad) >= 32:
        offsets = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for offset in set(offsets):
            is_prize, wallet = gsmg_oracle.check_secp256k1_privkey(pt_nopad[offset:offset + 32])
            if is_prize:
                return {"tipo": "SECP256K1_HIT", "wallet": wallet, "modo": "nopad", "offset": offset, "pt": pt_nopad}, 999, True

    r_unpad = gsmg_oracle.racha_imprimible(pt_unpadded) if pt_unpadded is not None else 0
    r_nopad = gsmg_oracle.racha_imprimible(pt_nopad)
    max_r = max(r_unpad, r_nopad)

    if pt_unpadded is not None and r_unpad >= 24:
        return {"tipo": "ASCII_TEXT", "racha": r_unpad, "modo": "unpadded", "pt": pt_unpadded}, max_r, True
    if r_nopad >= 24:
        return {"tipo": "ASCII_TEXT", "racha": r_nopad, "modo": "nopad", "pt": pt_nopad}, max_r, True

    return None, max_r, (pt_unpadded is not None)


def inspect_raw_racha_and_pad(ct_raw: bytes, passphrase: bytes, md: str):
    """Inspecciona racha máxima y validez PKCS#7 para anomalías suaves y estadística de ablación."""
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)
    r_nopad = gsmg_oracle.racha_imprimible(pt_nopad)
    r_unpad = gsmg_oracle.racha_imprimible(pt_unpadded) if pt_unpadded is not None else 0
    return max(r_nopad, r_unpad), (pt_unpadded is not None), pt_nopad


def run_positive_controls():
    print("=" * 80)
    print("1. CONTROLES POSITIVOS OBLIGATORIOS")
    print("=" * 80)

    # Control 1: ct_phase2.txt
    ct_p2 = load_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["tipo"] == "ASCII_TEXT", f"Fallo control ct_phase2.txt: {res_p2}"
    print(f"[PASS] Control ct_phase2.txt: tipo={res_p2['tipo']}, racha={res_p2['racha']}, modo={res_p2['modo']}")

    # Control 2: ct_phase32.txt
    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode()
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["tipo"] == "ASCII_TEXT", f"Fallo control ct_phase32.txt: {res_p32}"
    print(f"[PASS] Control ct_phase32.txt: tipo={res_p32['tipo']}, racha={res_p32['racha']}, modo={res_p32['modo']}")

    # Control 3: Identidades exactas de PHASE31_HEXG
    assert len(PHASE31_HEXG) == 140, f"len={len(PHASE31_HEXG)}"
    dec_rev = bytes.fromhex(PHASE31_HEXG[2:]).decode("ascii")
    assert dec_rev == PHASE31_HEXG_ASCII_REV
    assert dec_rev[::-1] == PHASE31_HEXG_ASCII_FWD
    h_ans = hashlib.sha256(PHASE31_ANS.encode("utf-8")).hexdigest()
    assert h_ans == PHASE31_HASH, f"hash={h_ans}"
    print(f"[PASS] len(PHASE31_HEXG) == {len(PHASE31_HEXG)}")
    print(f"[PASS] bytes.fromhex(PHASE31_HEXG[2:]).decode('ascii') == PHASE31_HEXG_ASCII_REV (69B)")
    print(f"[PASS] PHASE31_HEXG_ASCII_REV[::-1] == PHASE31_HEXG_ASCII_FWD (69B)")
    print(f"[PASS] sha256(PHASE31_ANS) == {PHASE31_HASH}")

    # Control 4: Sintético PBKDF2-SHA256-10000 + racha >= 12
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    synth_salt = b"12345678"
    synth_pw = b"test_prime_basics_2357"
    dk = hashlib.pbkdf2_hmac("sha256", synth_pw, synth_salt, 10000, 48)
    pt_msg = b"ControlSinteticoPBKDF2_2357_OK"
    pad_len = 16 - (len(pt_msg) % 16)
    pt_padded = pt_msg + bytes([pad_len]) * pad_len
    enc = Cipher(algorithms.AES(dk[:32]), modes.CBC(dk[32:48]), backend=default_backend()).encryptor()
    synth_ct = b"Salted__" + synth_salt + enc.update(pt_padded) + enc.finalize()
    res_s, max_r, has_pad = eval_pbkdf2_sha256_10000(synth_ct, synth_pw)
    assert res_s and res_s["tipo"] == "ASCII_TEXT" and has_pad and max_r == len(pt_msg)
    print(f"[PASS] Control sintético PBKDF2_SHA256_10000: racha={max_r}, pad={has_pad}")


def analyze_structure(tablero_14x14, dbbi_str):
    print("\n" + "=" * 80)
    print("2. ANÁLISIS ESTRUCTURAL DE PHASE31_HEXG (140), HEX138 (138) Y TABLERO 14x14")
    print("=" * 80)

    c140 = Counter(PHASE31_HEXG)
    digits = [ch for ch in PHASE31_HEXG if ch.isdigit()]
    letters_af = [ch for ch in PHASE31_HEXG if ch in "ABCDEF"]
    other = [ch for ch in PHASE31_HEXG if not ch.isdigit() and ch not in "ABCDEF"]

    pos_zero_0 = [i for i, ch in enumerate(PHASE31_HEXG) if ch == "0"]
    pos_pb_0 = [i for i, ch in enumerate(PHASE31_HEXG) if ch in PRIME_BASICS_CHARS]
    pos_prime_idx0 = [i for i in range(len(PHASE31_HEXG)) if is_prime(i)]
    pos_prime_idx1 = [i for i in range(len(PHASE31_HEXG)) if is_prime(i + 1)]

    print(f"Frecuencias PHASE31_HEXG (140): {dict(sorted(c140.items()))}")
    print(f"Dígitos 0-9: {len(digits)} ({len(digits)/140:.4f}) | Letras A-F: {len(letters_af)} ({len(letters_af)/140:.4f}) | Otros: {other}")
    print(f"IC(140)={index_of_coincidence(PHASE31_HEXG):.5f}, Entropía(140)={shannon_entropy_str(PHASE31_HEXG):.4f} bits/char")
    print(f"IC(138)={index_of_coincidence(PHASE31_HEXG[2:]):.5f}, Entropía(138)={shannon_entropy_str(PHASE31_HEXG[2:]):.4f} bits/char")
    print(f"Posiciones '0' (0-idx, n={len(pos_zero_0)}): {pos_zero_0}")
    print(f"Posiciones {{2,3,5,7}} (0-idx, n={len(pos_pb_0)}): {pos_pb_0}")
    print(f"Cantidad índices primos 0-idx (<140): {len(pos_prime_idx0)} -> {pos_prime_idx0}")
    print(f"Cantidad índices primos 1-idx (<=140): {len(pos_prime_idx1)} -> {[i+1 for i in pos_prime_idx1]}")

    # Caracteres en índices primos
    chars_at_p0 = "".join(PHASE31_HEXG[i] for i in pos_prime_idx0)
    chars_at_p1 = "".join(PHASE31_HEXG[i] for i in pos_prime_idx1)
    print(f"Chars en índices primos 0-idx (140): {chars_at_p0}")
    print(f"Chars en índices primos 1-idx (140): {chars_at_p1}")

    # 9Y+1F en tablero 14x14
    flat_board = "".join(tablero_14x14)
    pos_9y1f = [i for i, ch in enumerate(flat_board) if ch in ("Y", "F")]
    pos_y = [i for i, ch in enumerate(flat_board) if ch == "Y"]
    pos_f = [i for i, ch in enumerate(flat_board) if ch == "F"]
    print(f"Tablero 14x14 (196 celdas): 9Y en 0-idx={pos_y}, 1F en 0-idx={pos_f}")
    print(f"9Y+1F < 140: {[p for p in pos_9y1f if p < 140]} | >= 140: {[p for p in pos_9y1f if p >= 140]}")
    print(f"Chars de PHASE31_HEXG en pos 9Y+1F (<140): {''.join(PHASE31_HEXG[p] for p in pos_9y1f if p < 140)}")
    print(f"DBBI (len={len(dbbi_str)}): {dbbi_str}")
    print(f"IC(DBBI)={index_of_coincidence(dbbi_str):.5f}, freqs={dict(sorted(Counter(dbbi_str).items()))}")

    return pos_9y1f


def vigenere_alpha(text: str, shifts: list[int], decrypt: bool = False) -> str:
    """Vigenère sobre letras inglesas preservando no-letras."""
    out = []
    k = 0
    n = len(shifts)
    for ch in text:
        if "a" <= ch <= "z":
            s = -shifts[k % n] if decrypt else shifts[k % n]
            out.append(chr((ord(ch) - 97 + s) % 26 + 97))
            k += 1
        elif "A" <= ch <= "Z":
            s = -shifts[k % n] if decrypt else shifts[k % n]
            out.append(chr((ord(ch) - 65 + s) % 26 + 65))
            k += 1
        else:
            out.append(ch)
    return "".join(out)


def vigenere_hex(hex_str: str, shifts: list[int], decrypt: bool = False) -> str:
    """Desplazamiento mod 16 sobre caracteres hexadecimales."""
    HEX = "0123456789ABCDEF"
    out = []
    k = 0
    n = len(shifts)
    for ch in hex_str:
        u = ch.upper()
        if u in HEX:
            idx = HEX.index(u)
            s = -shifts[k % n] if decrypt else shifts[k % n]
            out.append(HEX[(idx + s) % 16])
            k += 1
        else:
            out.append(ch)
    return "".join(out)


def generate_candidates(pos_9y1f: list[int], dbbi_str: str):
    """Genera candidatos únicos organizados por familias A, B y C."""
    candidates = {}  # cand_str_or_bytes -> set of family tags
    curated_top = []  # lista ordenada de candidatos clave para PBKDF2_10000 y sándwich

    def add_cand(val, tag: str, curated: bool = False):
        if not val:
            return
        if isinstance(val, str):
            b_key = ("str", val)
        else:
            b_key = ("bytes", val)
        if b_key not in candidates:
            candidates[b_key] = set()
        candidates[b_key].add(tag)
        if curated:
            curated_top.append((b_key, tag))

    H140 = PHASE31_HEXG
    H138 = PHASE31_HEXG[2:]
    H138_FWD = PHASE31_HEXG_ASCII_FWD.encode("ascii").hex().upper()
    H138_REV_STR = H138[::-1]
    A69_FWD = PHASE31_HEXG_ASCII_FWD
    A69_REV = PHASE31_HEXG_ASCII_REV

    bases = [
        ("H140", H140),
        ("H138", H138),
        ("H138_FWD", H138_FWD),
        ("H138_REV", H138_REV_STR),
        ("A69_FWD", A69_FWD),
        ("A69_REV", A69_REV),
    ]

    for bname, bstr in bases:
        add_cand(bstr, f"BASE:{bname}", curated=True)

    # --------------------------------------------------------------------------
    # FAMILIA A: Zero-out / Eliminación por primos y #8000
    # --------------------------------------------------------------------------
    for bname, bstr in bases:
        L = len(bstr)
        masks = {
            "prime_idx0": {i for i in range(L) if is_prime(i)},
            "prime_idx1": {i for i in range(L) if is_prime(i + 1)},
            "comp_idx0_ge4": {i for i in range(L) if i >= 4 and not is_prime(i)},
            "comp_idx1_ge4": {i for i in range(L) if (i + 1) >= 4 and not is_prime(i + 1)},
            "mult2_idx0": {i for i in range(L) if i % 2 == 0},
            "mult3_idx0": {i for i in range(L) if i % 3 == 0},
            "mult5_idx0": {i for i in range(L) if i % 5 == 0},
            "mult7_idx0": {i for i in range(L) if i % 7 == 0},
            "mult2357_idx0": {i for i in range(L) if any(i % p == 0 for p in PRIME_BASICS)},
            "mult2357_idx1": {i for i in range(L) if any((i + 1) % p == 0 for p in PRIME_BASICS)},
            "val_pb_2357": {i for i, ch in enumerate(bstr) if ch in PRIME_BASICS_CHARS},
            "val_zero": {i for i, ch in enumerate(bstr) if ch == "0"},
            "val_comp_digits": {i for i, ch in enumerate(bstr) if ch in "4689"},
            "val_digits_0_9": {i for i, ch in enumerate(bstr) if ch.isdigit()},
            "val_hex_AF": {i for i, ch in enumerate(bstr) if ch in "ABCDEF"},
            "first10": set(range(min(10, L))),
            "last10": set(range(max(0, L - 10), L)),
            "pos9Y1F_ltL": {p for p in pos_9y1f if p < L},
            "pos9Y1F_modL": {p % L for p in pos_9y1f},
        }

        for mname, idx_set in masks.items():
            # 1. Zero-out (reemplazar por '0')
            z_str = "".join("0" if i in idx_set else ch for i, ch in enumerate(bstr))
            is_cur = mname in ("prime_idx0", "prime_idx1", "val_pb_2357", "mult2357_idx0", "pos9Y1F_ltL", "first10", "last10")
            add_cand(z_str, f"FamA_zero:{bname}:{mname}", curated=is_cur)

            # 2. Eliminar
            d_str = "".join(ch for i, ch in enumerate(bstr) if i not in idx_set)
            add_cand(d_str, f"FamA_del:{bname}:{mname}", curated=is_cur)

            # 3. Extraer solo el subconjunto (complemento de eliminar)
            e_str = "".join(ch for i, ch in enumerate(bstr) if i in idx_set)
            add_cand(e_str, f"FamA_keep:{bname}:{mname}", curated=(mname in ("prime_idx0", "prime_idx1", "val_pb_2357")))

            # Si es hex par válido y no es A69, intentar bytes.fromhex -> bytes crudos y ASCII si aplica
            if bname.startswith("H") and mname in ("prime_idx0", "prime_idx1", "val_pb_2357", "val_zero", "first10", "last10"):
                for tag_op, s_hex in [("zero", z_str), ("del", d_str)]:
                    s_clean = s_hex[2:] if s_hex.startswith("0x") else s_hex
                    if len(s_clean) >= 2 and len(s_clean) % 2 == 0 and all(c in "0123456789ABCDEFabcdef" for c in s_clean):
                        raw_b = bytes.fromhex(s_clean)
                        add_cand(raw_b, f"FamA_{tag_op}_rawbytes:{bname}:{mname}", curated=False)

    # --------------------------------------------------------------------------
    # FAMILIA B: Reinserción de "prime basics" {2,3,5,7} / primos
    # --------------------------------------------------------------------------
    primes_lt140 = [p for p in range(140) if is_prime(p)]
    primes_str_lt140 = "".join(str(p) for p in primes_lt140)
    pb_cycle = "2357"

    for bname, bstr in bases:
        L = len(bstr)
        # B1. Reemplazar '0' por '2','3','5','7' cíclicamente
        k = 0
        rep0 = []
        for ch in bstr:
            if ch == "0":
                rep0.append(pb_cycle[k % 4])
                k += 1
            else:
                rep0.append(ch)
        add_cand("".join(rep0), f"FamB_rep0_pb:{bname}", curated=True)

        # B2. Sobrescribir en índices primos (0-idx y 1-idx) con '2357' cíclico
        for mode_idx, pred in [("p0", lambda i: is_prime(i)), ("p1", lambda i: is_prime(i + 1))]:
            k = 0
            ov = []
            for i, ch in enumerate(bstr):
                if pred(i):
                    ov.append(pb_cycle[k % 4])
                    k += 1
                else:
                    ov.append(ch)
            add_cand("".join(ov), f"FamB_overwrite_{mode_idx}_pb:{bname}", curated=False)

        # B3. Insertar '2357' cada k posiciones (k in {2,3,5,7,10,14})
        for step in (2, 3, 5, 7, 10, 14):
            ins = []
            k = 0
            for i, ch in enumerate(bstr):
                if i > 0 and i % step == 0:
                    ins.append(pb_cycle[k % 4])
                    k += 1
                ins.append(ch)
            add_cand("".join(ins), f"FamB_insert_step{step}:{bname}", curated=(step in (2, 7)))

        # B4. Prefijo / Sufijo con prime basics y primos < 140
        for ptag, pval in [
            ("2357", "2357"),
            ("02030507", "02030507"),
            ("2_3_5_7_comma", "2,3,5,7"),
            ("primes_lt140", primes_str_lt140),
        ]:
            add_cand(pval + bstr, f"FamB_prefix_{ptag}:{bname}", curated=(ptag == "2357"))
            add_cand(bstr + pval, f"FamB_suffix_{ptag}:{bname}", curated=(ptag == "2357"))

        # B5. XOR byte-a-byte con '2357', [2,3,5,7], '02030507', primes_lt140
        b_bytes = bstr.encode("utf-8")
        for xtag, xkey in [
            ("ascii2357", b"2357"),
            ("bytes2357", bytes([2, 3, 5, 7])),
            ("ascii02030507", b"02030507"),
            ("primes_lt140", bytes(primes_lt140)),
        ]:
            xored = bytes(b ^ xkey[i % len(xkey)] for i, b in enumerate(b_bytes))
            add_cand(xored, f"FamB_xor_{xtag}:{bname}", curated=(xtag == "bytes2357"))

        # B6. Vigenère / Beaufort por dígito [2,3,5,7]
        if bname.startswith("H"):
            add_cand(vigenere_hex(bstr, PRIME_BASICS, decrypt=False), f"FamB_vigHex_enc:{bname}", curated=True)
            add_cand(vigenere_hex(bstr, PRIME_BASICS, decrypt=True), f"FamB_vigHex_dec:{bname}", curated=True)
        else:
            add_cand(vigenere_alpha(bstr, PRIME_BASICS, decrypt=False), f"FamB_vigAlpha_enc:{bname}", curated=True)
            add_cand(vigenere_alpha(bstr, PRIME_BASICS, decrypt=True), f"FamB_vigAlpha_dec:{bname}", curated=True)

    # --------------------------------------------------------------------------
    # FAMILIA C: Cruce con dbbi (91 chars) y ciaobellao
    # --------------------------------------------------------------------------
    dbbi_a0 = [ord(c) - ord("a") for c in dbbi_str]  # 0..8
    dbbi_a1 = [ord(c) - ord("a") + 1 for c in dbbi_str]  # 1..9

    # Subcadenas de 91 chars de H140 y H138
    slices_91 = [
        ("H140_0_91", H140[:91]),
        ("H140_49_140", H140[49:]),
        ("H138_0_91", H138[:91]),
        ("H138_47_138", H138[47:]),
        ("H138FWD_0_91", H138_FWD[:91]),
        ("H138FWD_47_138", H138_FWD[47:]),
    ]
    for sname, s91 in slices_91:
        # C1. H140/H138 como clave sobre dbbi (hex value 0..15, o ord)
        hex_shifts = [int(ch, 16) if ch in "0123456789ABCDEF" else 0 for ch in s91]
        # mod 9 sobre alfabeto a..i
        enc_m9 = "".join(chr(((dbbi_a0[i] + hex_shifts[i]) % 9) + 97) for i in range(91))
        dec_m9 = "".join(chr(((dbbi_a0[i] - hex_shifts[i]) % 9) + 97) for i in range(91))
        add_cand(enc_m9, f"FamC_dbbi_mod9_enc:{sname}", curated=True)
        add_cand(dec_m9, f"FamC_dbbi_mod9_dec:{sname}", curated=True)
        # mod 26 sobre a..z
        add_cand(vigenere_alpha(dbbi_str, hex_shifts, decrypt=False), f"FamC_dbbi_mod26_enc:{sname}", curated=False)
        add_cand(vigenere_alpha(dbbi_str, hex_shifts, decrypt=True), f"FamC_dbbi_mod26_dec:{sname}", curated=False)

        # C2. dbbi como clave sobre s91 (hex mod 16)
        add_cand(vigenere_hex(s91, dbbi_a0, decrypt=False), f"FamC_s91_vig_a0_enc:{sname}", curated=True)
        add_cand(vigenere_hex(s91, dbbi_a0, decrypt=True), f"FamC_s91_vig_a0_dec:{sname}", curated=True)
        add_cand(vigenere_hex(s91, dbbi_a1, decrypt=False), f"FamC_s91_vig_a1_enc:{sname}", curated=False)
        add_cand(vigenere_hex(s91, dbbi_a1, decrypt=True), f"FamC_s91_vig_a1_dec:{sname}", curated=False)

        # C3. XOR bytes s91 ^ dbbi
        xor_91 = bytes(ord(s91[i]) ^ ord(dbbi_str[i]) for i in range(91))
        add_cand(xor_91, f"FamC_xor91:{sname}", curated=False)

        # C4. Máscaras de s91 sobre dbbi
        add_cand("".join(dbbi_str[i] for i in range(91) if s91[i] == "0"), f"FamC_mask_zero:{sname}")
        add_cand("".join(dbbi_str[i] for i in range(91) if s91[i].isdigit()), f"FamC_mask_digit:{sname}")
        add_cand("".join(dbbi_str[i] for i in range(91) if s91[i] in "ABCDEF"), f"FamC_mask_AF:{sname}")
        add_cand("".join(dbbi_str[i] for i in range(91) if s91[i] in PRIME_BASICS_CHARS), f"FamC_mask_2357:{sname}")
        add_cand("".join(s91[i] for i in range(91) if dbbi_str[i] in "aei"), f"FamC_dbbi_aei_sel:{sname}")

    # C5. dbbi cíclico sobre A69_FWD y A69_REV
    for aname, astr in [("A69_FWD", A69_FWD), ("A69_REV", A69_REV)]:
        add_cand(vigenere_alpha(astr, dbbi_a0, decrypt=False), f"FamC_dbbi_a0_enc:{aname}", curated=True)
        add_cand(vigenere_alpha(astr, dbbi_a0, decrypt=True), f"FamC_dbbi_a0_dec:{aname}", curated=True)
        add_cand(vigenere_alpha(astr, dbbi_a1, decrypt=False), f"FamC_dbbi_a1_enc:{aname}", curated=False)
        add_cand(vigenere_alpha(astr, dbbi_a1, decrypt=True), f"FamC_dbbi_a1_dec:{aname}", curated=False)

    # C6. Cruce con ciaobellao
    ciao = "ciaobellao"
    ciao_shifts = [ord(c) - 97 for c in ciao]
    for bname, bstr in bases:
        if bname.startswith("H"):
            add_cand(vigenere_hex(bstr, ciao_shifts, decrypt=False), f"FamC_ciao_vigHex_enc:{bname}", curated=False)
            add_cand(vigenere_hex(bstr, ciao_shifts, decrypt=True), f"FamC_ciao_vigHex_dec:{bname}", curated=False)
        else:
            add_cand(vigenere_alpha(bstr, ciao_shifts, decrypt=False), f"FamC_ciao_vigAlpha_enc:{bname}", curated=True)
            add_cand(vigenere_alpha(bstr, ciao_shifts, decrypt=True), f"FamC_ciao_vigAlpha_dec:{bname}", curated=True)
        add_cand(ciao + bstr, f"FamC_ciao_pre:{bname}", curated=False)
        add_cand(bstr + ciao, f"FamC_ciao_suf:{bname}", curated=False)
        add_cand(bytes(ord(bstr[i]) ^ ord(ciao[i % len(ciao)]) for i in range(len(bstr))), f"FamC_ciao_xor:{bname}", curated=False)

    return candidates, curated_top


def expand_for_oracle(candidates: dict, curated_top: list):
    """Expande candidatos con lower/upper, sha256 hex/digest, \\n y sándwich shabef para curados."""
    passphrases = {}  # bytes -> origin_tag

    def reg(pw_bytes: bytes, origin: str):
        if pw_bytes not in passphrases:
            passphrases[pw_bytes] = origin

    curated_keys = {k for k, _ in curated_top}

    for (kind, val), tags in candidates.items():
        tag_str = sorted(tags)[0]
        if kind == "str":
            variants = {val, val.lower(), val.upper(), val + "\n", val.lower() + "\n"}
            for v in variants:
                vb = v.encode("utf-8")
                reg(vb, f"{tag_str}|direct")
                reg(hashlib.sha256(vb).hexdigest().encode("ascii"), f"{tag_str}|sha256hex")
                reg(hashlib.sha256(vb).digest(), f"{tag_str}|sha256raw")

            if ("str", val) in curated_keys:
                sandwiches = [
                    "ourfirsthintisyourlastcommand" + val + "anstoo",
                    "ourfirsthintisyourlastcommand" + val + "ciaobellao",
                    hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest() + val + "ciaobellao",
                    "ciaobellao" + val + "anstoo",
                    "causalitySafenetLunaHSM11110" + val + PHASE31_FEN,
                ]
                for sw in sandwiches:
                    swb = sw.encode("utf-8")
                    reg(swb, f"{tag_str}|shabef_direct")
                    reg(hashlib.sha256(swb).hexdigest().encode("ascii"), f"{tag_str}|shabef_sha256hex")
        else:
            reg(val, f"{tag_str}|rawbytes")
            reg(hashlib.sha256(val).hexdigest().encode("ascii"), f"{tag_str}|raw_sha256hex")
            reg(hashlib.sha256(val).digest(), f"{tag_str}|raw_sha256raw")

    # Lista curada para PBKDF2_SHA256_10000 (rápido y focalizado)
    pbkdf2_list = []
    seen_pbk = set()
    for (kind, val), tag in curated_top:
        if kind == "str":
            for v in (val, val.lower()):
                for pw in (v.encode("utf-8"), hashlib.sha256(v.encode("utf-8")).hexdigest().encode("ascii")):
                    if pw not in seen_pbk:
                        seen_pbk.add(pw)
                        pbkdf2_list.append((pw, tag))

    return passphrases, pbkdf2_list


def main():
    t0 = time.time()
    run_positive_controls()

    with open(os.path.join(REPO_DIR, "tablero_genesis_14x14.json"), "r", encoding="utf-8") as f:
        tablero = json.load(f)
    with open(os.path.join(REPO_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi_str = bloques["dbbi"]

    pos_9y1f = analyze_structure(tablero, dbbi_str)

    print("\n" + "=" * 80)
    print("3. GENERACIÓN DE CANDIDATOS POR FAMILIAS (A, B, C)")
    print("=" * 80)
    candidates, curated_top = generate_candidates(pos_9y1f, dbbi_str)
    fam_counts = Counter()
    for tags in candidates.values():
        for t in tags:
            fam_counts[t.split(":")[0]] += 1
    print(f"Total candidatos base únicos: {len(candidates)}")
    print(f"Conteo por sub-familia: {dict(sorted(fam_counts.items()))}")

    passphrases, pbkdf2_list = expand_for_oracle(candidates, curated_top)
    print(f"Total passphrases únicas expandidas (EVP_sha256 + EVP_md5): {len(passphrases)}")
    print(f"Total passphrases top curado (PBKDF2_SHA256_10000): {len(pbkdf2_list)}")

    targets = {
        "ct_salphaseion.txt": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_ct("ct_cosmic.txt"),
    }

    print("\n" + "=" * 80)
    print("4. EVALUACIÓN EN ORÁCULO (gsmg_oracle.py) + ANOMALÍAS SUAVES (racha >= 12)")
    print("=" * 80)

    hits = []
    soft_anomalies = []
    stats = {}

    pw_items = list(passphrases.items())

    for tname, ct_raw in targets.items():
        for md in ("sha256", "md5"):
            key_stat = f"{tname}|{md}"
            max_racha = 0
            max_racha_info = None
            pad_valid_count = 0
            racha_hist = Counter()

            for pw, origin in pw_items:
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits.append((key_stat, origin, pw[:40], res))
                    print(f"[HIT!] {key_stat} | {origin} | {res['tipo']} | {res}")

                r, has_pad, pt_nopad = inspect_raw_racha_and_pad(ct_raw, pw, md)
                if has_pad:
                    pad_valid_count += 1
                racha_hist[r] += 1
                if r > max_racha:
                    max_racha = r
                    max_racha_info = (origin, pw[:40], pt_nopad[:32].hex())
                if r >= 12:
                    soft_anomalies.append((key_stat, r, has_pad, origin, pw[:40]))

            stats[key_stat] = {
                "n": len(pw_items),
                "pad_valid": pad_valid_count,
                "pad_rate": pad_valid_count / len(pw_items),
                "max_racha": max_racha,
                "max_info": max_racha_info,
                "top_rachas": sorted(racha_hist.items(), reverse=True)[:5],
            }
            print(
                f"Target {tname:20s} | MD={md:6s} | N={len(pw_items):5d} | "
                f"PKCS7_valid={pad_valid_count:3d} ({pad_valid_count/len(pw_items)*100:.3f}%) | "
                f"MaxRacha={max_racha:2d} | {max_racha_info[0]}"
            )

    # Evaluación PBKDF2_SHA256_10000 en top curado
    print("\n--- Evaluación PBKDF2_SHA256_10000 (Top curado) ---")
    for tname, ct_raw in targets.items():
        max_r_pbk = 0
        pad_pbk = 0
        max_tag = ""
        for pw, tag in pbkdf2_list:
            res, r, has_pad = eval_pbkdf2_sha256_10000(ct_raw, pw)
            if res is not None:
                hits.append((f"{tname}|pbkdf2_10000", tag, pw[:40], res))
                print(f"[HIT PBKDF2!] {tname} | {tag} | {res}")
            if has_pad:
                pad_pbk += 1
            if r > max_r_pbk:
                max_r_pbk = r
                max_tag = tag
            if r >= 12:
                soft_anomalies.append((f"{tname}|pbkdf2_10000", r, has_pad, tag, pw[:40]))
        print(
            f"Target {tname:20s} | PBKDF2_10000 | N={len(pbkdf2_list):4d} | "
            f"PKCS7_valid={pad_pbk:2d} ({pad_pbk/len(pbkdf2_list)*100:.3f}%) | "
            f"MaxRacha={max_r_pbk:2d} | {max_tag}"
        )

    print("\n" + "=" * 80)
    print("5. ANOMALÍAS SUAVES (racha >= 12) Y ABLACIÓN ESTADÍSTICA (CAPA 4)")
    print("=" * 80)
    print(f"Total hits duros (>=24 o secp256k1 o baja entropía): {len(hits)}")
    print(f"Total anomalías suaves (racha >= 12): {len(soft_anomalies)}")
    for sa in soft_anomalies[:20]:
        print("  Anomalía:", sa)

    # Ablación estadística: tasa esperada de PKCS#7 válido bajo ruido uniforme ~ 1/256 + 1/65536 + ... = 0.00392157
    p_expected = sum(1 / (256 ** k) for k in range(1, 17))
    print(f"\nAblación PKCS#7 bajo hipótesis nula (ruido AES uniforme, p_exp={p_expected:.6f}):")
    for k, st in stats.items():
        n = st["n"]
        obs = st["pad_valid"]
        exp = n * p_expected
        sd = math.sqrt(n * p_expected * (1 - p_expected))
        z = (obs - exp) / sd if sd > 0 else 0.0
        print(f"  {k:30s}: obs={obs:3d}, exp={exp:5.2f}, Z={z:+.2f}, max_racha={st['max_racha']}")

    print(f"\nTiempo total de ejecución: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
