"""
EXP 566: salph_inner (ct_salphaseion.txt, primary) & O10 (ct_urlblob.txt, secondary, retired-provenance) —
(0) Mandatory Positive & Ablation Controls:
    - Ctrl 1a/1b: gsmg_oracle.evaluar_candidato_aes on ct_phase2.txt & ct_phase32.txt.
    - Ctrl 2: H8 + C22 roundtrip (64 B salvation plaintext, H8(b"thispassword"), EVP sha256).
    - Ctrl 3: C15 0x7F roundtrip (64 B plaintext, b^0x7F on b"thispassword", EVP sha256).
    - Ctrl 4: PBKDF2-10000 (sha256) & EVP sha512 roundtrip (64 B plaintext).
    - Abl 1: Ablation decrypting Ctrl 2 & Ctrl 3 ciphertexts with raw b"thispassword".
(A) Candidate Generation (O2, O3, O5, H2, H6, Splice-Aware & Openbook Cross-Products)
    + key-level involutions on raw_utf8, sha256_hex, and 32 B sha256_digest forms.
(B) Multi-KDF Evaluation (EVP sha256/md5/sha512 + PBKDF2-10000 sha256/sha512 + PBKDF2-140 core)
    checking secp256k1 32B windows, racha_imprimible >= 24 (ASCII + EBCDIC cp037/cp500),
    valid PKCS#7, and check_c22_salvation.
"""

import os
import sys
import time
import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.backends import default_backend

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import gsmg_oracle
from test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode import load_ct
from test_exp564_dbbi_h8_bitrev_ascii127_del_and_cli_octal_tr import (
    REV8,
    REV7,
    h8_encode,
)

C22_KEYWORDS = (
    b"salvation",
    b"salvage",
    b"redeem",
    b"redemption",
    b"deliverance",
    b"grace",
    b"mercy",
    b"resurrect",
    b"awaken",
    b"yinyang",
    b"yingyang",
    b"salphaseion",
    b"cosmic",
    b"duality",
)

CTRL_PT64 = b"Salvation lies within the truth of the seed planted in binary!  "


def check_c22_salvation(pt: bytes) -> bool:
    if not pt:
        return False
    low = pt.lower()
    return any(kw in low for kw in C22_KEYWORDS)


def find_c22_keywords(pt: bytes) -> list[str]:
    if not pt:
        return []
    low = pt.lower()
    return [kw.decode("ascii") for kw in C22_KEYWORDS if kw in low]


def evp_bytes_to_key(
    pw: bytes, salt: bytes, key_len: int = 32, iv_len: int = 16, md: str = "sha256"
) -> tuple[bytes, bytes]:
    if md == "sha256":
        dg = hashlib.sha256
    elif md == "md5":
        dg = hashlib.md5
    elif md == "sha512":
        dg = hashlib.sha512
    else:
        raise ValueError(f"Unsupported EVP digest: {md}")
    needed = key_len + iv_len
    d = b""
    out = b""
    while len(out) < needed:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:key_len], out[key_len:needed]


def pbkdf2_key_iv(pw: bytes, salt: bytes, iters: int, md: str) -> tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac(md, pw, salt, iters, 48)
    return dk[:32], dk[32:48]


def encrypt_openssl_salted(pt: bytes, key: bytes, iv: bytes, salt: bytes) -> bytes:
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()
    ct_body = enc.update(padded) + enc.finalize()
    return b"Salted__" + salt + ct_body


def decrypt_and_evaluate_key_iv(ct_raw: bytes, key: bytes, iv: bytes) -> dict | None:
    if len(ct_raw) < 32 or not ct_raw.startswith(b"Salted__"):
        return None
    ct_enc = ct_raw[16:]
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)

    # 1. SECP256K1 32B window checks (unpadded first, then nopad)
    if pt_unpadded is not None and len(pt_unpadded) >= 32:
        for offset in range(len(pt_unpadded) - 31):
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(pt_unpadded[offset : offset + 32])
            if ok:
                return {
                    "tipo": "SECP256K1_HIT",
                    "wallet": wallet,
                    "modo": "unpadded",
                    "offset": offset,
                    "pt": pt_unpadded,
                }
    if pt_nopad and len(pt_nopad) >= 32:
        offsets = (
            range(len(pt_nopad) - 31)
            if len(pt_nopad) <= 64
            else {0, len(pt_nopad) - 32}
        )
        for offset in offsets:
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(pt_nopad[offset : offset + 32])
            if ok:
                return {
                    "tipo": "SECP256K1_HIT",
                    "wallet": wallet,
                    "modo": "nopad",
                    "offset": offset,
                    "pt": pt_nopad,
                }

    # 2. C22 salvation keyword check (unpadded and nopad)
    if pt_unpadded is not None and check_c22_salvation(pt_unpadded):
        return {
            "tipo": "C22_SALVATION",
            "keywords": find_c22_keywords(pt_unpadded),
            "modo": "unpadded",
            "pt": pt_unpadded,
        }
    if check_c22_salvation(pt_nopad):
        return {
            "tipo": "C22_SALVATION",
            "keywords": find_c22_keywords(pt_nopad),
            "modo": "nopad",
            "pt": pt_nopad,
        }

    # 3. ASCII printable streak >= 24
    if pt_unpadded is not None:
        r_ascii = gsmg_oracle.racha_imprimible(pt_unpadded)
        if r_ascii >= 24:
            return {
                "tipo": "ASCII_TEXT",
                "racha": r_ascii,
                "modo": "unpadded",
                "pt": pt_unpadded,
            }
    r_nopad = gsmg_oracle.racha_imprimible(pt_nopad)
    if r_nopad >= 24:
        return {
            "tipo": "ASCII_TEXT",
            "racha": r_nopad,
            "modo": "nopad",
            "pt": pt_nopad,
        }

    # 4. EBCDIC cp037 / cp500 printable streak >= 24
    target_p = pt_unpadded if pt_unpadded is not None else pt_nopad
    mode_tag = "unpadded" if pt_unpadded is not None else "nopad"
    for enc_name in ("cp037", "cp500"):
        try:
            ebcdic_dec = target_p.decode(enc_name, errors="ignore").encode("latin1")
            r_ebcdic = gsmg_oracle.racha_imprimible(ebcdic_dec)
            if r_ebcdic >= 24:
                return {
                    "tipo": f"EBCDIC_{enc_name.upper()}_TEXT",
                    "racha": r_ebcdic,
                    "modo": mode_tag,
                    "pt": target_p,
                }
        except Exception:
            pass

    return None


def evaluate_passphrase_kdf(
    ct_raw: bytes, pw: bytes, kdf_spec: str
) -> dict | None:
    salt = ct_raw[8:16]
    if kdf_spec == "evp_sha256":
        key, iv = evp_bytes_to_key(pw, salt, 32, 16, "sha256")
    elif kdf_spec == "evp_md5":
        key, iv = evp_bytes_to_key(pw, salt, 32, 16, "md5")
    elif kdf_spec == "evp_sha512":
        key, iv = evp_bytes_to_key(pw, salt, 32, 16, "sha512")
    elif kdf_spec == "pbkdf2_10000_sha256":
        key, iv = pbkdf2_key_iv(pw, salt, 10000, "sha256")
    elif kdf_spec == "pbkdf2_10000_sha512":
        key, iv = pbkdf2_key_iv(pw, salt, 10000, "sha512")
    elif kdf_spec == "pbkdf2_140_sha256":
        key, iv = pbkdf2_key_iv(pw, salt, 140, "sha256")
    elif kdf_spec == "pbkdf2_140_sha512":
        key, iv = pbkdf2_key_iv(pw, salt, 140, "sha512")
    else:
        raise ValueError(f"Unknown KDF spec: {kdf_spec}")
    return decrypt_and_evaluate_key_iv(ct_raw, key, iv)


def run_mandatory_controls() -> None:
    print("=== [0] MANDATORY POSITIVE & ABLATION CONTROLS ===")
    assert len(CTRL_PT64) == 64

    # Ctrl 1a: ct_phase2.txt
    ct_p2 = load_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT", f"Ctrl 1a failed: {res_p2}"
    print(f"Ctrl 1a (ct_phase2): PASS (tipo={res_p2['tipo']}, racha={res_p2['racha']})")

    # Ctrl 1b: ct_phase32.txt
    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode()
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 is not None and res_p32["tipo"] == "ASCII_TEXT", f"Ctrl 1b failed: {res_p32}"
    print(f"Ctrl 1b (ct_phase32): PASS (tipo={res_p32['tipo']}, racha={res_p32['racha']})")

    # Ctrl 2: H8 + C22 roundtrip
    salt2 = os.urandom(8)
    pw_h8 = h8_encode(b"thispassword")
    k2, iv2 = evp_bytes_to_key(pw_h8, salt2, 32, 16, "sha256")
    ct_h8 = encrypt_openssl_salted(CTRL_PT64, k2, iv2, salt2)
    res_h8 = evaluate_passphrase_kdf(ct_h8, pw_h8, "evp_sha256")
    assert res_h8 is not None and res_h8["pt"] == CTRL_PT64, "Ctrl 2 exact decrypt failed"
    assert check_c22_salvation(res_h8["pt"]) is True, "Ctrl 2 C22 check failed"
    print(f"Ctrl 2 (H8 + C22 roundtrip): PASS (tipo={res_h8['tipo']}, kw={res_h8.get('keywords')})")

    # Ctrl 3: C15 0x7F roundtrip
    salt3 = os.urandom(8)
    pw_7f = bytes(b ^ 0x7F for b in b"thispassword")
    k3, iv3 = evp_bytes_to_key(pw_7f, salt3, 32, 16, "sha256")
    ct_7f = encrypt_openssl_salted(CTRL_PT64, k3, iv3, salt3)
    res_7f = evaluate_passphrase_kdf(ct_7f, pw_7f, "evp_sha256")
    assert res_7f is not None and res_7f["pt"] == CTRL_PT64, "Ctrl 3 exact decrypt failed"
    print(f"Ctrl 3 (C15 0x7F roundtrip): PASS (tipo={res_7f['tipo']})")

    # Ctrl 4: PBKDF2-10000 & EVP sha512 roundtrip
    salt4a = os.urandom(8)
    k4a, iv4a = pbkdf2_key_iv(b"thispassword", salt4a, 10000, "sha256")
    ct_4a = encrypt_openssl_salted(CTRL_PT64, k4a, iv4a, salt4a)
    res_4a = evaluate_passphrase_kdf(ct_4a, b"thispassword", "pbkdf2_10000_sha256")
    assert res_4a is not None and res_4a["pt"] == CTRL_PT64, "Ctrl 4 PBKDF2-10000 failed"

    salt4b = os.urandom(8)
    k4b, iv4b = evp_bytes_to_key(b"thispassword", salt4b, 32, 16, "sha512")
    ct_4b = encrypt_openssl_salted(CTRL_PT64, k4b, iv4b, salt4b)
    res_4b = evaluate_passphrase_kdf(ct_4b, b"thispassword", "evp_sha512")
    assert res_4b is not None and res_4b["pt"] == CTRL_PT64, "Ctrl 4 EVP sha512 failed"
    print("Ctrl 4 (PBKDF2-10000 & EVP sha512 roundtrip): PASS")

    # Abl 1: Raw b"thispassword" must NOT decrypt Ctrl 2 or Ctrl 3
    for label, ct_abl in (("Ctrl2_H8", ct_h8), ("Ctrl3_0x7F", ct_7f)):
        k_raw, iv_raw = evp_bytes_to_key(b"thispassword", ct_abl[8:16], 32, 16, "sha256")
        pt_np = gsmg_oracle.decrypt_aes_cbc(ct_abl[16:], k_raw, iv_raw)
        pt_unp = gsmg_oracle.unpad_pkcs7(pt_np)
        assert pt_unp is None or not check_c22_salvation(pt_unp), f"Abl 1 failed on {label}"
    print("Abl 1 (raw b'thispassword' on Ctrl 2 & Ctrl 3): PASS (ablation confirmed)")


def apply_key_involutions(k: bytes) -> list[tuple[str, bytes]]:
    out = [
        ("raw", k),
        ("H8_rev8_rev", h8_encode(k)),
        ("H8_rev8_fwd", bytes(REV8[b] for b in k)),
        ("byte_rev", k[::-1]),
        ("rev7", bytes(REV7[b & 0x7F] | (b & 0x80) for b in k)),
        ("xor_7f", bytes(b ^ 0x7F for b in k)),
        ("sub_7f", bytes((0x7F - b) & 0xFF for b in k)),
        ("h8_xor7f", bytes(REV8[b] ^ 0x7F for b in k[::-1])),
    ]
    if len(k) == 64:
        out.append(("del_127_mid32_d31", k[:31] + b"\x7f" + k[32:]))
        out.append(("del_127_mid32_d32", k[:32] + b"\x7f" + k[33:]))
    return out


def generate_candidates() -> tuple[list[bytes], list[bytes], dict[str, int]]:
    b64_h1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
    b64_h2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
    assert len(b64_h1) == 64 and len(b64_h2) == 64

    sha_this = hashlib.sha256(b"thispassword").hexdigest()
    o3_tokens = ["thispassword", sha_this]
    o2_tokens = [
        "enter", "\n", "64", "48", "32", "2",
        "64:48:32", "48:32", "32:64", b64_h1, b64_h2,
    ]
    o5_tokens = ["shabef", "anstoo", "shabefanstoo", "shabefourfirsthintisyourlastcommand"]
    h2_h6_tokens = [
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "HASHTHETEXT",
        "hashthetext",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    ]
    core_tokens = o3_tokens + o2_tokens + o5_tokens + h2_h6_tokens

    base_strings: list[str] = list(core_tokens)

    # 1. Midpoint-32 splicing into 64-hex SHA-256 keys
    hex64_keys = [sha_this, h2_h6_tokens[1], h2_h6_tokens[4]]
    for hk in hex64_keys:
        for tok in o2_tokens + o3_tokens + o5_tokens:
            base_strings.append(hk[:32] + tok + hk[32:])

    # 2. enter offset pairs: f"{a}@{offset}" and f"{a}:{b}:{offset}"
    enter_a = ["enter", "thispassword", "shabef", "anstoo", h2_h6_tokens[0], "HASHTHETEXT", "hashthetext"]
    enter_b = ["enter", "64", "48", "32", "2"]
    offsets = ["64", "48", "32", "2", "64:48:32", "48:32", "32:64"]
    for a in enter_a:
        for off in offsets:
            base_strings.append(f"{a}@{off}")
        for b in enter_b:
            for off in offsets:
                base_strings.append(f"{a}:{b}:{off}")

    # 3. b64_h1 + tok + b64_h2
    for tok in [""] + core_tokens:
        base_strings.append(b64_h1 + tok + b64_h2)

    # 4. O3 x (H2/H6) x (O5/O2) with shabef left/right/both/outer
    for o3 in o3_tokens:
        for h in h2_h6_tokens:
            for x in o5_tokens + o2_tokens:
                c = o3 + h + x
                base_strings.append(c)
                base_strings.append("shabef" + c)
                base_strings.append(c + "shabef")
                base_strings.append("shabef" + c + "shabef")
                base_strings.append("shabef" + o3 + h + x + "anstoo")

    unique_base = list(dict.fromkeys(base_strings))

    def expand_with_involutions(strs: list[str]) -> list[bytes]:
        seen: set[bytes] = set()
        out: list[bytes] = []
        for s in strs:
            raw_b = s.encode("utf-8")
            sha_hex_b = hashlib.sha256(raw_b).hexdigest().encode("ascii")
            sha_dig_b = hashlib.sha256(raw_b).digest()
            for form_b in (raw_b, sha_hex_b, sha_dig_b):
                for _, inv_b in apply_key_involutions(form_b):
                    if inv_b not in seen:
                        seen.add(inv_b)
                        out.append(inv_b)
        return out

    core_set = list(dict.fromkeys(core_tokens))
    core_pws = expand_with_involutions(core_set)
    all_pws = expand_with_involutions(unique_base)

    stats = {
        "core_tokens": len(core_set),
        "unique_base_strings": len(unique_base),
        "core_passphrases": len(core_pws),
        "total_passphrases": len(all_pws),
    }
    return all_pws, core_pws, stats


def _worker_eval_chunk(args: tuple[bytes, str, list[bytes], str]) -> tuple[int, list[dict]]:
    ct_raw, ct_label, pw_chunk, kdf_spec = args
    hits: list[dict] = []
    for pw in pw_chunk:
        res = evaluate_passphrase_kdf(ct_raw, pw, kdf_spec)
        if res is not None:
            hits.append(
                {
                    "ct": ct_label,
                    "kdf": kdf_spec,
                    "pw_hex": pw.hex(),
                    "pw_repr": repr(pw[:64]),
                    "tipo": res["tipo"],
                    "modo": res.get("modo"),
                    "racha": res.get("racha"),
                    "wallet": res.get("wallet"),
                    "keywords": res.get("keywords"),
                    "pt_preview": repr(res["pt"][:80]),
                }
            )
    return len(pw_chunk), hits


def run_parallel_sweep(
    pool: ProcessPoolExecutor,
    ct_raw: bytes,
    ct_label: str,
    pws: list[bytes],
    kdf_spec: str,
    chunk_size: int = 500,
) -> tuple[int, list[dict]]:
    tasks = [
        (ct_raw, ct_label, pws[i : i + chunk_size], kdf_spec)
        for i in range(0, len(pws), chunk_size)
    ]
    total_evals = 0
    all_hits: list[dict] = []
    for n_eval, hits in pool.map(_worker_eval_chunk, tasks):
        total_evals += n_eval
        all_hits.extend(hits)
    return total_evals, all_hits


def main() -> None:
    t0 = time.perf_counter()
    run_mandatory_controls()

    print("\n=== [A] CANDIDATE GENERATION ===")
    all_pws, core_pws, stats = generate_candidates()
    for k, v in stats.items():
        print(f"  {k}: {v}")

    ct_salph = load_ct("ct_salphaseion.txt")
    ct_o10 = load_ct("ct_urlblob.txt")
    targets = [
        ("ct_salphaseion (primary)", ct_salph),
        ("ct_urlblob (O10, secondary, retired-provenance)", ct_o10),
    ]

    print("\n=== [B] MULTI-KDF EVALUATION ===")
    workers = min(12, os.cpu_count() or 4)
    total_evals = 0
    all_hits: list[dict] = []

    with ProcessPoolExecutor(max_workers=workers) as pool:
        for ct_label, ct_raw in targets:
            for kdf in ("evp_sha256", "evp_md5", "evp_sha512"):
                n, hits = run_parallel_sweep(pool, ct_raw, ct_label, all_pws, kdf, chunk_size=1000)
                total_evals += n
                all_hits.extend(hits)
                print(f"  {ct_label} | {kdf}: {n} evals, {len(hits)} hits")

            for kdf in ("pbkdf2_10000_sha256", "pbkdf2_10000_sha512"):
                n, hits = run_parallel_sweep(pool, ct_raw, ct_label, all_pws, kdf, chunk_size=250)
                total_evals += n
                all_hits.extend(hits)
                print(f"  {ct_label} | {kdf}: {n} evals, {len(hits)} hits")

            for kdf in ("pbkdf2_140_sha256", "pbkdf2_140_sha512"):
                n, hits = run_parallel_sweep(pool, ct_raw, ct_label, core_pws, kdf, chunk_size=100)
                total_evals += n
                all_hits.extend(hits)
                print(f"  {ct_label} | {kdf}: {n} evals, {len(hits)} hits")

    elapsed = time.perf_counter() - t0
    print(f"\n=== SUMMARY ===")
    print(f"Total AES/KDF evaluations: {total_evals}")
    print(f"Total hits: {len(all_hits)}")
    print(f"Elapsed: {elapsed:.2f}s")
    for h in all_hits:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
