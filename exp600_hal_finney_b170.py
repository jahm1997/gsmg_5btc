import os
import sys
import time
import base64
import hashlib
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

import gsmg_oracle as oracle

B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode_check(addr: str):
    num = 0
    for ch in addr:
        idx = B58_ALPHABET.find(ch)
        if idx == -1:
            return False, None, f"Caracter invalido: {ch}"
        num = num * 58 + idx
    raw = num.to_bytes((num.bit_length() + 7) // 8, "big")
    pad = 0
    for ch in addr:
        if ch == "1":
            pad += 1
        else:
            break
    full = b"\x00" * pad + raw
    if len(full) != 25:
        return False, None, f"Longitud invalida: {len(full)} (esperado 25)"
    payload, checksum = full[:-4], full[-4:]
    calc = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    if checksum != calc:
        return False, None, f"Checksum mismatch: {checksum.hex()} != {calc.hex()}"
    return True, payload, "OK"


def load_ct(filename: str) -> bytes:
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        raw = b"".join(f.read().split())
    return base64.b64decode(raw)


def eval_key_iv(ct_raw: bytes, key: bytes, iv: bytes):
    """Evalua un par (key, iv) directamente usando las primitivas del oraculo."""
    ct_enc = ct_raw[16:] if ct_raw.startswith(b"Salted__") else ct_raw
    pt_nopad = oracle.decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = oracle.unpad_pkcs7(pt_nopad)

    hit = None
    if pt_unpadded and len(pt_unpadded) >= 32:
        for offset in range(len(pt_unpadded) - 31):
            is_prize, wallet = oracle.check_secp256k1_privkey(pt_unpadded[offset:offset + 32])
            if is_prize:
                hit = {"tipo": "SECP256K1_HIT", "wallet": wallet, "modo": "unpadded", "offset": offset, "pt": pt_unpadded}
                break
    elif pt_nopad and len(pt_nopad) >= 32:
        offsets = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for offset in set(offsets):
            is_prize, wallet = oracle.check_secp256k1_privkey(pt_nopad[offset:offset + 32])
            if is_prize:
                hit = {"tipo": "SECP256K1_HIT", "wallet": wallet, "modo": "nopad", "offset": offset, "pt": pt_nopad}
                break

    r_unpad = oracle.racha_imprimible(pt_unpadded) if pt_unpadded is not None else 0
    r_nopad = oracle.racha_imprimible(pt_nopad)
    best_r = max(r_unpad, r_nopad)

    if not hit and r_unpad >= 24:
        hit = {"tipo": "ASCII_TEXT", "racha": r_unpad, "modo": "unpadded", "pt": pt_unpadded}
    elif not hit and r_nopad >= 24:
        hit = {"tipo": "ASCII_TEXT", "racha": r_nopad, "modo": "nopad", "pt": pt_nopad}

    return hit, best_r, (pt_unpadded is not None), pt_nopad


def eval_evp_with_stats(ct_raw: bytes, passphrase: bytes, md: str):
    """Llama a evaluar_candidato_aes y ademas extrae max_racha y estado PKCS#7 para ablacion."""
    res = oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    key, iv = oracle.openssl_kdf(passphrase, salt, md=md)
    pt_nopad = oracle.decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = oracle.unpad_pkcs7(pt_nopad)
    r_unpad = oracle.racha_imprimible(pt_unpadded) if pt_unpadded is not None else 0
    r_nopad = oracle.racha_imprimible(pt_nopad)
    return res, max(r_unpad, r_nopad), (pt_unpadded is not None), pt_nopad


def expand_hash_variants(s: str) -> list:
    """Genera todas las variantes de hash requeridas para un string base."""
    b = s.encode("utf-8")
    bn = (s + "\n").encode("utf-8")
    h1_dig = hashlib.sha256(b).digest()
    h1_hex = h1_dig.hex().encode("ascii")
    h1n_hex = hashlib.sha256(bn).hexdigest().encode("ascii")
    h2_dig_from_dig = hashlib.sha256(h1_dig).digest()
    h2_hex_from_dig = h2_dig_from_dig.hex().encode("ascii")
    h2_dig_from_hex = hashlib.sha256(h1_hex).digest()
    h2_hex_from_hex = h2_dig_from_hex.hex().encode("ascii")
    return [
        ("direct", b),
        ("sha256_hex", h1_hex),
        ("sha256_nl_hex", h1n_hex),
        ("sha256_dig", h1_dig),
        ("dsha256_dig_hex", h2_hex_from_dig),
        ("dsha256_hex_hex", h2_hex_from_hex),
        ("dsha256_dig_dig", h2_dig_from_dig),
        ("dsha256_hex_dig", h2_dig_from_hex),
    ]


def main():
    t0 = time.time()
    print("=== EXP600: HAL FINNEY + BLOQUE 170 + CRUCES BLOQUE 0 & M91 ===")

    # 1. CONTROLES POSITIVOS
    print("\n[1] CONTROLES POSITIVOS")
    ct_p2 = load_ct("ct_phase2.txt")
    res_p2 = oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode())
    print(f"  - ct_phase2.txt ('causality'): {'PASS' if res_p2 and res_p2['tipo'] == 'ASCII_TEXT' else 'FAIL'} | {res_p2['tipo'] if res_p2 else None}, racha={res_p2.get('racha') if res_p2 else None}")

    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode()
    res_p32 = oracle.evaluar_candidato_aes(ct_p32, pw_p32)
    print(f"  - ct_phase32.txt: {'PASS' if res_p32 and res_p32['tipo'] == 'ASCII_TEXT' else 'FAIL'} | {res_p32['tipo'] if res_p32 else None}, racha={res_p32.get('racha') if res_p32 else None}")

    addr_hal = "1Q2TWHE3GMdB6BZKafqwxXtWAWgFt5Jvm3"
    ok_b58, payload_hal, msg_b58 = b58decode_check(addr_hal)
    hash160_hal = payload_hal[1:].hex() if ok_b58 else None
    print(f"  - Base58Check({addr_hal}): {'PASS' if ok_b58 else 'FAIL'} ({msg_b58}) | version=0x{payload_hal[0]:02x} | hash160={hash160_hal}")

    # Control positivo sintetico PBKDF2_SHA256_10000 y -K/-iv directo
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    synth_salt = b"12345678"
    synth_pw = b"halfinney_test_control"
    synth_dk = hashlib.pbkdf2_hmac("sha256", synth_pw, synth_salt, 10000, dklen=48)
    synth_msg = b"CONTROL_POSITIVO_SINTETICO_PBKDF2_10000_OK" + b"\x06" * 6
    enc = Cipher(algorithms.AES(synth_dk[:32]), modes.CBC(synth_dk[32:48]), backend=default_backend()).encryptor()
    synth_ct = b"Salted__" + synth_salt + enc.update(synth_msg) + enc.finalize()
    hit_pbkdf2, r_pbkdf2, pad_pbkdf2, _ = eval_key_iv(synth_ct, synth_dk[:32], synth_dk[32:48])
    print(f"  - Control sintetico PBKDF2_10000 / -K/-iv: {'PASS' if hit_pbkdf2 and hit_pbkdf2['tipo']=='ASCII_TEXT' else 'FAIL'} | racha={r_pbkdf2}, pkcs7={pad_pbkdf2}")

    # 2. CONSTRUCCION DEL CATALOGO
    print("\n[2] CONSTRUCCION DEL CATALOGO")
    identidad_hal = [
        "halfinney", "HalFinney", "HALFINNEY", "hal finney", "Hal Finney", "hal_finney",
        "half", "hal", "hal f", "half.", "halfandbetterhalf", "betterhalf",
        "lucy", "halfandlucy", "halfinneyandlucy", "franfinney", "FranFinney", "FRANFINNEY",
        "fran finney", "Fran Finney", "halfandfran", "halfinneyandfranfinney", "finney",
    ]
    b170_terms = [
        "runningbitcoin", "Running bitcoin", "RunningBitcoin", "running bitcoin", "RUNNINGBITCOIN",
        addr_hal, hash160_hal, hash160_hal.upper(),
        "00000000d1145790a8694403d4063f323d499e655c83426831d4ce2f8dd4a2ee",
        "f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16",
        "170", "10btc", "10BTC", "10", "2009-01-10", "10/Jan/2009", "Jan 10, 2009", "20090110",
    ]
    b0_terms = [
        "satoshinakamoto", "satoshi", "SatoshiNakamoto", "Satoshi",
        "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f",
        "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
        "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "PHASE31_HEXG",
        "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    ]
    m91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
    gsmg_keys = [
        m91, m91.upper(),
        "ourfirsthintisyourlastcommand", "anstoo", "ciaobellao",
        "theone", "salvation", "lastwordsbeforearchichoice", "thispassword",
    ]

    hal_core_for_cross = [
        "halfinney", "HalFinney", "HALFINNEY", "hal finney", "half", "hal", "franfinney",
        "runningbitcoin", "Running bitcoin", "RunningBitcoin", addr_hal,
        "00000000d1145790a8694403d4063f323d499e655c83426831d4ce2f8dd4a2ee",
        "f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16",
    ]

    curated_base = []
    seen_base = set()

    def add_base(s, group):
        if s not in seen_base:
            seen_base.add(s)
            curated_base.append((group, s))

    for s in identidad_hal:
        add_base(s, "identidad_hal")
    for s in b170_terms:
        add_base(s, "b170")

    # Cruces Hal x Bloque 0
    for a in hal_core_for_cross:
        for b in b0_terms:
            for sep in ["", " ", "_", ":"]:
                add_base(f"{a}{sep}{b}", "cross_hal_b0")
                add_base(f"{b}{sep}{a}", "cross_hal_b0")

    # Cruces Hal x M91 / GSMG keys
    for a in hal_core_for_cross:
        for b in gsmg_keys:
            for sep in ["", " ", "_"]:
                add_base(f"{a}{sep}{b}", "cross_hal_gsmg")
                add_base(f"{b}{sep}{a}", "cross_hal_gsmg")

    # Sandwiches shabef: sha256(A) + sha256(B)
    sandwich_pairs = []
    for a in ["halfinney", "runningbitcoin", addr_hal, "franfinney", "half",
              "00000000d1145790a8694403d4063f323d499e655c83426831d4ce2f8dd4a2ee",
              "f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16"]:
        for b in b0_terms + gsmg_keys:
            ha = hashlib.sha256(a.encode()).hexdigest()
            hb = hashlib.sha256(b.encode()).hexdigest()
            han = hashlib.sha256((a + "\n").encode()).hexdigest()
            hbn = hashlib.sha256((b + "\n").encode()).hexdigest()
            for comb in [ha + hb, hb + ha, (ha + hb).upper(), han + hbn, hbn + han]:
                if comb not in seen_base:
                    seen_base.add(comb)
                    curated_base.append(("shabef_sandwich", comb))
                    sandwich_pairs.append(comb)

    # Expandir variantes de hash (deduplicando bytes finales)
    candidates_bytes = {}  # bytes -> (group, label, base_str)
    for grp, s in curated_base:
        for vname, vbytes in expand_hash_variants(s):
            if vbytes not in candidates_bytes:
                candidates_bytes[vbytes] = (grp, vname, s[:60])

    print(f"  - Strings base unicos: {len(curated_base)}")
    print(f"  - Candidatos byte-level unicos (con variantes hash): {len(candidates_bytes)}")

    # 3. CARGAR OBJETIVOS
    targets = {
        "ct_salphaseion.txt": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_ct("ct_cosmic.txt"),
    }
    for tname, ct in targets.items():
        print(f"  - Objetivo {tname}: {len(ct)} bytes (Salted__={ct.startswith(b'Salted__')}, salt={ct[8:16].hex()})")

    # 4. EVALUACION MULTI-KDF
    print("\n[3] EVALUACION MULTI-KDF")
    hits = []
    rachas_ge12 = []
    stats = {}  # (target, kdf) -> dict

    cand_list = list(candidates_bytes.items())

    for tname, ct in targets.items():
        salt = ct[8:16]
        # A) EVP_sha256 y EVP_md5
        for md_name in ["sha256", "md5"]:
            kdf_label = f"EVP_{md_name}"
            st = {"evals": 0, "pkcs7_valid": 0, "max_racha": 0, "best_cand": None, "racha_hist": Counter()}
            for pw_bytes, (grp, vname, s_prev) in cand_list:
                res, r_max, is_pad, pt_nopad = eval_evp_with_stats(ct, pw_bytes, md_name)
                st["evals"] += 1
                if is_pad:
                    st["pkcs7_valid"] += 1
                st["racha_hist"][r_max] += 1
                if r_max > st["max_racha"]:
                    st["max_racha"] = r_max
                    st["best_cand"] = (grp, vname, s_prev, is_pad, pt_nopad[:24].hex())
                if res is not None:
                    hits.append((tname, kdf_label, grp, vname, s_prev, res))
                if r_max >= 12:
                    rachas_ge12.append((tname, kdf_label, r_max, grp, vname, s_prev, is_pad, pt_nopad[:32]))
            stats[(tname, kdf_label)] = st

        # B) -K/-iv directo (para 32 bytes raw y para 64 hex chars -> 32 bytes)
        kdf_label = "DIRECT_K_IV"
        st = {"evals": 0, "pkcs7_valid": 0, "max_racha": 0, "best_cand": None, "racha_hist": Counter()}
        seen_kiv = set()
        for pw_bytes, (grp, vname, s_prev) in cand_list:
            key32 = None
            if len(pw_bytes) == 32:
                key32 = pw_bytes
            elif len(pw_bytes) == 64:
                try:
                    key32 = bytes.fromhex(pw_bytes.decode("ascii"))
                except Exception:
                    key32 = None
            if key32 is None:
                continue
            ivs = [
                ("zero16", b"\x00" * 16),
                ("salt_zero8", salt + b"\x00" * 8),
                ("md5_key", hashlib.md5(key32).digest()),
            ]
            for iv_name, iv16 in ivs:
                if (key32, iv16) in seen_kiv:
                    continue
                seen_kiv.add((key32, iv16))
                res, r_max, is_pad, pt_nopad = eval_key_iv(ct, key32, iv16)
                st["evals"] += 1
                if is_pad:
                    st["pkcs7_valid"] += 1
                st["racha_hist"][r_max] += 1
                if r_max > st["max_racha"]:
                    st["max_racha"] = r_max
                    st["best_cand"] = (grp, f"{vname}+{iv_name}", s_prev, is_pad, pt_nopad[:24].hex())
                if res is not None:
                    hits.append((tname, kdf_label, grp, f"{vname}+{iv_name}", s_prev, res))
                if r_max >= 12:
                    rachas_ge12.append((tname, kdf_label, r_max, grp, f"{vname}+{iv_name}", s_prev, is_pad, pt_nopad[:32]))
        stats[(tname, kdf_label)] = st

        # C) PBKDF2_SHA256_10000 (top curado: identidad_hal + b170 + primeros cruces + shabef_sandwich en forma directa/sha256_hex)
        kdf_label = "PBKDF2_SHA256_10000"
        st = {"evals": 0, "pkcs7_valid": 0, "max_racha": 0, "best_cand": None, "racha_hist": Counter()}
        pbkdf2_cands = []
        seen_pb = set()
        for grp, s in curated_base:
            if grp in ("identidad_hal", "b170") or (grp in ("cross_hal_b0", "cross_hal_gsmg", "shabef_sandwich") and len(pbkdf2_cands) < 400):
                for vname, vb in [("direct", s.encode("utf-8")), ("sha256_hex", hashlib.sha256(s.encode("utf-8")).hexdigest().encode("ascii"))]:
                    if vb not in seen_pb:
                        seen_pb.add(vb)
                        pbkdf2_cands.append((grp, vname, s[:60], vb))
        for grp, vname, s_prev, vb in pbkdf2_cands:
            dk = hashlib.pbkdf2_hmac("sha256", vb, salt, 10000, dklen=48)
            res, r_max, is_pad, pt_nopad = eval_key_iv(ct, dk[:32], dk[32:48])
            st["evals"] += 1
            if is_pad:
                st["pkcs7_valid"] += 1
            st["racha_hist"][r_max] += 1
            if r_max > st["max_racha"]:
                st["max_racha"] = r_max
                st["best_cand"] = (grp, vname, s_prev, is_pad, pt_nopad[:24].hex())
            if res is not None:
                hits.append((tname, kdf_label, grp, vname, s_prev, res))
            if r_max >= 12:
                rachas_ge12.append((tname, kdf_label, r_max, grp, vname, s_prev, is_pad, pt_nopad[:32]))
        stats[(tname, kdf_label)] = st

    # 5. REPORTE DE RESULTADOS Y ABLACION
    print("\n[4] RESUMEN DE EVALUACIONES POR OBJETIVO Y KDF")
    total_evals = 0
    total_pkcs7 = 0
    for (tname, kdf_label), st in stats.items():
        total_evals += st["evals"]
        total_pkcs7 += st["pkcs7_valid"]
        pct_pad = (100.0 * st["pkcs7_valid"] / st["evals"]) if st["evals"] else 0.0
        print(f"  {tname:20s} | {kdf_label:19s} | evals={st['evals']:5d} | pkcs7={st['pkcs7_valid']:3d} ({pct_pad:.3f}%) | max_racha={st['max_racha']:2d} | best={st['best_cand']}")

    pct_total_pad = (100.0 * total_pkcs7 / total_evals) if total_evals else 0.0
    print(f"\n  TOTAL EVALUACIONES: {total_evals} | TOTAL PKCS#7 VALIDOS: {total_pkcs7} ({pct_total_pad:.3f}% vs ~0.391% esperado por azar = 1/256)")

    print(f"\n[5] HITS DEL ORACULO: {len(hits)}")
    for h in hits:
        print("  HIT:", h)

    print(f"\n[6] RACHAS >= 12 DETECTADAS: {len(rachas_ge12)}")
    for r in sorted(rachas_ge12, key=lambda x: -x[2])[:30]:
        tname, kdf_label, r_max, grp, vname, s_prev, is_pad, pt_head = r
        print(f"  racha={r_max:2d} | {tname} | {kdf_label} | {grp}/{vname} | base='{s_prev}' | pkcs7={is_pad} | head_hex={pt_head.hex()}")

    print(f"\nTiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
