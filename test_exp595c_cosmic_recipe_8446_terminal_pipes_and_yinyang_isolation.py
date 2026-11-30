"""
EXP 595C: The Cosmic Duality Recipe (#8446) — Terminal Pipe Glue (`shabef` + `enter` +
          `shabefanstoo`), OpenSSL `-pbkdf2`, Per-Ingredient SHA-256 / `xxd -r -p`
          Chaining, 32-Byte Digest XOR-Folding, and Structural `yinyang` Isolation
          across `ct_cosmic.txt`, `ct_salphaseion.txt`, and `ct_p32_trailing.txt`.

  [0] Controls & Ablations (`/strict-compliance`):
      - Real OpenSSL controls: `ct_phase2` (648), `ct_phase3` (4090), `ct_phase32` (447)
      - Exact 161-byte H8 bit-reversed + byte-reversed decode of post `#8446`
      - Genesis 14x14 structural invariants (`det=-86`, `trace=7`, `86/86`, `101/95`, `479/484`)
      - Synthetic PBKDF2-10000 / PBKDF2-1 / EVP / `sha256sum` / `xxd` / XOR-fold / raw `-K` controls + ablations
  [1] Forensic Audit of Existing Cosmic Scripts (`exp362`, `exp408`, `exp418`) & `#8446` 7/8 Slots
  [2] Deterministic Candidate Generation (Terminal Pipe Glue + Structural `yinyang` Projections)
  [3] Parallel Direct SECP256K1 Check on All 32-Byte Buffers + Multi-KDF Parallel Cryptographic
      Oracle across `ct_cosmic.txt`, `ct_salphaseion.txt`, and `ct_p32_trailing.txt`.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

TARGET_CTS = ("ct_cosmic.txt", "ct_salphaseion.txt", "ct_p32_trailing.txt")

PHASE2_ANS = "causality"
PHASE31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

H8_8446_BITS = (
    "00100110 10100110 11001110 10010110 10110110 "
    "11110110 01001110 00001110 10011110 10000110 "
    "11101110 10000110 10100110 01101110 10010110 "
    "11100110 10100110 10101110 01001110 00101110 "
    "10000110 11001110 10010110 00001110 10100110 "
    "00101110 11001110 00101110 11001110 10000110 "
    "00110110 10011110 01001110 10100110 01101110 "
    "00101110 10010110 11100110 01110110 10010110 "
    "10100110 10100110 11001110 00101110 11110110 "
    "01110110 10100110 01001110 10101110 11110110 "
    "10011110 00101110 10101110 01000110 11001110 "
    "10100110 10011110 10100110 01001110 10101110 "
    "11110110 10011110 01100110 11110110 00101110 "
    "01110110 11110110 01001110 01100110 01110110 "
    "10010110 11001110 00101110 10010110 00100110 "
    "01001110 11110110 11101110 11001110 11001110 "
    "10000110 00001110 10100110 00010110 00101110 "
    "10011110 10000110 11101110 10000110 10100110 "
    "01101110 10010110 11100110 00101110 01110110 "
    "11110110 11101110 10100110 11101110 11100110 "
    "01110110 10000110 10011110 01110110 10010110 "
    "10011110 10100110 11000110 10010110 11110110 "
    "00010110 11000110 10010110 00010110 11000110 "
    "01001110 10000110 10100110 01001110 11110110 "
    "01100110 10100110 01000110 11001110 00100110 "
    "01001110 11110110 11101110 00101110 11001110 "
    "10000110 00110110 00101110 11001110 10010110 "
    "00110110 10110110 10101110 11001110 00011110 "
    "10010110 01001110 00101110 10000110 10110110 "
    "11001110 10100110 10110110 10010110 01001110 "
    "00001110 10100110 10101110 00110110 01000110 "
    "11101110 11110110 00110110 00110110 10100110 "
    "10011110"
)

H8_EXPECTED = (
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang"
    "wewontgiveawaythepassworditsinfrontofyoureyesbutyourenotseeingit"
    "verylaststepisatruegiveawaypromised"
)

H8_8_SLOTS = (
    "yellowblueprimes",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yinyang",
    "wewontgiveawaythepassword",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "verylaststepisatruegiveaway",
    "promised",
)

CTRL_PT64 = b"GSMG_EXP595C_COSMIC_8446_TERMINAL_PIPE_PBKDF2_POSITIVE_CTRL_64B!"


class TeeLogger:
    """Duplicates stdout to a UTF-8 log file while keeping console output."""

    def __init__(self, path: Path):
        self.terminal = sys.stdout
        self.log = path.open("w", encoding="utf-8")

    def write(self, msg: str) -> None:
        self.terminal.write(msg)
        self.log.write(msg)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()

    def close(self) -> None:
        self.log.close()


def load_ct(name: str) -> bytes:
    """Loads an OpenSSL Salted__ ciphertext (raw or base64)."""
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def sha256_hex(data: str | bytes) -> str:
    b = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(b).hexdigest()


def sha256_raw(data: str | bytes) -> bytes:
    b = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(b).digest()


def xor32_fold(digests: list[bytes]) -> bytes:
    """Order-independent XOR fold of 32-byte SHA-256 digests."""
    acc = bytearray(32)
    for d in digests:
        for i in range(32):
            acc[i] ^= d[i]
    return bytes(acc)


def evp_bytes_to_key(pw: bytes, salt: bytes, md: str = "sha256") -> tuple[bytes, bytes]:
    """OpenSSL EVP_BytesToKey (1 iteration, md5/sha256/sha512) -> 32B key, 16B IV."""
    dg = getattr(hashlib, md)
    d = b""
    out = b""
    while len(out) < 48:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]


def pbkdf2_key_iv(pw: bytes, salt: bytes, md: str = "sha256", iters: int = 10000) -> tuple[bytes, bytes]:
    """OpenSSL -pbkdf2 KDF -> 32B key, 16B IV."""
    dk = hashlib.pbkdf2_hmac(md, pw, salt, iters, 48)
    return dk[:32], dk[32:48]


def encrypt_openssl_salted(pt: bytes, key: bytes, iv: bytes, salt: bytes) -> bytes:
    """Creates a canonical OpenSSL Salted__ AES-256-CBC blob for controls."""
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    enc = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).encryptor()
    return b"Salted__" + salt + enc.update(padded) + enc.finalize()


def _build_ebcdic_re(enc: str) -> re.Pattern[bytes]:
    ok = [
        b
        for b in range(256)
        if (lambda s: len(s) == 1 and (32 <= ord(s) <= 126 or ord(s) in (9, 10, 13)))(
            bytes([b]).decode(enc, errors="ignore")
        )
    ]
    cls = b"".join(re.escape(bytes([b])) for b in ok)
    return re.compile(rb"[" + cls + rb"]{24,}")


ASCII_STREAK_RE = re.compile(rb"[\x20-\x7e\t\r\n]{24,}")
WIF_RE = re.compile(rb"^[5KL][1-9A-HJ-NP-Za-km-z]{49,52}$")
EB037_STREAK_RE = _build_ebcdic_re("cp037")
EB500_STREAK_RE = _build_ebcdic_re("cp500")


def is_valid_wif(buf: bytes) -> bool:
    """Checks strict Base58Check WIF syntax on candidate plaintext."""
    if not WIF_RE.match(buf):
        return False
    alphabet = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    n = 0
    for b in buf:
        n = n * 58 + alphabet.index(b)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    if len(raw) < 5:
        return False
    chk = hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4]
    return raw[-4:] == chk and raw[0] == 0x80


def evaluate_key_iv(
    ct_raw: bytes, key: bytes, iv: bytes, check_all_unp_secp: bool = False
) -> dict | None:
    """Fast C-regex + strict oracle evaluation: SECP256K1, WIF, ASCII, EBCDIC, low-entropy."""
    if len(ct_raw) < 32 or not ct_raw.startswith(b"Salted__"):
        return None
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_raw[16:], key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)

    # 1. Valid PKCS#7 branch (~1/256 random rate)
    if pt_unpadded is not None:
        if len(pt_unpadded) >= 32:
            offs = (
                range(len(pt_unpadded) - 31)
                if (len(pt_unpadded) <= 80 or check_all_unp_secp)
                else sorted({0, 32, len(pt_unpadded) - 32})
            )
            for off in offs:
                ok, wallet = gsmg_oracle.check_secp256k1_privkey(pt_unpadded[off : off + 32])
                if ok:
                    return {
                        "tipo": "SECP256K1_HIT",
                        "wallet": wallet,
                        "modo": "unpadded",
                        "offset": off,
                        "pt": pt_unpadded,
                    }
        stripped = pt_unpadded.strip()
        if is_valid_wif(stripped):
            return {"tipo": "WIF_HIT", "modo": "unpadded", "racha": len(stripped), "pt": pt_unpadded}
        m_asc = ASCII_STREAK_RE.search(pt_unpadded)
        pr = sum(32 <= b <= 126 or b in (9, 10, 13) for b in pt_unpadded) / max(1, len(pt_unpadded))
        if m_asc or (len(pt_unpadded) >= 16 and pr >= 0.85):
            r_asc = gsmg_oracle.racha_imprimible(pt_unpadded)
            return {"tipo": "ASCII_TEXT", "modo": "unpadded", "racha": r_asc, "pr": round(pr, 4), "pt": pt_unpadded}
        for enc_name, eb_re in (("CP037", EB037_STREAK_RE), ("CP500", EB500_STREAK_RE)):
            m_eb = eb_re.search(pt_unpadded)
            if m_eb:
                return {"tipo": f"EBCDIC_{enc_name}", "modo": "unpadded", "racha": len(m_eb.group(0)), "pt": pt_unpadded}
        if len(pt_unpadded) >= 32:
            ent = gsmg_oracle.entropia_shannon(pt_unpadded)
            umbral_ent = min(6.8, math.log2(len(pt_unpadded)) - 0.8)
            if ent < umbral_ent:
                return {"tipo": "BAJA_ENTROPIA", "modo": "unpadded", "entropia": round(ent, 4), "pt": pt_unpadded}

    # 2. Fast C-regex checks on -nopad buffer
    m_np = ASCII_STREAK_RE.search(pt_nopad)
    if m_np:
        r_np = gsmg_oracle.racha_imprimible(pt_nopad)
        return {"tipo": "ASCII_TEXT", "modo": "nopad", "racha": r_np, "pt": pt_nopad}
    if pt_nopad[:1] in (b"5", b"K", b"L"):
        cand_wif = pt_nopad[:52].rstrip(b"\x00 \r\n")
        if is_valid_wif(cand_wif):
            return {"tipo": "WIF_HIT", "modo": "nopad", "racha": len(cand_wif), "pt": pt_nopad}
    for enc_name, eb_re in (("CP037", EB037_STREAK_RE), ("CP500", EB500_STREAK_RE)):
        m_eb = eb_re.search(pt_nopad)
        if m_eb:
            return {"tipo": f"EBCDIC_{enc_name}", "modo": "nopad", "racha": len(m_eb.group(0)), "pt": pt_nopad}

    return None


def eval_passphrase_kdf(
    ct_raw: bytes, pw: bytes, kdf_spec: str, check_all_unp_secp: bool = False
) -> dict | None:
    """Evaluates a passphrase under an OpenSSL KDF spec against a Salted__ ciphertext."""
    salt = ct_raw[8:16]
    if kdf_spec == "evp_sha256":
        key, iv = evp_bytes_to_key(pw, salt, "sha256")
    elif kdf_spec == "evp_md5":
        key, iv = evp_bytes_to_key(pw, salt, "md5")
    elif kdf_spec == "evp_sha512":
        key, iv = evp_bytes_to_key(pw, salt, "sha512")
    elif kdf_spec == "pbkdf2_1_sha256":
        key, iv = pbkdf2_key_iv(pw, salt, "sha256", 1)
    elif kdf_spec == "pbkdf2_1_md5":
        key, iv = pbkdf2_key_iv(pw, salt, "md5", 1)
    elif kdf_spec == "pbkdf2_10000_sha256":
        key, iv = pbkdf2_key_iv(pw, salt, "sha256", 10000)
    elif kdf_spec == "pbkdf2_10000_md5":
        key, iv = pbkdf2_key_iv(pw, salt, "md5", 10000)
    elif kdf_spec == "pbkdf2_10000_sha512":
        key, iv = pbkdf2_key_iv(pw, salt, "sha512", 10000)
    elif kdf_spec == "pbkdf2_2048_sha256":
        key, iv = pbkdf2_key_iv(pw, salt, "sha256", 2048)
    elif kdf_spec == "raw_sha256_saltsalt":
        key = pw if len(pw) == 32 else sha256_raw(pw)
        iv = salt + salt
    elif kdf_spec == "raw_sha256_md5":
        key = pw if len(pw) == 32 else sha256_raw(pw)
        iv = hashlib.md5(pw).digest()
    else:
        raise ValueError(f"Unknown KDF spec: {kdf_spec}")
    return evaluate_key_iv(ct_raw, key, iv, check_all_unp_secp=check_all_unp_secp)


def compute_structural_facts() -> dict[str, object]:
    """Computes Genesis 14x14 and SalPhaseIon numerical facts directly from workspace files."""
    import numpy as np

    g_chars: list[str] = json.loads((BASE_DIR / "tablero_genesis_14x14.json").read_text(encoding="utf-8"))
    flat = "".join(g_chars)
    assert len(g_chars) == 14 and len(flat) == 196

    mat = [[1 if ch in ("K", "B") else 0 for ch in row] for row in g_chars]
    row_sums = [sum(r) for r in mat]
    col_sums = [sum(mat[r][c] for r in range(14)) for c in range(14)]
    msl_dec = "".join(map(str, row_sums + col_sums))
    assert msl_dec == "6108766549978798108108736759668"

    arr = np.array(mat, dtype=np.int64)
    det_g = round(float(np.linalg.det(arr.astype(float))))
    tr_g = int(np.trace(arr))
    antitr_g = int(np.trace(np.fliplr(arr)))
    assert det_g == -86 and tr_g == 7

    cnt_k, cnt_w, cnt_f, cnt_b, cnt_y = (flat.count(ch) for ch in ("K", "W", "F", "B", "Y"))
    assert (cnt_k, cnt_w, cnt_f, cnt_b, cnt_y) == (86, 85, 1, 15, 9)

    js_txt = (BASE_DIR / "hj_content_matrix.js").read_text(encoding="utf-8")
    m_start = js_txt.find("export const MATRIX = ") + len("export const MATRIX = ")
    mat_obj = json.loads(js_txt[m_start:].strip().rstrip(";"))
    spiral = mat_obj["spiral"]
    primes: list[int] = []
    cand = 2
    while len(primes) < 24:
        if all(cand % p != 0 for p in primes if p * p <= cand):
            primes.append(cand)
        cand += 1
    colored_seq = [g_chars[r][c] for r, c in spiral if g_chars[r][c] in ("B", "Y")]
    assert len(colored_seq) == 24
    y_sum = sum(primes[i] for i, ch in enumerate(colored_seq) if ch == "Y")
    b_sum = sum(primes[i] for i, ch in enumerate(colored_seq) if ch == "B")
    assert (y_sum, b_sum) == (479, 484)

    soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, _, _, _, _ = soup.split("z")
    dbbi, faed = p0[:91], p0[195:]
    d_vals = [ord(c) - 96 for c in dbbi]
    f_vals = [ord(c) - 96 for c in faed]
    d_rsums = [sum(d_vals[r * 13 : (r + 1) * 13]) for r in range(7)]
    d_csums = [sum(d_vals[r * 13 + c] for r in range(7)) for c in range(13)]
    dbbi_msl = "".join(map(str, d_rsums + d_csums))
    assert dbbi_msl == "5565686049636228384237243315343539263338"
    assert sum(d_vals) == 422 and sum(f_vals) == 3079

    return {
        "det": det_g,
        "trace": tr_g,
        "antitrace": antitr_g,
        "ones": int(arr.sum()),
        "zeros": int(arr.size - arr.sum()),
        "counts": (cnt_k, cnt_w, cnt_f, cnt_b, cnt_y),
        "msl_dec": msl_dec,
        "dbbi_msl": dbbi_msl,
        "dbbi_sum": sum(d_vals),
        "faed_sum": sum(f_vals),
        "ybp_sums": (y_sum, b_sum),
    }


def section0_controls_and_ablations(facts: dict[str, object]) -> None:
    """[0] Positive & ablation controls (/strict-compliance)."""
    print("=" * 94)
    print("=== [0] POSITIVE & ABLATION CONTROLS (/strict-compliance) ===")
    print("=" * 94)

    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha256_hex(PHASE2_ANS).encode(), md="sha256")
    r3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), PHASE31_HASH.encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), sha256_hex(PHASE32_ANS).encode(), md="sha256")
    assert r2 and r2["racha"] == 648
    assert r3 and r3["racha"] == 4090
    assert r32 and r32["racha"] == 447
    print(f"  [CTRL 1 PASS] ct_phase2={r2['racha']} | ct_phase3={r3['racha']} | ct_phase32={r32['racha']}")

    decoded_8446 = bytes(int(b[::-1], 2) for b in H8_8446_BITS.split())[::-1].decode("ascii")
    assert len(decoded_8446) == 161 and decoded_8446 == H8_EXPECTED
    ct_lens = {name: len(load_ct(name)) for name in TARGET_CTS}
    assert ct_lens == {"ct_cosmic.txt": 1344, "ct_salphaseion.txt": 96, "ct_p32_trailing.txt": 96}
    print(
        f"  [CTRL 2 PASS] #8446 H8 decode exact ({len(decoded_8446)}B, 0 spaces, 0 periods) | "
        f"CTs={ct_lens} | det={facts['det']} tr={facts['trace']} 1s/0s={facts['ones']}/{facts['zeros']}"
    )

    salt = b"595cCTRL"
    pipe_parts = ("479484", "6108766549978798108108736759668", "ciaobellao", "8698")
    pw_xor = xor32_fold([sha256_raw(p) for p in pipe_parts])
    pw_chain = sha256_hex("\n".join(sha256_hex(p) for p in pipe_parts) + "\n").encode("ascii")
    ctrl_blobs = {}
    for spec, pw in (
        ("pbkdf2_10000_sha256", pw_xor),
        ("pbkdf2_10000_md5", pw_chain),
        ("pbkdf2_1_sha256", pw_xor.hex().encode("ascii")),
        ("evp_sha256", pw_chain),
        ("raw_sha256_saltsalt", pw_xor),
    ):
        if spec.startswith("pbkdf2_"):
            _, it_s, md = spec.split("_")
            k, iv = pbkdf2_key_iv(pw, salt, md, int(it_s))
        elif spec == "raw_sha256_saltsalt":
            k, iv = pw, salt + salt
        else:
            k, iv = evp_bytes_to_key(pw, salt, spec.split("_")[1])
        blob = encrypt_openssl_salted(CTRL_PT64, k, iv, salt)
        res = eval_passphrase_kdf(blob, pw, spec)
        assert res is not None and res["pt"] == CTRL_PT64, f"CTRL 3 failed on {spec}"
        ctrl_blobs[spec] = (blob, pw)
    assert gsmg_oracle.check_secp256k1_privkey(b"\x00" * 32) == (False, None)
    assert gsmg_oracle.check_secp256k1_privkey(sha256_raw("exp595c_null")) == (False, None)
    # Synthetic WIF & EBCDIC cp037 positive controls
    payload_wif = b"\x80" + b"\x11" * 32
    chk_wif = hashlib.sha256(hashlib.sha256(payload_wif).digest()).digest()[:4]
    b58_alpha = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num_w = int.from_bytes(payload_wif + chk_wif, "big")
    wif_chars: list[str] = []
    while num_w > 0:
        num_w, rem = divmod(num_w, 58)
        wif_chars.append(b58_alpha[rem])
    wif_bytes = "".join(reversed(wif_chars)).encode("ascii")
    kw, ivw = pbkdf2_key_iv(b"wif_ctrl", salt, "sha256", 10000)
    res_wif = eval_passphrase_kdf(encrypt_openssl_salted(wif_bytes, kw, ivw, salt), b"wif_ctrl", "pbkdf2_10000_sha256")
    assert res_wif is not None and res_wif["tipo"] == "WIF_HIT"
    eb_bytes = "GSMG_EBCDIC_CONTROL_VERIFICATION_36CHARS".encode("cp037")
    res_eb = eval_passphrase_kdf(encrypt_openssl_salted(eb_bytes, kw, ivw, salt), b"wif_ctrl", "pbkdf2_10000_sha256")
    assert res_eb is not None and res_eb["tipo"] == "EBCDIC_CP037"
    print("  [CTRL 3 PASS] PBKDF2-10000/1, EVP, raw -K, XOR-fold, sha256sum, WIF & EBCDIC roundtrips OK")

    assert eval_passphrase_kdf(ctrl_blobs["pbkdf2_10000_sha256"][0], pw_xor, "evp_sha256") is None
    assert eval_passphrase_kdf(ctrl_blobs["pbkdf2_10000_sha256"][0], pw_xor, "pbkdf2_1_sha256") is None
    pw_xor_mut = bytes([pw_xor[0] ^ 1]) + pw_xor[1:]
    assert eval_passphrase_kdf(ctrl_blobs["pbkdf2_10000_sha256"][0], pw_xor_mut, "pbkdf2_10000_sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha256_hex("causality\n").encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha256_hex("causality")[::-1].encode(), md="sha256") is None
    print("  [ABL 1-3 PASS] KDF mismatch, echo '\\n' quirk, XOR 1-bit flip, and reversal all fail cleanly")


def section1_audit_8446_and_scripts() -> None:
    """[1] Audits `#8446` exact slots and existing cosmic recipe scripts (`exp362`, `exp408`, `exp418`)."""
    print("\n" + "=" * 94)
    print("=== [1] AUDIT OF `#8446` SLOTS & EXISTING COSMIC SCRIPTS (`exp362`, `exp408`, `exp418`) ===")
    print("=" * 94)
    slot_lens = [len(s) for s in H8_8_SLOTS]
    print(f"  #8446 exact 161B H8 plaintext: {H8_EXPECTED}")
    print(f"  #8446 8 slots (sum={sum(slot_lens)}): {list(zip(H8_8_SLOTS, slot_lens))}")
    print(
        "  #8446 7-slot view: 4 ingredients (16+13+26+7 = 62B) + 3 taunt phrases "
        "(25 + 39 + 35 = 99B when 'verylaststepisatruegiveawaypromised' combined)"
    )

    for fname in (
        "experimento_362_receta_cosmica_maestra.py",
        "experimento_408_punto2_receta_cosmica_integrada.py",
        "experimento_418_log8446_literal_cosmic.py",
    ):
        txt = (BASE_DIR / fname).read_text(encoding="utf-8", errors="ignore")
        has_pbkdf2 = "pbkdf2" in txt.lower()
        has_xor = "^" in txt or "xor" in txt.lower()
        has_whole_sha = "hexdigest" in txt
        has_per_ing_sha = "for p in" in txt or "sha256_raw" in txt
        has_period_8446 = "promised." in txt
        print(
            f"  Audit {fname:52s}: lines={len(txt.splitlines()):3d} | "
            f"pbkdf2={has_pbkdf2} xor32={has_xor} whole_sha={has_whole_sha} "
            f"per_ing_sha={has_per_ing_sha} period_in_8446={has_period_8446}"
        )


def expand_terminal_pipe_glue(
    parts: tuple[str, ...],
    ultra_pws: set[bytes],
    tier1_pws: set[bytes],
    all_pws: set[bytes],
    secp_32b_pool: dict[bytes, str],
    add_ultra: bool = False,
    add_tier1: bool = False,
    compact: bool = False,
    full_seps: bool = False,
    label_prefix: str = "",
) -> None:
    """Applies Linux terminal pipeline glue (`join`, `echo \\n`, `sha256sum`, `xxd -r -p`, XOR-fold) to a tuple."""
    nonempty = tuple(p for p in parts if p != "")
    if not nonempty:
        return

    def emit(pw: bytes, t1: bool = False, u: bool = False) -> None:
        all_pws.add(pw)
        if t1:
            tier1_pws.add(pw)
        if u:
            ultra_pws.add(pw)

    # 1. Direct joins + whole-pipeline sha256 + echo \n quirk
    seps = ("", " ", "\n", "_") if full_seps else ("", " ")
    for sep in seps:
        joined = sep.join(nonempty)
        jb = joined.encode("utf-8")
        emit(jb, add_tier1 and sep in ("", " "), add_ultra and sep == "")
        h_hex = sha256_hex(jb).encode("ascii")
        h_raw = sha256_raw(jb)
        emit(h_hex, add_tier1, add_ultra and sep in ("", " "))
        if len(h_raw) == 32:
            secp_32b_pool.setdefault(h_raw, f"{label_prefix}:sha({sep!r})")
        if not compact or sep == "":
            emit(h_raw, add_tier1 and sep == "", add_ultra and sep == "")
            jb_nl = jb + b"\n"
            emit(sha256_hex(jb_nl).encode("ascii"), add_tier1 and sep == "", False)
        if not compact and sep in ("", " "):
            emit(jb_nl, False, False)
            emit(sha256_hex(h_hex).encode("ascii"), add_tier1 and sep == "", False)
            emit(h_hex.upper(), False, False)

    # 2. Per-ingredient SHA-256 chaining (`shabef` + `enter` + `shabefanstoo`)
    digs_raw = [sha256_raw(p) for p in nonempty]
    digs_hex = [d.hex() for d in digs_raw]
    hex_cat = "".join(digs_hex).encode("ascii")
    hex_nl = "\n".join(digs_hex).encode("ascii")
    raw_cat = b"".join(digs_raw)

    emit(sha256_hex(hex_cat).encode("ascii"), add_tier1, add_ultra)
    emit(sha256_hex(hex_nl).encode("ascii"), add_tier1, add_ultra)
    emit(sha256_hex(raw_cat).encode("ascii"), add_tier1, add_ultra)

    if not compact:
        emit(hex_cat, add_tier1, False)
        emit(hex_nl, add_tier1, False)
        emit(raw_cat, add_tier1, False)
        hex_nl_tr = ("\n".join(digs_hex) + "\n").encode("ascii")
        hex_sum_lines = ("\n".join(f"{h}  -" for h in digs_hex) + "\n").encode("ascii")
        emit(hex_nl_tr, False, False)
        emit(sha256_hex(hex_nl_tr).encode("ascii"), add_tier1, False)
        emit(hex_sum_lines, False, False)
        emit(sha256_hex(hex_sum_lines).encode("ascii"), False, False)
        emit(sha256_raw(hex_cat), False, False)
        emit(sha256_raw(raw_cat), False, False)
        raw_nl = b"\n".join(digs_raw)
        emit(sha256_hex(raw_nl).encode("ascii"), False, False)

        # `echo ... | sha256sum` per ingredient (with trailing \n)
        digs_raw_nl = [sha256_raw(p + "\n") for p in nonempty]
        digs_hex_nl = [d.hex() for d in digs_raw_nl]
        emit(sha256_hex("".join(digs_hex_nl)).encode("ascii"), False, False)
        emit(sha256_hex("\n".join(digs_hex_nl) + "\n").encode("ascii"), False, False)

        # Progressive chaining: h_k = sha256(h_{k-1} + p_k)
        cur_hex = digs_hex[0]
        cur_raw = digs_raw[0]
        for p in nonempty[1:]:
            cur_hex = sha256_hex(cur_hex + p)
            cur_raw = sha256_raw(cur_raw + p.encode("utf-8"))
        emit(cur_hex.encode("ascii"), add_tier1, False)
        emit(sha256_hex(cur_raw).encode("ascii"), add_tier1, False)

    # 3. Order-independent XOR-folding of 32-byte SHA-256 digests
    xfold = xor32_fold(digs_raw)
    emit(xfold, add_tier1, add_ultra)
    emit(xfold.hex().encode("ascii"), add_tier1, add_ultra)
    emit(sha256_hex(xfold.hex()).encode("ascii"), add_tier1, add_ultra)
    secp_32b_pool.setdefault(xfold, f"{label_prefix}:xor32")

    if not compact:
        emit(xfold.hex().upper().encode("ascii"), False, False)
        emit(sha256_hex(xfold).encode("ascii"), add_tier1, False)
        digs_raw_nl = [sha256_raw(p + "\n") for p in nonempty]
        xfold_nl = xor32_fold(digs_raw_nl)
        emit(xfold_nl, False, False)
        emit(xfold_nl.hex().encode("ascii"), False, False)
        secp_32b_pool.setdefault(xfold_nl, f"{label_prefix}:xor32_nl")
        if "" in parts and len(nonempty) < len(parts):
            xfold_empty = xor32_fold(digs_raw + [sha256_raw(b"")])
            emit(xfold_empty, False, False)
            emit(xfold_empty.hex().encode("ascii"), False, False)
            secp_32b_pool.setdefault(xfold_empty, f"{label_prefix}:xor32_empty")


def build_candidate_pools() -> tuple[list[bytes], list[bytes], list[bytes], dict[bytes, str], dict[str, int]]:
    """[2] Builds Ultra, Tier-1 (PBKDF2-10000), and Full (Fast KDFs) passphrase pools."""
    ybp_core = ["479484", "479", "484", "479_484", "484479", "963", "25", "52"]
    ybp_extra = ["159", "915", "24", "2476", "143157", "157143", "51923711131723", "yellowblueprimes"]
    ybp_all = ybp_core + ybp_extra

    msl_core = [
        "6108766549978798108108736759668",
        "422",
        "3079",
        "3501",
        "5565686049636228384237243315343539263338",
    ]
    msl_extra = [
        "matrixsumlist",
        "610876654997879",
        "8108108736759668",
        "06100807060605040909070807090810081008070306070509060608",
    ]
    msl_all = msl_core + msl_extra

    ciao_all = ["ciaobellao", "BellaCiao", "ciaobella"]
    thispw_all = ["heisenbergsuncertaintyprinciple", "salphaseion", "cosmicduality"]

    yy_all = [
        "77", "-86", "86", "8686", "8698", "86110", "9898", "10195", "95101",
        "8685", "86851", "78", "867", "7-86", "01", "10",
        "yinyang", "YinYang", "yingyang", "taijitu", "Taijitu",
        "theunityofopposites", "TheUnityOfOpposites",
        "thetwowhoareone", "TheTwoWhoAreOne",
        "ardhanarishvara", "Ardhanarishvara", "shakti", "Shakti", "gnosis", "Gnosis", "",
    ]
    yy_core = [
        "77", "-86", "86", "8686", "8698", "86110", "9898", "10195", "01", "10",
        "yinyang", "taijitu", "theunityofopposites", "thetwowhoareone",
        "ardhanarishvara", "shakti", "gnosis", "",
    ]
    yy_fast = ["77", "-86", "86", "8686", "8698", "86110", "9898", "10195", "01", "10", "yinyang", "taijitu", ""]

    ultra_pws: set[bytes] = set()
    tier1_pws: set[bytes] = set()
    all_pws: set[bytes] = set()
    secp_32b: dict[bytes, str] = {}

    # A. Canonical 4-slot anchor (`479484`, `610876...`, `lw`, all 32 `yinyang` forms)
    for lw in ("ciaobellao", "jacquefrescogiveitjustonesecond", "lastwordsbeforearchichoice", "BellaCiao", "ciaobella"):
        for yy in yy_all:
            is_core_lw = lw in ("ciaobellao", "jacquefrescogiveitjustonesecond")
            is_t1 = is_core_lw and (yy in yy_core)
            is_u = (lw == "ciaobellao") and (yy in yy_fast)
            expand_terminal_pipe_glue(
                ("479484", "6108766549978798108108736759668", lw, yy),
                ultra_pws, tier1_pws, all_pws, secp_32b,
                add_ultra=is_u, add_tier1=is_t1, compact=not is_core_lw, full_seps=(lw == "ciaobellao"),
                label_prefix=f"4slot:{lw[:8]}:{yy or 'EMPTY'}",
            )

    # B. `ybp_all` x `msl_all` x `lw` x `yy_fast`
    for ybp in ybp_all:
        for msl in msl_all:
            for lw in ("ciaobellao", "jacquefrescogiveitjustonesecond", "BellaCiao", "ciaobella"):
                if (ybp not in ybp_core or msl not in msl_core) and lw not in ("ciaobellao", "jacquefrescogiveitjustonesecond"):
                    continue
                yy_set = yy_fast if (ybp in ybp_core and msl in msl_core and lw == "ciaobellao") else ("86", "8686", "-86", "77", "8698", "86110", "9898", "10195", "01", "10", "yinyang", "")
                for yy in yy_set:
                    t1_flag = (
                        ybp in ybp_core
                        and msl in ("6108766549978798108108736759668", "422", "3079", "3501")
                        and lw == "ciaobellao"
                        and yy in ("77", "-86", "86", "8686", "8698", "86110", "9898", "10195", "01", "10", "yinyang", "")
                    )
                    expand_terminal_pipe_glue(
                        (ybp, msl, lw, yy),
                        ultra_pws, tier1_pws, all_pws, secp_32b,
                        add_ultra=False, add_tier1=t1_flag, compact=True, full_seps=False,
                        label_prefix=f"grid4:{ybp}:{msl[:6]}:{yy or 'EMPTY'}",
                    )

    # C. 5-, 6-, and 7-slot `#8446` + Soup Recipes (`ciaobellao` + `jacque` + `heisenberg`/`salphaseion`/`cosmicduality` + `yy`)
    for ybp_tuple in (("479484",), ("479", "484"), ("479_484",), ("484479",), ("963",), ("25", "52")):
        for msl in ("6108766549978798108108736759668", "422", "3079", "3501", "5565686049636228384237243315343539263338", "matrixsumlist"):
            for ciao in ciao_all[:2]:
                for tpw in thispw_all:
                    for yy in yy_fast:
                        is_t1 = (
                            ybp_tuple in (("479484",), ("479", "484"))
                            and msl == "6108766549978798108108736759668"
                            and ciao == "ciaobellao"
                            and tpw == "heisenbergsuncertaintyprinciple"
                            and yy in ("86", "8686", "8698", "9898", "10195", "yinyang", "")
                        )
                        is_u = is_t1 and ybp_tuple == ("479484",) and yy in ("8698", "9898", "10195", "")
                        seq6 = ybp_tuple + (msl, ciao, "jacquefrescogiveitjustonesecond", tpw, yy)
                        expand_terminal_pipe_glue(
                            seq6, ultra_pws, tier1_pws, all_pws, secp_32b,
                            add_ultra=is_u, add_tier1=is_t1, compact=not is_t1, full_seps=False,
                            label_prefix=f"slot6:{ciao}:{tpw[:6]}:{yy or 'EMPTY'}",
                        )
                        if ybp_tuple == ("479484",) and ciao == "ciaobellao":
                            seq_alt = ("479484", msl, "jacquefrescogiveitjustonesecond", tpw, ciao, yy)
                            expand_terminal_pipe_glue(
                                seq_alt, ultra_pws, tier1_pws, all_pws, secp_32b,
                                add_ultra=is_u, add_tier1=is_t1, compact=not is_t1, full_seps=False,
                                label_prefix=f"slot6b:{tpw[:6]}:{yy or 'EMPTY'}",
                            )
                            if tpw == "heisenbergsuncertaintyprinciple" and msl == "6108766549978798108108736759668":
                                seq7 = (
                                    "479484", msl, "jacquefrescogiveitjustonesecond",
                                    "heisenbergsuncertaintyprinciple", "ciaobellao", "enter", yy,
                                )
                                expand_terminal_pipe_glue(
                                    seq7, ultra_pws, tier1_pws, all_pws, secp_32b,
                                    add_ultra=is_u, add_tier1=True, compact=False, full_seps=True,
                                    label_prefix=f"slot7:{yy or 'EMPTY'}",
                                )

    # Also test full 7/8-slot fixed ingredient combinations with `salphaseion` & `cosmicduality` together
    for yy in yy_fast:
        seq8_full = (
            "479484", "6108766549978798108108736759668", "ciaobellao",
            "jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple",
            "salphaseion", "cosmicduality", yy,
        )
        expand_terminal_pipe_glue(
            seq8_full, ultra_pws, tier1_pws, all_pws, secp_32b,
            add_ultra=(yy in ("8698", "9898", "")), add_tier1=(yy in ("86", "8698", "9898", "10195", "yinyang", "")),
            compact=False, full_seps=False, label_prefix=f"slot8_all:{yy or 'EMPTY'}",
        )

    # D. Exact `#8446` 7/8-slot literal & substituted forms
    taunt_4 = (
        "wewontgiveawaythepassword",
        "itsinfrontofyoureyesbutyourenotseeingit",
        "verylaststepisatruegiveaway",
        "promised",
    )
    taunt_3 = (
        "wewontgiveawaythepassword",
        "itsinfrontofyoureyesbutyourenotseeingit",
        "verylaststepisatruegiveawaypromised",
    )
    expand_terminal_pipe_glue(H8_8_SLOTS, ultra_pws, tier1_pws, all_pws, secp_32b, add_ultra=True, add_tier1=True, full_seps=True, label_prefix="8446_lit8")
    expand_terminal_pipe_glue(H8_8_SLOTS[:4] + taunt_3, ultra_pws, tier1_pws, all_pws, secp_32b, add_ultra=True, add_tier1=True, full_seps=True, label_prefix="8446_lit7")
    expand_terminal_pipe_glue(H8_8_SLOTS[:4], ultra_pws, tier1_pws, all_pws, secp_32b, add_ultra=True, add_tier1=True, full_seps=True, label_prefix="8446_lit4")
    for yy in yy_core:
        expand_terminal_pipe_glue(
            ("479484", "6108766549978798108108736759668", "ciaobellao", yy) + taunt_4,
            ultra_pws, tier1_pws, all_pws, secp_32b,
            add_ultra=False, add_tier1=(yy in ("86", "8686", "8698", "9898", "10195", "yinyang", "")),
            compact=True, full_seps=False, label_prefix=f"8446_sub8:{yy or 'EMPTY'}",
        )

    # E. Order-independent XOR-folding across canonical ingredient sets
    xor_pool_items = [
        "479484", "479", "484", "963", "25", "52",
        "6108766549978798108108736759668", "422", "3079", "3501", "5565686049636228384237243315343539263338",
        "ciaobellao", "BellaCiao", "ciaobella", "jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple",
        "salphaseion", "cosmicduality", "lastwordsbeforearchichoice", "matrixsumlist",
        "thispassword", "enter", "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "theseedisplanted", "causality",
        "77", "-86", "86", "8686", "8698", "86110", "9898", "10195", "01", "10",
        "yinyang", "taijitu", "theunityofopposites", "thetwowhoareone", "ardhanarishvara", "shakti", "gnosis",
    ]
    xor_digs = {s: sha256_raw(s) for s in xor_pool_items}
    xor_digs_nl = {s: sha256_raw(s + "\n") for s in xor_pool_items}

    core_anchors = [
        ("479484", "6108766549978798108108736759668", "ciaobellao"),
        ("479484", "6108766549978798108108736759668", "jacquefrescogiveitjustonesecond"),
        ("479484", "6108766549978798108108736759668", "jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple"),
        ("479484", "6108766549978798108108736759668", "ciaobellao", "jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple"),
        ("479", "484", "6108766549978798108108736759668", "ciaobellao"),
        ("matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter", "ourfirsthintisyourlastcommand"),
        ("matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter", "fourfirsthintisyourlastcommand"),
    ]
    for anch in core_anchors:
        for extra in xor_pool_items:
            if extra in anch:
                continue
            tup = anch + (extra,)
            xf = xor32_fold([xor_digs[x] for x in tup])
            xf_nl = xor32_fold([xor_digs_nl[x] for x in tup])
            for buf, t1 in ((xf, False), (xf.hex().encode("ascii"), True), (sha256_hex(xf.hex()).encode("ascii"), False), (xf_nl.hex().encode("ascii"), False)):
                all_pws.add(buf)
                if t1 and anch in (core_anchors[0], core_anchors[2]):
                    tier1_pws.add(buf)
            secp_32b.setdefault(xf, f"xor_anch:{'+'.join(tup[:2])}+{extra}")

    # F. Direct single/pair `yinyang` & Phase 3.2/SalPhaseIon candidates (for ct_salphaseion & ct_p32_trailing)
    for yy in yy_all:
        if not yy:
            continue
        for v in (yy, yy.upper(), yy.lower()):
            b = v.encode("utf-8")
            all_pws.add(b)
            tier1_pws.add(b)
            h = sha256_hex(b).encode("ascii")
            all_pws.add(h)
            tier1_pws.add(h)
            all_pws.add(sha256_raw(b))
    for a, b in itertools.combinations(
        ("479484", "6108766549978798108108736759668", "ciaobellao", "jacquefrescogiveitjustonesecond",
         "heisenbergsuncertaintyprinciple", "salphaseion", "cosmicduality", "thispassword",
         "lastwordsbeforearchichoice", "ourfirsthintisyourlastcommand", "enter", "yinyang", "8686", "8698", "9898", "10195", "77", "-86"),
        2,
    ):
        expand_terminal_pipe_glue((a, b), ultra_pws, tier1_pws, all_pws, secp_32b, add_ultra=False, add_tier1=False, compact=True, full_seps=False, label_prefix=f"pair:{a[:6]}+{b[:6]}")

    tier1_pws.update(ultra_pws)
    all_pws.update(tier1_pws)
    ultra_list = sorted(ultra_pws)
    tier1_list = sorted(tier1_pws)
    all_list = sorted(all_pws)

    stats = {
        "ultra_unique": len(ultra_list),
        "tier1_unique": len(tier1_list),
        "all_unique": len(all_list),
        "secp_32b_buffers": len(secp_32b),
    }
    return ultra_list, tier1_list, all_list, secp_32b, stats


def _worker_secp_chunk(items: list[tuple[bytes, str]]) -> list[tuple[str, str, str]]:
    hits: list[tuple[str, str, str]] = []
    for buf, lbl in items:
        for end, b in (("be", buf), ("le", buf[::-1])):
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(b)
            if ok:
                hits.append((f"{lbl}:{end}", b.hex(), wallet or "?"))
    return hits


def _worker_eval_chunk(args: tuple[str, bytes, list[bytes], str, bool]) -> tuple[int, list[dict]]:
    ct_label, ct_raw, pw_chunk, kdf_spec, check_all_unp = args
    hits: list[dict] = []
    for pw in pw_chunk:
        res = eval_passphrase_kdf(ct_raw, pw, kdf_spec, check_all_unp_secp=check_all_unp)
        if res is not None:
            hits.append(
                {
                    "ct": ct_label,
                    "kdf": kdf_spec,
                    "pw_repr": repr(pw[:72]),
                    "pw_hex": pw.hex(),
                    "tipo": res["tipo"],
                    "modo": res.get("modo"),
                    "racha": res.get("racha"),
                    "pr": res.get("pr"),
                    "entropia": res.get("entropia"),
                    "wallet": res.get("wallet"),
                    "pt_preview": repr(res["pt"][:96]),
                }
            )
    return len(pw_chunk), hits


def run_parallel_kdf(
    pool: ProcessPoolExecutor,
    ct_label: str,
    ct_raw: bytes,
    pws: list[bytes],
    kdf_spec: str,
    chunk_size: int,
    check_all_unp: bool = False,
) -> tuple[int, list[dict]]:
    tasks = [
        (ct_label, ct_raw, pws[i : i + chunk_size], kdf_spec, check_all_unp)
        for i in range(0, len(pws), chunk_size)
    ]
    total = 0
    hits: list[dict] = []
    for n, h in pool.map(_worker_eval_chunk, tasks):
        total += n
        hits.extend(h)
    return total, hits


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    tee = TeeLogger(BASE_DIR / "out_exp595c.txt")
    old_stdout = sys.stdout
    sys.stdout = tee
    try:
        print("=" * 94)
        print("EXP 595C — COSMIC DUALITY #8446: TERMINAL PIPE GLUE, PBKDF2, XOR-FOLD & YINYANG ISOLATION")
        print("=" * 94)

        facts = compute_structural_facts()
        section0_controls_and_ablations(facts)
        section1_audit_8446_and_scripts()

        print("\n" + "=" * 94)
        print("=== [2] GENERATING `#8446` TERMINAL PIPE, PBKDF2, XOR-FOLD & `yinyang` CANDIDATE POOLS ===")
        print("=" * 94)
        ultra_list, tier1_list, all_list, secp_32b, stats = build_candidate_pools()
        for k, v in stats.items():
            print(f"  {k}: {v}")

        workers = min(16, os.cpu_count() or 4)
        cts = [(name, load_ct(name)) for name in TARGET_CTS]
        fast_kdfs = (
            ("evp_sha256", 2000),
            ("evp_md5", 2000),
            ("evp_sha512", 2000),
            ("pbkdf2_1_sha256", 2000),
            ("pbkdf2_1_md5", 2000),
        )
        heavy_kdfs = (
            ("raw_sha256_saltsalt", 500),
            ("raw_sha256_md5", 500),
            ("pbkdf2_10000_sha256", 120),
            ("pbkdf2_10000_md5", 120),
        )
        ultra_kdfs = (
            ("pbkdf2_10000_sha512", 100),
            ("pbkdf2_2048_sha256", 100),
        )

        secp_direct_hits: list[tuple[str, str, str]] = []
        total_evals = 0
        all_hits: list[dict] = []

        with ProcessPoolExecutor(max_workers=workers) as pool:
            t_secp = time.perf_counter()
            secp_items = list(secp_32b.items())
            secp_chunks = [secp_items[i : i + 300] for i in range(0, len(secp_items), 300)]
            for h in pool.map(_worker_secp_chunk, secp_chunks):
                secp_direct_hits.extend(h)
            print(
                f"  [SECP256K1 Direct] Checked {len(secp_items) * 2} 32B scalar variants across {workers} workers "
                f"in {time.perf_counter() - t_secp:.2f}s -> Hits={len(secp_direct_hits)}"
            )

            print("\n" + "=" * 94)
            print("=== [3] MULTI-KDF CRYPTOGRAPHIC ORACLE (`EVP_BytesToKey`, `PBKDF2`, `raw -K`) + SECP256K1 ===")
            print("=" * 94)
            t_or = time.perf_counter()
            for ct_label, ct_raw in cts:
                for kdf_spec, csize in fast_kdfs:
                    n, hits = run_parallel_kdf(pool, ct_label, ct_raw, all_list, kdf_spec, csize)
                    total_evals += n
                    all_hits.extend(hits)
                    print(f"  {ct_label:20s} | {kdf_spec:20s} | n={n:6d} | hits={len(hits)}")
                for kdf_spec, csize in heavy_kdfs:
                    n, hits = run_parallel_kdf(pool, ct_label, ct_raw, tier1_list, kdf_spec, csize, check_all_unp=True)
                    total_evals += n
                    all_hits.extend(hits)
                    print(f"  {ct_label:20s} | {kdf_spec:20s} | n={n:6d} | hits={len(hits)}")
                for kdf_spec, csize in ultra_kdfs:
                    n, hits = run_parallel_kdf(pool, ct_label, ct_raw, ultra_list, kdf_spec, csize, check_all_unp=True)
                    total_evals += n
                    all_hits.extend(hits)
                    print(f"  {ct_label:20s} | {kdf_spec:20s} | n={n:6d} | hits={len(hits)}")

        or_sec = time.perf_counter() - t_or
        tot_sec = time.perf_counter() - t0
        real_hits = [h for h in all_hits if h["tipo"] != "BAJA_ENTROPIA"]
        low_ent_hits = [h for h in all_hits if h["tipo"] == "BAJA_ENTROPIA"]

        print("\n" + "=" * 94)
        print(
            f"EXP 595C FINISHED in {tot_sec:.2f}s (Oracle={or_sec:.2f}s, workers={workers}) | "
            f"Ultra={len(ultra_list)} | Tier1={len(tier1_list)} | AllPWs={len(all_list)} | "
            f"Total_AES_Evals={total_evals} | SECP_Direct_Hits={len(secp_direct_hits)} | "
            f"AES_Real_Hits={len(real_hits)} | LowEnt={len(low_ent_hits)}"
        )
        print("=" * 94)
        for h in secp_direct_hits:
            print("  [SECP_DIRECT_HIT]", h)
        for h in real_hits:
            print("  [AES_REAL_HIT]", h)
        for h in low_ent_hits[:10]:
            print("  [LOW_ENT]", h)
    finally:
        sys.stdout = old_stdout
        tee.close()


if __name__ == "__main__":
    main()
