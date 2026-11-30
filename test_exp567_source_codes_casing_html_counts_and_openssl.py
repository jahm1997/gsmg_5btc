"""
EXP 567: Source Codes, Exact-Case / MixedCase / UPPERCASE / lowercase Tokens,
HTML/JS Tag Counts & File Hashes, dbbi 7x13 & 13x7 CCW Spirals & Pair-Indexing,
and Multi-KDF OpenSSL Evaluation across ct_salphaseion, ct_p32_trailing, ct_cosmic, ct_urlblob.
"""

import os
import re
import sys
import json
import time
import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.backends import default_backend

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14
from test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode import (
    load_ct,
    printable_ratio,
    spiral_indices,
)
from test_exp563_dbbi_array_indexing_2adic_zero_ins_and_t13 import extract_pairs42_and_loose

CTRL_PT64 = b"GSMG_EXP567_SOURCE_CASING_HTML_OPENSSL_CONTROL_PLAINTEXT_64BYTE!"
TARGET_CTS = ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt", "ct_urlblob.txt")

EXACT_TOKENS = [
    "GSMGIO", "gsmgio", "GsmgIo", "GSMG.IO", "gsmg.io", "GSMG", "gsmg",
    "SalPhaseIon", "salphaseion", "SALPHASEION", "SalPhaselon",
    "CosmicDuality", "cosmicduality", "COSMICDUALITY", "SalPhaseIonCosmicDuality",
    "TheSeedIsPlanted", "theseedisplanted", "THESEEDISPLANTED",
    "MatrixSumList", "matrixsumlist", "MATRIXSUMLIST",
    "YellowBluePrimes", "yellowblueprimes", "YELLOWBLUEPRIMES",
    "LastWordsBeforeArchiChoice", "lastwordsbeforearchichoice", "LASTWORDSBEFOREARCHICHOICE",
    "ThisPassword", "thispassword", "THISPASSWORD",
    "Enter", "enter", "ENTER",
    "OurFirstHintIsYourLastCommand", "ourfirsthintisyourlastcommand", "OURFIRSTHINTISYOURLASTCOMMAND",
    "HASHTHETEXT", "hashthetext", "HashTheText",
]

SOURCE_STRINGS = [
    "GSMG.IO5BTCPUZZLECHALLENGE",
    "01010101010101010101010101010101010101010101010101010101GSMG.IO5BTCPUZZLECHALLENGE",
    "GSMG MEGANIGMA || 5 BTC",
    "SYSTEM FAILURE",
    "WARNING: carrier anomaly",
    "WARNING: carrier anomaly ",
    "Trace program: running",
    "Trace program: running ",
    "Follow the white rabbit",
    "Nice to see you around! Good luck little bunny hunter ;)",
    "Good luck little bunny hunter ;)",
    "theseedisplanted.html",
    "/phase1verification",
    "follow_the_white_rabbit.png",
    "The lights are off.",
    "Nine years of chaos ended. One mystery remains.",
]


def evp_bytes_to_key(pw: bytes, salt: bytes, md: str = "sha256") -> tuple[bytes, bytes]:
    if md == "sha256":
        dg = hashlib.sha256
    elif md == "md5":
        dg = hashlib.md5
    elif md == "sha512":
        dg = hashlib.sha512
    else:
        raise ValueError(f"Unsupported EVP digest: {md}")
    d = b""
    out = b""
    while len(out) < 48:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]


def pbkdf2_kdf(pw: bytes, salt: bytes, md: str = "sha256", iters: int = 10000) -> tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac(md, pw, salt, iters, 48)
    return dk[:32], dk[32:48]


def encrypt_openssl_salted(pt: bytes, key: bytes, iv: bytes, salt: bytes) -> bytes:
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()
    return b"Salted__" + salt + enc.update(padded) + enc.finalize()


def evaluate_key_iv(ct_raw: bytes, key: bytes, iv: bytes) -> dict | None:
    if len(ct_raw) < 32 or not ct_raw.startswith(b"Salted__"):
        return None
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_raw[16:], key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)

    # 1. SECP256K1 sliding 32-byte windows (unpadded & nopad)
    for modo, buf in (("unpadded", pt_unpadded), ("nopad", pt_nopad)):
        if buf is not None and len(buf) >= 32:
            for offset in range(len(buf) - 31):
                ok, wallet = gsmg_oracle.check_secp256k1_privkey(buf[offset : offset + 32])
                if ok:
                    return {"tipo": "SECP256K1_HIT", "wallet": wallet, "modo": modo, "offset": offset, "pt": buf}

    # 2. ASCII racha >= 24 or printable ratio >= 0.85
    for modo, buf in (("unpadded", pt_unpadded), ("nopad", pt_nopad)):
        if buf is not None and len(buf) > 0:
            r_ascii = gsmg_oracle.racha_imprimible(buf)
            pr = printable_ratio(buf)
            if r_ascii >= 24 or (len(buf) >= 16 and pr >= 0.85):
                return {"tipo": "ASCII_TEXT", "racha": r_ascii, "pr": round(pr, 4), "modo": modo, "pt": buf}

    # 3. EBCDIC cp037 / cp500 racha >= 24 or printable ratio >= 0.85
    target_p = pt_unpadded if pt_unpadded is not None else pt_nopad
    mode_tag = "unpadded" if pt_unpadded is not None else "nopad"
    for enc_name in ("cp037", "cp500"):
        try:
            ebcdic_dec = target_p.decode(enc_name, errors="ignore").encode("latin1")
            r_eb = gsmg_oracle.racha_imprimible(ebcdic_dec)
            pr_eb = printable_ratio(ebcdic_dec)
            if r_eb >= 24 or (len(ebcdic_dec) >= 16 and pr_eb >= 0.85):
                return {
                    "tipo": f"EBCDIC_{enc_name.upper()}_TEXT",
                    "racha": r_eb,
                    "pr": round(pr_eb, 4),
                    "modo": mode_tag,
                    "pt": target_p,
                }
        except Exception:
            pass
    return None


def eval_passphrase_with_kdf(ct_raw: bytes, pw: bytes, kdf_spec: str) -> dict | None:
    salt = ct_raw[8:16]
    if kdf_spec == "evp_sha256":
        key, iv = evp_bytes_to_key(pw, salt, "sha256")
    elif kdf_spec == "evp_md5":
        key, iv = evp_bytes_to_key(pw, salt, "md5")
    elif kdf_spec == "evp_sha512":
        key, iv = evp_bytes_to_key(pw, salt, "sha512")
    elif kdf_spec == "pbkdf2_10000_sha256":
        key, iv = pbkdf2_kdf(pw, salt, "sha256", 10000)
    elif kdf_spec == "pbkdf2_140_sha256":
        key, iv = pbkdf2_kdf(pw, salt, "sha256", 140)
    elif kdf_spec == "pbkdf2_10000_sha512":
        key, iv = pbkdf2_kdf(pw, salt, "sha512", 10000)
    else:
        raise ValueError(f"Unknown KDF spec: {kdf_spec}")
    return evaluate_key_iv(ct_raw, key, iv)


def run_mandatory_controls() -> None:
    print("=== [0] MANDATORY POSITIVE & ABLATION CONTROLS ===")
    assert len(CTRL_PT64) == 64

    # Ctrl 1a / 1b
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    assert res_p2 is not None and res_p2["racha"] == 648, f"Ctrl 1a failed: {res_p2}"

    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode(), md="sha256"
    )
    assert res_p32 is not None and res_p32["racha"] == 447, f"Ctrl 1b failed: {res_p32}"
    print(f"  [CTRL 1a/1b PASS] ct_phase2 racha={res_p2['racha']} | ct_phase32 racha={res_p32['racha']}")

    # Ctrl 2: EVP Roundtrip (sha256, md5, sha512) with b"SalPhaseIon"
    evp_cts = {}
    for md in ("sha256", "md5", "sha512"):
        salt = os.urandom(8)
        k, iv = evp_bytes_to_key(b"SalPhaseIon", salt, md)
        ct = encrypt_openssl_salted(CTRL_PT64, k, iv, salt)
        evp_cts[md] = ct
        pt_np = gsmg_oracle.decrypt_aes_cbc(ct[16:], k, iv)
        pt_unp = gsmg_oracle.unpad_pkcs7(pt_np)
        assert pt_unp == CTRL_PT64 and gsmg_oracle.racha_imprimible(pt_unp) >= 24, f"Ctrl 2 {md} failed"
    print("  [CTRL 2 PASS] EVP_BytesToKey roundtrip (sha256, md5, sha512) with b'SalPhaseIon' OK")

    # Ctrl 3: PBKDF2-10000 Roundtrip (sha256, sha512) with b"GSMGIO"
    pbkdf2_cts = {}
    for md in ("sha256", "sha512"):
        salt = os.urandom(8)
        k, iv = pbkdf2_kdf(b"GSMGIO", salt, md, 10000)
        ct = encrypt_openssl_salted(CTRL_PT64, k, iv, salt)
        pbkdf2_cts[md] = ct
        res = eval_passphrase_with_kdf(ct, b"GSMGIO", f"pbkdf2_10000_{md}")
        assert res is not None and res["pt"] == CTRL_PT64, f"Ctrl 3 {md} failed"
    print("  [CTRL 3 PASS] PBKDF2-10000 roundtrip (sha256, sha512) with b'GSMGIO' OK")

    # Abl 1: Case-Sensitivity on Ctrl 2 (b"salphaseion", b"SALPHASEION" must FAIL)
    for md, ct in evp_cts.items():
        for wrong_pw in (b"salphaseion", b"SALPHASEION"):
            res_abl = eval_passphrase_with_kdf(ct, wrong_pw, f"evp_{md}")
            assert res_abl is None or res_abl.get("racha", 0) < 24, f"Abl 1 failed on {md} {wrong_pw}"
    print("  [ABL 1 PASS] Case-sensitivity verified: b'salphaseion' & b'SALPHASEION' fail on b'SalPhaseIon' CTs")

    # Abl 2: KDF-Mismatch on Ctrl 3 (EVP_BytesToKey must FAIL on PBKDF2 CTs)
    for md, ct in pbkdf2_cts.items():
        res_abl2 = eval_passphrase_with_kdf(ct, b"GSMGIO", f"evp_{md}")
        assert res_abl2 is None or res_abl2.get("racha", 0) < 24, f"Abl 2 failed on {md}"
    print("  [ABL 2 PASS] KDF-mismatch verified: EVP_BytesToKey fails on PBKDF2-10000 CTs")


def load_hj_matrix() -> dict:
    with open(os.path.join(BASE_DIR, "hj_content_matrix.js"), "r", encoding="utf-8") as f:
        txt = f.read()
    m = re.search(r"export const MATRIX = (\{.*\});", txt)
    assert m is not None, "Failed to parse MATRIX from hj_content_matrix.js"
    mat = json.loads(m.group(1))
    assert mat["grid"] == GENESIS_14X14
    assert [list(x) for x in spiral_indices(14, 14, False)] == mat["spiral"]
    return mat


def build_html_js_artifacts(dbbi: str) -> tuple[list[str], list[bytes]]:
    str_arts: list[str] = []
    byte_arts: list[bytes] = []

    # 1. Tag counts of gsmg_home.html & theseedisplanted.html
    home_counts = ["9", "6", "4", "3", "0", "1"]
    home_extras = ["62", "943", "944", "36728", "36720"]
    seed_counts = ["8", "1", "1", "2"]
    seed_extras = ["21", "25", "856"]
    for sep in ("", ",", "-", "_", ":", "/", " "):
        str_arts.append(sep.join(home_counts))
        str_arts.append(sep.join(seed_counts))
        str_arts.append(sep.join(home_counts + home_extras))
        str_arts.append(sep.join(seed_counts + seed_extras))
        str_arts.append(sep.join(home_extras))
        str_arts.append(sep.join(seed_extras))
        str_arts.append(f"{''.join(home_counts)}{sep}{''.join(seed_counts)}")
        str_arts.append(f"{''.join(seed_counts)}{sep}{''.join(home_counts)}")
    for x in home_extras + seed_extras:
        str_arts.append(x)

    # 2. SHA-256 hashes (64-hex, 32B digest, 16/32-char prefix) of source files
    for rel in ("gsmg_home.html", "theseedisplanted.html", "script1_gsmg_home.js", "gsmg_repo/puzzle.png"):
        with open(os.path.join(BASE_DIR, rel), "rb") as f:
            raw_bytes = f.read()
        dig = hashlib.sha256(raw_bytes).digest()
        hx = dig.hex()
        byte_arts.append(dig)
        str_arts.extend([hx, hx[:16], hx[:32]])
        if not rel.endswith(".png"):
            dig_s = hashlib.sha256(raw_bytes.strip()).digest()
            hx_s = dig_s.hex()
            byte_arts.append(dig_s)
            str_arts.extend([hx_s, hx_s[:16], hx_s[:32]])

    # 3. dbbi 7x13 & 13x7 CCW spiral strings (raw a..i, 0..8, 1..9)
    g7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    g13 = [dbbi[r * 7 : (r + 1) * 7] for r in range(13)]
    sp7 = "".join(g7[r][c] for r, c in spiral_indices(7, 13, False))
    sp13 = "".join(g13[r][c] for r, c in spiral_indices(13, 7, False))
    for sp in (sp7, sp7[::-1], sp13, sp13[::-1]):
        str_arts.append(sp)
        str_arts.append("".join(str(ord(ch) - 97) for ch in sp))
        str_arts.append("".join(str(ord(ch) - 96) for ch in sp))

    # 4. dbbi pair-indexing (45-pair & 42-pair, 0..8 & 1..9, char-level & line-level)
    pairs45 = [dbbi[i : i + 2] for i in range(0, 90, 2)]
    pairs42, _ = extract_pairs42_and_loose(dbbi)
    src_texts = {}
    for rel in ("theseedisplanted.html", "gsmg_home.html", "script1_gsmg_home.js", "sopa_salphaseion_cruda.txt"):
        with open(os.path.join(BASE_DIR, rel), "r", encoding="utf-8") as f:
            src_texts[rel] = f.read()

    for pname, pairs in (("p45", pairs45), ("p42", pairs42)):
        for offset in (0, 1):
            num_pairs = [(ord(a) - 97 + offset, ord(b) - 97 + offset) for a, b in pairs]
            for rel, txt in src_texts.items():
                n = len(txt)
                lines = txt.splitlines()
                # Char-level: 10*d1+d2, 9*d1+d2, cumulative
                ext_10 = "".join(txt[(d1 * 10 + d2) % n] for d1, d2 in num_pairs)
                ext_9 = "".join(txt[(d1 * 9 + d2) % n] for d1, d2 in num_pairs)
                pos, ext_cum = 0, []
                for d1, d2 in num_pairs:
                    pos = (pos + d1 * 10 + d2) % n
                    ext_cum.append(txt[pos])
                str_arts.extend([ext_10, ext_9, "".join(ext_cum)])
                # Line-level: lines[d1 % len][d2 % len(line)] and direct in-bounds
                ext_line_mod, ext_line_dir = [], []
                for d1, d2 in num_pairs:
                    ln = lines[d1 % len(lines)]
                    if ln:
                        ext_line_mod.append(ln[d2 % len(ln)])
                    if d1 < len(lines) and d2 < len(lines[d1]):
                        ext_line_dir.append(lines[d1][d2])
                if ext_line_mod:
                    str_arts.append("".join(ext_line_mod))
                if ext_line_dir:
                    str_arts.append("".join(ext_line_dir))

    return str_arts, byte_arts


def generate_candidates(dbbi: str) -> tuple[list[bytes], dict[str, int]]:
    seps = ("", " ", "-", "_", ":", "/", "\n")
    base_strings: list[str] = list(EXACT_TOKENS) + list(SOURCE_STRINGS)

    # Cross-joins of all 39 exact tokens
    for a in EXACT_TOKENS:
        for b in EXACT_TOKENS:
            for sep in seps:
                base_strings.append(f"{a}{sep}{b}")

    # Cross-joins of 16 source-derived strings with canonical core tokens
    core_join = [
        "GSMGIO", "gsmgio", "GSMG.IO", "gsmg.io", "GSMG", "gsmg",
        "SalPhaseIon", "salphaseion", "CosmicDuality", "cosmicduality",
        "TheSeedIsPlanted", "theseedisplanted", "MatrixSumList", "matrixsumlist",
        "ThisPassword", "thispassword", "Enter", "enter", "HASHTHETEXT", "hashthetext",
    ]
    for s in SOURCE_STRINGS:
        for c in core_join:
            for sep in seps:
                base_strings.append(f"{s}{sep}{c}")
                base_strings.append(f"{c}{sep}{s}")

    html_strs, html_bytes = build_html_js_artifacts(dbbi)
    base_strings.extend(html_strs)
    unique_strs = list(dict.fromkeys(base_strings))

    seen: set[bytes] = set()
    all_pws: list[bytes] = []

    def add_pw(b: bytes) -> None:
        if b not in seen:
            seen.add(b)
            all_pws.append(b)

    for s in unique_strs:
        raw_b = s.encode("utf-8")
        add_pw(raw_b)
        add_pw(hashlib.sha256(raw_b).hexdigest().encode("ascii"))
        add_pw(hashlib.sha256(raw_b).digest())

    for b in html_bytes:
        add_pw(b)

    stats = {
        "exact_tokens": len(EXACT_TOKENS),
        "source_strings": len(SOURCE_STRINGS),
        "html_js_artifacts_raw": len(html_strs) + len(html_bytes),
        "unique_base_strings": len(unique_strs),
        "total_passphrases": len(all_pws),
    }
    return all_pws, stats


def _worker_eval(args: tuple[bytes, str, list[bytes], str]) -> tuple[int, list[dict]]:
    ct_raw, ct_label, pw_chunk, kdf_spec = args
    hits: list[dict] = []
    for pw in pw_chunk:
        res = eval_passphrase_with_kdf(ct_raw, pw, kdf_spec)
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
                    "pr": res.get("pr"),
                    "wallet": res.get("wallet"),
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
    chunk_size: int,
) -> tuple[int, list[dict]]:
    tasks = [(ct_raw, ct_label, pws[i : i + chunk_size], kdf_spec) for i in range(0, len(pws), chunk_size)]
    total_evals = 0
    all_hits: list[dict] = []
    for n_eval, hits in pool.map(_worker_eval, tasks):
        total_evals += n_eval
        all_hits.extend(hits)
    return total_evals, all_hits


def main() -> None:
    t0 = time.perf_counter()
    run_mandatory_controls()
    load_hj_matrix()

    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        dbbi = f.read().strip()[:91]
    assert len(dbbi) == 91 and "o" not in dbbi

    print("\n=== [A] CANDIDATE KEY FAMILIES ===")
    all_pws, stats = generate_candidates(dbbi)
    for k, v in stats.items():
        print(f"  {k}: {v}")

    targets = [(name, load_ct(name)) for name in TARGET_CTS]
    kdf_specs = (
        ("evp_sha256", 2000),
        ("evp_md5", 2000),
        ("evp_sha512", 2000),
        ("pbkdf2_140_sha256", 1000),
        ("pbkdf2_10000_sha256", 250),
        ("pbkdf2_10000_sha512", 250),
    )

    print("\n=== [B] MULTI-KDF & ORACLE EVALUATION ===")
    workers = min(16, os.cpu_count() or 4)
    total_evals = 0
    all_hits: list[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for ct_label, ct_raw in targets:
            for kdf_spec, csize in kdf_specs:
                n, hits = run_parallel_sweep(pool, ct_raw, ct_label, all_pws, kdf_spec, csize)
                total_evals += n
                all_hits.extend(hits)
                print(f"  {ct_label} | {kdf_spec}: {n} evals, {len(hits)} hits")

    elapsed = time.perf_counter() - t0
    print("\n=== SUMMARY ===")
    print(f"Total AES/KDF evaluations: {total_evals}")
    print(f"Total hits: {len(all_hits)}")
    print(f"Elapsed: {elapsed:.2f}s")
    for h in all_hits:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
