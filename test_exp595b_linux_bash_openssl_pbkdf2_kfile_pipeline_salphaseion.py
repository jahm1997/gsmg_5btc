"""
EXP 595B: Replicating Jrk's Exact 2019 Linux Bash + OpenSSL Terminal Pipeline
          for `ct_salphaseion.txt`, `ct_p32_trailing.txt`, and `ct_cosmic.txt`.

Sections (/strict-compliance):
  [0] Positive & Counterfactual Ablation Controls:
      - Real phase controls via `gsmg_oracle.evaluar_candidato_aes`: ct_phase2 (648),
        ct_phase3 (4090), ct_phase32 (447).
      - Planted synthetic controls on ct_salphaseion's salt verifying:
        (a) `echo "pw" | sha256sum` (`\n` + `  -` + `-pass stdin` newline strip),
        (b) OpenSSL 1.1.1 `-pbkdf2` (`iter=10000`, `sha256`/`md5`/`sha512`) + WIF/ASCII,
        (c) Raw `-K`/`-iv` (`sha256(pw).digest()` + `salt*2`, `0*16`, `md5(pw).digest()`),
        (d) Raw 32-byte digest (`xxd -r -p`) and UPPERCASE hex.
      - Counterfactual ablations (wrong newline, `  -`, uppercase, raw32, MD5, PBKDF2 on Phase 2/3.2;
        wrong iter/IV on planted controls; 200x Monte Carlo null baseline).
  [1] Exact Forensic Inspection of Decrypted `ct_phase32.txt` (2422B) & `ct_p32_trailing.txt`:
      - Header `[0:447]` (racha=447), EBCDIC cp1141/cp273 `[447:1986]` (1539B),
        and Trailing `[1986:2422]` (436B: CRLFs, VIC149, chess riddle, 64+CRLF+64 `ct_p32_trailing`).
  [2] Generation of Tier-1 Core & Tier-2 Full Linux Bash / OpenSSL Candidates (Quirks 1, 3, 4).
  [3] Multi-KDF & Cipher Evaluation (EVP_BytesToKey, PBKDF2 iters [10000,1000,1,2048],
      Raw -K/-iv, AES-128/256-CBC/CFB/CTR + SECP256K1) across the 3 target ciphertexts.
"""

from __future__ import annotations

import base64
import hashlib
import math
import os
import random
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, padding as sym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

try:
    from cryptography.hazmat.decrepit.ciphers.modes import CFB as _CFB_MODE
except ImportError:
    _CFB_MODE = modes.CFB

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

# ==============================================================================
# Canonical Puzzle Constants (verified against `gsmg_oracle.py` & soup)
# ==============================================================================
PHASE0_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
PHASE0_URL = "gsmg.io/theseedisplanted"
PHASE0_SLUG = "theseedisplanted"
PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE2_ANS = "causality"
PHASE31_HEXG = (
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
)
PHASE31_FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
PHASE31_ANS = "causalitySafenetLunaHSM11110" + PHASE31_HEXG + PHASE31_FEN
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

MSL_DEC = "6108766549978798108108736759668"
MSL_ROW = "610876654997879"
MSL_COL = "8108108736759668"

VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
M91 = (
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalf"
    "andtheyalsoneedfundstolive"
)
M52 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalf"
CHESS_P1 = "Raising the stakes without extra chances of winning."
CHESS_P2 = "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
CHESS_RIDDLE = f"{CHESS_P1} {CHESS_P2}"

PROMPT_TOKENS_15 = [
    MSL_DEC,
    "matrixsumlist",
    "jacquefrescogiveitjustonesecond",
    "lastwordsbeforearchichoice",
    "heisenbergsuncertaintyprinciple",
    "thispassword",
    "causality",
    "ourfirsthintisyourlastcommand",
    "enter",
    "salphaseion",
    "theseedisplanted",
    "479484",
    "ciaobellao",
    "M91",
    "VIC149",
]

COMPANION_TOKENS = [
    M91,
    M91.upper(),
    M52,
    VIC149,
    PHASE32_ANS,
    PHASE1_ANS,
    PHASE0_TEXT,
    PHASE0_URL,
    PHASE31_ANS,
    MSL_ROW,
    MSL_COL,
    "fourfirsthintisyourlastcommand",
    "shabef",
    "anstoo",
    "shabefanstoo",
    "yinyang",
    "yingyang",
    "cosmicduality",
    "yellowblueprimes",
    "thematrixhasyou",
    "THEMATRIXHASYOU",
    "halfandbetterhalf",
    "salvation",
    "SalPhaseIon",
    "HASHTHETEXT",
    "hashthetext",
    CHESS_RIDDLE,
]

PBKDF2_HASH_MAP = {
    "sha256": hashes.SHA256,
    "md5": hashes.MD5,
    "sha512": hashes.SHA512,
    "sha1": hashes.SHA1,
}
BACKEND = default_backend()
# C-level regex equivalent to gsmg_oracle.racha_imprimible(data) >= 24
PRINT_RUN24_RE = re.compile(rb"[\x20-\x7e\x09\x0a\x0d]{24,}")
B58_MAP = {c: i for i, c in enumerate("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")}


class TeeLogger:
    """Mirrors stdout to a UTF-8 output file."""

    def __init__(self, out_path: Path):
        self.terminal = sys.stdout
        self.log = out_path.open("w", encoding="utf-8")

    def write(self, msg: str) -> None:
        self.terminal.write(msg)
        self.log.write(msg)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()

    def close(self) -> None:
        self.log.close()


def sha_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_raw(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def load_ct(name: str) -> bytes:
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def evp_kdf(pw: bytes, salt: bytes, md: str, total_len: int = 48) -> tuple[bytes, bytes]:
    dg = getattr(hashlib, md)
    d = b""
    out = b""
    while len(out) < total_len:
        d = dg(d + pw + salt).digest()
        out += d
    klen = 16 if total_len == 32 else 32
    return out[:klen], out[klen:total_len]


def pbkdf2_kdf(pw: bytes, salt: bytes, md: str, iters: int, total_len: int = 48) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=PBKDF2_HASH_MAP[md](),
        length=total_len,
        salt=salt,
        iterations=iters,
        backend=BACKEND,
    )
    return kdf.derive(pw)


def aes_decrypt(ct_body: bytes, key: bytes, iv: bytes, mode_name: str = "CBC") -> bytes:
    mode_obj = {"CBC": modes.CBC(iv), "CFB": _CFB_MODE(iv), "CTR": modes.CTR(iv)}[mode_name]
    dec = Cipher(algorithms.AES(key), mode_obj, backend=BACKEND).decryptor()
    return dec.update(ct_body) + dec.finalize()


def pkcs7_encrypt_openssl(pt: bytes, key: bytes, iv: bytes, salt: bytes) -> bytes:
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    enc = Cipher(algorithms.AES(key), modes.CBC(iv), backend=BACKEND).encryptor()
    return b"Salted__" + salt + enc.update(padded) + enc.finalize()


def is_valid_wif(bs: bytes) -> bool:
    if not (51 <= len(bs) <= 52) or bs[0:1] not in (b"5", b"K", b"L"):
        return False
    try:
        s = bs.decode("ascii")
    except UnicodeDecodeError:
        return False
    num = 0
    for ch in s:
        val = B58_MAP.get(ch)
        if val is None:
            return False
        num = num * 58 + val
    raw = num.to_bytes((num.bit_length() + 7) // 8, "big")
    if len(raw) not in (37, 38) or raw[0] != 0x80:
        return False
    chk = hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4]
    return raw[-4:] == chk


def check_secp_offsets(buf: bytes, all_windows: bool) -> tuple[bool, str | None, int]:
    if len(buf) < 32:
        return False, None, -1
    offs = range(len(buf) - 31) if all_windows else sorted({0, 32 if len(buf) >= 64 else 0, len(buf) - 32})
    for off in offs:
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(buf[off : off + 32])
        if ok:
            return True, wallet, off
    return False, None, -1


def evaluate_plaintext(
    raw_pt: bytes,
    is_cbc: bool = True,
    check_nopad_secp: bool = False,
) -> dict | None:
    """Fast strict plaintext evaluator aligned with `gsmg_oracle.py` + WIF/Salted/cp273."""
    if not raw_pt:
        return None
    pt_unpad = gsmg_oracle.unpad_pkcs7(raw_pt) if is_cbc else raw_pt
    if pt_unpad is not None and len(pt_unpad) > 0:
        pad_len = len(raw_pt) - len(pt_unpad) if is_cbc else 0
        all_w = (not is_cbc) or (len(pt_unpad) in (32, 64)) or (pad_len >= 2)
        ok_secp, wallet, off = check_secp_offsets(pt_unpad, all_windows=all_w)
        if ok_secp:
            return {"tipo": "SECP256K1_HIT", "wallet": wallet, "offset": off, "pt": pt_unpad}
        if is_valid_wif(pt_unpad.strip()):
            return {"tipo": "WIF_KEY_HIT", "pt": pt_unpad}
        if pt_unpad.startswith((b"Salted__", b"U2FsdGVkX1")):
            return {"tipo": "NESTED_CIPHER_MAGIC", "pt": pt_unpad}
        has_run24 = PRINT_RUN24_RE.search(pt_unpad) is not None
        pr_count = sum(1 for b in pt_unpad if 32 <= b <= 126 or b in (9, 10, 13))
        pr_ratio = pr_count / len(pt_unpad)
        if has_run24 or (len(pt_unpad) >= 8 and pr_ratio >= 0.85):
            return {"tipo": "ASCII_TEXT", "racha": gsmg_oracle.racha_imprimible(pt_unpad), "ratio": pr_ratio, "pt": pt_unpad}
        for enc in ("cp037", "cp500", "cp273"):
            eb = pt_unpad.decode(enc, errors="ignore").encode("latin1", errors="ignore")
            if PRINT_RUN24_RE.search(eb) is not None:
                return {"tipo": f"EBCDIC_{enc.upper()}", "racha": gsmg_oracle.racha_imprimible(eb), "pt": pt_unpad}
        if len(pt_unpad) >= 32:
            ent = gsmg_oracle.entropia_shannon(pt_unpad)
            if ent < min(6.8, math.log2(len(pt_unpad)) - 0.8):
                return {"tipo": "BAJA_ENTROPIA", "entropia": ent, "pt": pt_unpad}

    if is_cbc:
        if PRINT_RUN24_RE.search(raw_pt) is not None or raw_pt.startswith((b"Salted__", b"U2FsdGVkX1")):
            return {"tipo": "ASCII_NOPAD", "racha": gsmg_oracle.racha_imprimible(raw_pt), "pt": raw_pt}
        if check_nopad_secp and len(raw_pt) >= 32:
            ok_secp, wallet, off = check_secp_offsets(raw_pt, all_windows=(len(raw_pt) <= 64))
            if ok_secp:
                return {"tipo": "SECP256K1_NOPAD", "wallet": wallet, "offset": off, "pt": raw_pt}
    return None


def raw_iv_variants(pw: bytes, salt: bytes, digest_pw: bytes, md5_pw: bytes) -> list[tuple[str, bytes]]:
    return [
        ("salt*2", salt + salt),
        ("zeros16", b"\x00" * 16),
        ("md5(pw)", md5_pw),
        ("sha256(pw)[:16]", digest_pw[:16]),
        ("sha256(pw)[16:]", digest_pw[16:32]),
        ("salt+0*8", salt + b"\x00" * 8),
        ("0*8+salt", b"\x00" * 8 + salt),
        ("md5(pw+salt)", hashlib.md5(pw + salt).digest()),
        ("md5(salt+pw)", hashlib.md5(salt + pw).digest()),
        ("sha256(salt)[:16]", hashlib.sha256(salt).digest()[:16]),
        ("sha256(pw+salt)[:16]", hashlib.sha256(pw + salt).digest()[:16]),
    ]


# ==============================================================================
# [0] Positive & Counterfactual Ablation Controls (/strict-compliance)
# ==============================================================================
def section0_controls_and_ablations() -> None:
    print("=" * 94)
    print("=== [0] POSITIVE & COUNTERFACTUAL ABLATION CONTROLS (/strict-compliance) ===")
    print("=" * 94)

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p3 = load_ct("ct_phase3.txt")
    ct_p32 = load_ct("ct_phase32.txt")
    ct_salph = load_ct("ct_salphaseion.txt")
    ct_p32t = load_ct("ct_p32_trailing.txt")
    ct_cosmic = load_ct("ct_cosmic.txt")

    r_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, sha_hex(PHASE2_ANS.encode()).encode(), md="sha256")
    r_p3 = gsmg_oracle.evaluar_candidato_aes(ct_p3, sha_hex(PHASE31_ANS.encode()).encode(), md="sha256")
    r_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, sha_hex(PHASE32_ANS.encode()).encode(), md="sha256")
    assert r_p2 and r_p2.get("racha") == 648
    assert r_p3 and r_p3.get("racha") == 4090
    assert r_p32 and r_p32.get("racha") == 447
    print(f"  [CTRL 1 PASS] ct_phase2={r_p2['racha']} | ct_phase3={r_p3['racha']} | ct_phase32={r_p32['racha']}")

    salt = ct_salph[8:16]
    # 2a) Bash echo + sha256sum ("pw\n" -> "<hex>  -")
    pw_2a = (sha_hex(b"bash_ctrl_secret\n") + "  -").encode("ascii")
    k_2a, iv_2a = evp_kdf(pw_2a, salt, "sha256")
    syn_2a = pkcs7_encrypt_openssl(b"SALVATION_CONTROL_2A_BASH_SHA256SUM_NEWLINE_FORMAT_OK", k_2a, iv_2a, salt)
    hit_2a = evaluate_plaintext(aes_decrypt(syn_2a[16:], k_2a, iv_2a))
    assert hit_2a and hit_2a["tipo"] == "ASCII_TEXT" and b"SALVATION_CONTROL_2A" in hit_2a["pt"]
    k_2a_bad, iv_2a_bad = evp_kdf(sha_hex(b"bash_ctrl_secret").encode("ascii"), salt, "sha256")
    assert evaluate_plaintext(aes_decrypt(syn_2a[16:], k_2a_bad, iv_2a_bad)) is None

    # 2b) PBKDF2-10000 (equivalence with hashlib + WIF recovery)
    for md in ("sha256", "md5", "sha512"):
        assert hashlib.pbkdf2_hmac(md, b"pbkdf2_ctrl_pw", salt, 10000, 48) == pbkdf2_kdf(b"pbkdf2_ctrl_pw", salt, md, 10000, 48)
    dk_2b = pbkdf2_kdf(b"pbkdf2_ctrl_pw", salt, "sha256", 10000, 48)
    test_wif = b"5HueCGU8rMjxEXxiPuD5BDku4MkFqeZyd4dZ1jvhTVqvbTLvyTJ"
    syn_2b = pkcs7_encrypt_openssl(test_wif, dk_2b[:32], dk_2b[32:48], salt)
    hit_2b = evaluate_plaintext(aes_decrypt(syn_2b[16:], dk_2b[:32], dk_2b[32:48]))
    assert hit_2b and hit_2b["tipo"] == "WIF_KEY_HIT"
    dk_2b_bad = pbkdf2_kdf(b"pbkdf2_ctrl_pw", salt, "sha256", 9999, 48)
    assert evaluate_plaintext(aes_decrypt(syn_2b[16:], dk_2b_bad[:32], dk_2b_bad[32:48])) is None

    # 2c) Raw -K / -iv control (wrong key -> None; wrong IV corrupts block 0 while keeping CBC blocks 1+)
    pw_2c = b"raw_k_iv_ctrl"
    k_2c = sha_raw(pw_2c)
    for iv_name, iv_2c in (("salt*2", salt + salt), ("zeros16", b"\x00" * 16), ("md5(pw)", hashlib.md5(pw_2c).digest())):
        pt_2c = f"RAW_K_IV_CTRL_{iv_name}_VERIFIED_POSITIVE_OK_123456".encode()
        syn_2c = pkcs7_encrypt_openssl(pt_2c, k_2c, iv_2c, salt)
        hit_2c = evaluate_plaintext(aes_decrypt(syn_2c[16:], k_2c, iv_2c))
        assert hit_2c and hit_2c["tipo"] == "ASCII_TEXT" and hit_2c["pt"] == pt_2c
        assert evaluate_plaintext(aes_decrypt(syn_2c[16:], sha_raw(b"wrong_raw_key"), iv_2c)) is None
        bad_iv_dec = aes_decrypt(syn_2c[16:], k_2c, b"\xff" * 16)
        assert bad_iv_dec[:16] != pt_2c[:16] and bad_iv_dec[16 : len(pt_2c)] == pt_2c[16:]

    # 2d) Raw 32B digest (xxd -r -p)
    pw_raw32 = sha_raw(b"xxd_raw32_ctrl")
    k_2d, iv_2d = evp_kdf(pw_raw32, salt, "sha256")
    syn_2d = pkcs7_encrypt_openssl(b"XXD_RAW32_DIGEST_PIPING_CONTROL_PASSED_100_PCT", k_2d, iv_2d, salt)
    hit_2d = evaluate_plaintext(aes_decrypt(syn_2d[16:], k_2d, iv_2d))
    assert hit_2d and hit_2d["tipo"] == "ASCII_TEXT"

    print(
        "  [CTRL 2 PASS] Verified bash sha256sum('\\n'+'  -'), PBKDF2(10000, hashlib eq, WIF), "
        "Raw -K/-iv (salt*2, 0*16, md5), and xxd raw32."
    )

    # ABL 1: Real Phase 2 / 3.2 counterfactual ablations
    abl_p2 = [
        ("p2+nl", ct_p2, sha_hex(b"causality\n").encode(), "sha256"),
        ("p2+dash", ct_p2, (sha_hex(b"causality") + "  -").encode(), "sha256"),
        ("p2+upper", ct_p2, sha_hex(b"causality").upper().encode(), "sha256"),
        ("p2+raw32", ct_p2, sha_raw(b"causality"), "sha256"),
        ("p2+md5kdf", ct_p2, sha_hex(b"causality").encode(), "md5"),
        ("p32+nl", ct_p32, sha_hex(PHASE32_ANS.encode() + b"\n").encode(), "sha256"),
    ]
    for lbl, ctb, pwb, md in abl_p2:
        assert gsmg_oracle.evaluar_candidato_aes(ctb, pwb, md=md) is None, f"Ablation failed: {lbl}"
    dk_p2_pbk = pbkdf2_kdf(sha_hex(b"causality").encode(), ct_p2[8:16], "sha256", 10000, 48)
    assert evaluate_plaintext(aes_decrypt(ct_p2[16:], dk_p2_pbk[:32], dk_p2_pbk[32:48])) is None

    # ABL 2: 200x Monte Carlo null calibration
    rng = random.Random(5952)
    null_pad = 0
    null_fp = 0
    for _ in range(200):
        rpw = rng.randbytes(32)
        dr = sha_raw(rpw)
        mr = hashlib.md5(rpw).digest()
        for ctb in (ct_salph, ct_p32t, ct_cosmic):
            s = ctb[8:16]
            body = ctb[16:]
            k1, iv1 = evp_kdf(rpw, s, "sha256")
            dk2 = pbkdf2_kdf(rpw, s, "sha256", 1000, 48)
            for kk, ii in ((k1, iv1), (dk2[:32], dk2[32:48]), (dr, s + s), (dr, mr)):
                raw_pt = aes_decrypt(body, kk, ii)
                if gsmg_oracle.unpad_pkcs7(raw_pt) is not None:
                    null_pad += 1
                if evaluate_plaintext(raw_pt) is not None:
                    null_fp += 1
    assert null_fp == 0, f"Unexpected Monte Carlo FP={null_fp}"
    print(
        f"  [ABL PASS] 7/7 real Phase2/3.2 pipeline ablations fail; "
        f"MC Null (200x3x4=2400 evals): valid_pkcs7={null_pad} (exp {2400/256:.1f}), false_hits={null_fp}."
    )


# ==============================================================================
# [1] Forensic Anatomy of Decrypted `ct_phase32.txt` & `ct_p32_trailing.txt`
# ==============================================================================
def section1_inspect_phase32() -> None:
    print("\n" + "=" * 94)
    print("=== [1] EXACT STRUCTURE OF DECRYPTED `ct_phase32.txt` & `ct_p32_trailing.txt` ===")
    print("=" * 94)

    ct_p32 = load_ct("ct_phase32.txt")
    k, iv = evp_kdf(sha_hex(PHASE32_ANS.encode()).encode(), ct_p32[8:16], "sha256")
    raw_padded = aes_decrypt(ct_p32[16:], k, iv)
    pad_byte = raw_padded[-1]
    pt32 = gsmg_oracle.unpad_pkcs7(raw_padded)
    assert pt32 is not None and len(pt32) == 2422 and pad_byte == 10

    seg0 = pt32[0:447]
    seg1 = pt32[447:1986]
    ebcdic_ascii = seg1.decode("latin1").encode("cp273").decode("ascii")
    p32t_disk_bytes = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
    p32t_embedded = pt32[2292:2422]
    assert b"".join(p32t_embedded.split()) == p32t_disk_bytes

    print(f"  ct_phase32.txt: decoded={len(ct_p32)}B | salt={ct_p32[8:16].hex()} | PKCS#7 pad={pad_byte}x{hex(pad_byte)} | pt={len(pt32)}B")
    print(f"  [0:447]     (447B) Architect Intro + '\\r\\n\\r\\n' -> exact `racha_imprimible == 447`")
    print(f"                     tail[405:447] = {seg0[405:]!r}")
    print(f"  [447:1986] (1539B) EBCDIC cp1141/cp273 mojibake -> '{ebcdic_ascii[:32]}...{ebcdic_ascii[-32:]}'")
    print(f"  [1986:2422] (436B) Trailing Section (VIC149 + Chess Riddle + ct_p32_trailing):")
    print(f"    [1986:1990] (  4B) sep1         = {pt32[1986:1990]!r}")
    print(f"    [1990:2139] (149B) VIC149       = {pt32[1990:2139]!r}")
    print(f"    [2139:2143] (  4B) sep2         = {pt32[2139:2143]!r}")
    print(f"    [2143:2288] (145B) chess_riddle = {pt32[2143:2288]!r}")
    print(f"    [2288:2292] (  4B) sep3         = {pt32[2288:2292]!r}")
    print(f"    [2292:2422] (130B) p32_trailing = {p32t_embedded!r}")
    print("  Line endings: pt32 uses Windows CRLF (`\\r\\n`, 7 occurrences in [1986:2422], 0 trailing newline);")
    print("  embedded Base64 is wrapped 64+'\\r\\n'+64 (vs 64+abba2('enter'='\\n')+64 in sopa_salphaseion_cruda.txt).")
    print(f"  Exact match: b''.join(pt32[2292:2422].split()) == ct_p32_trailing.txt (128B -> 96B, salt={load_ct('ct_p32_trailing.txt')[8:16].hex()}).")


# ==============================================================================
# [2] Quirk Generators (Quirks 1, 3, 4)
# ==============================================================================
def add_single_token_quirks(tok_bytes: bytes, out: set[bytes]) -> None:
    """Quirks 1 & 3: echo vs echo -n, sha256sum stdout, uppercase, xxd raw32, double-SHA."""
    for v in (tok_bytes, tok_bytes + b"\n", tok_bytes + b"\r\n", tok_bytes + b"\r"):
        out.add(v)
        h_lo = sha_hex(v).encode("ascii")
        h_up = h_lo.upper()
        r32 = sha_raw(v)
        out.update([
            h_lo, h_up,
            h_lo + b"\n", h_lo + b"\r\n",
            h_lo + b"  -", h_lo + b"  -\n",
            h_lo + b" *-", h_lo + b" *-\n",
            h_up + b"\n", h_up + b"  -", h_up + b"  -\n",
            b"(stdin)= " + h_lo, b"(stdin)= " + h_lo + b"\n",
            b"SHA256(stdin)= " + h_lo, b"SHA256(stdin)= " + h_lo + b"\n",
            r32, r32 + b"\n",
        ])
        for delim in (b"\n", b"\x00"):
            idx = r32.find(delim)
            if idx > 0:
                out.add(r32[:idx])
        for h_in in (h_lo, h_lo + b"\n", h_lo + b"  -", h_lo + b"  -\n", h_up, r32):
            hh = sha_hex(h_in).encode("ascii")
            out.update([hh, hh.upper(), hh + b"\n", hh + b"  -", hh + b"  -\n", sha_raw(h_in)])


def build_candidate_pools() -> tuple[list[bytes], list[bytes], list[tuple[bytes, bytes]]]:
    """Builds Tier-1 Core (~2.5k for PBKDF2-10000) and Tier-2 Full (all EVP/PBKDF2-1/Raw -K/-iv)."""
    tier1: set[bytes] = set()
    tier2: set[bytes] = set()

    # A) Single-token quirks on all 15 prompt tokens + 27 companion tokens -> Tier 1
    for s in list(dict.fromkeys(PROMPT_TOKENS_15 + COMPANION_TOKENS)):
        add_single_token_quirks(s.encode("utf-8"), tier1)
    for nl_b in (b"\n", b"\r\n", b"\\n", b"enter\n"):
        add_single_token_quirks(nl_b, tier1)

    # B) Canonical multi-token sequences -> Tier 1
    sequences = [
        ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand", "enter", "anstoo"],
        ["shabefanstoo", "enter", "ourfirsthintisyourlastcommand", "shabef", "thispassword", "lastwordsbeforearchichoice", "matrixsumlist"],
        [MSL_DEC, "jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple", "ourfirsthintisyourlastcommand", "enter", "ciaobellao"],
        [MSL_DEC, "ciaobellao", PHASE32_ANS, "ourfirsthintisyourlastcommand"],
        [MSL_ROW, MSL_COL, "jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple"],
        [PHASE0_TEXT, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS],
        [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_TEXT],
        [PHASE0_SLUG, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS],
        [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_SLUG],
        [PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS],
        ["jacquefrescogiveitjustonesecond", "heisenbergsuncertaintyprinciple"],
        ["heisenbergsuncertaintyprinciple", "jacquefrescogiveitjustonesecond"],
        ["479484", MSL_DEC, "ciaobellao", "yinyang"],
        ["479484", MSL_DEC, "jacquefrescogiveitjustonesecond", "yinyang"],
        ["479484", MSL_DEC, "lastwordsbeforearchichoice", "yinyang"],
        ["479484", MSL_DEC, "ciaobellao", PHASE32_ANS, "yinyang"],
        ["479484", MSL_DEC, "ciaobellao"],
        ["479484", MSL_DEC, PHASE32_ANS],
        ["ourfirsthintisyourlastcommand", "enter", "anstoo"],
        ["ourfirsthintisyourlastcommand", "anstoo"],
        ["fourfirsthintisyourlastcommand", "anstoo"],
        ["theseedisplanted", "ciaobellao"],
        [PHASE1_ANS, "ciaobellao"],
        [M91, VIC149],
        [VIC149, M91],
        [VIC149, CHESS_RIDDLE],
        [CHESS_RIDDLE, VIC149],
        [M91, CHESS_RIDDLE],
        [M91.upper(), CHESS_RIDDLE],
        [CHESS_P1, CHESS_P2],
    ]
    for seq in sequences:
        bseq = [x.encode("utf-8") for x in seq]
        for joiner in (b"", b"\n", b"\r\n", b"\\n", b" "):
            for trail in (b"", b"\n", b"\r\n"):
                buf = joiner.join(bseq) + trail
                tier1.update([buf, sha_hex(buf).encode("ascii"), sha_hex(buf).upper().encode("ascii"), sha_raw(buf)])
            for nl in (b"", b"\n"):
                h_hex_elems = [sha_hex(x + nl).encode("ascii") for x in bseq]
                h_raw_elems = [sha_raw(x + nl) for x in bseq]
                for trail in (b"", b"\n"):
                    hbuf = joiner.join(h_hex_elems) + trail
                    rbuf = joiner.join(h_raw_elems) + trail
                    tier1.update([hbuf, sha_hex(hbuf).encode("ascii"), sha_raw(hbuf), rbuf, sha_hex(rbuf).encode("ascii")])
                xr = bytes(32)
                for r in h_raw_elems:
                    xr = bytes(a ^ b for a, b in zip(xr, r))
                tier1.update([xr, xr.hex().encode("ascii"), sha_hex(xr).encode("ascii")])

    # C) Pairwise 25 x 25 canonical tokens -> top 8 x 8 core in Tier 1, all 25 x 25 in Tier 2
    pair_tokens = list(dict.fromkeys(PROMPT_TOKENS_15 + [
        M91, VIC149, PHASE32_ANS, PHASE1_ANS, PHASE0_TEXT,
        MSL_ROW, MSL_COL, "fourfirsthintisyourlastcommand", "yinyang", "cosmicduality",
    ]))
    core_a = {
        "ourfirsthintisyourlastcommand", "theseedisplanted", "matrixsumlist", MSL_DEC,
        "lastwordsbeforearchichoice", "thispassword", "causality", PHASE1_ANS,
    }
    core_b = {
        "enter", "ciaobellao", "heisenbergsuncertaintyprinciple", "jacquefrescogiveitjustonesecond",
        "salphaseion", "479484", M91, VIC149,
    }

    pre = {
        t: (
            t.encode("utf-8"),
            sha_hex(t.encode("utf-8")).encode("ascii"),
            sha_hex(t.encode("utf-8") + b"\n").encode("ascii"),
            sha_raw(t.encode("utf-8")),
            sha_raw(t.encode("utf-8") + b"\n"),
            hashlib.md5(t.encode("utf-8")).digest(),
        )
        for t in pair_tokens
    }

    pair_key_iv_tuples: list[tuple[bytes, bytes]] = []
    tier2.update(tier1)
    for a in pair_tokens:
        ba, ha0, ha1, ra0, ra1, _ = pre[a]
        for b in pair_tokens:
            bb, hb0, hb1, rb0, rb1, mdb = pre[b]
            pair_key_iv_tuples.append((ra0, mdb))
            pair_key_iv_tuples.append((ra1, hashlib.md5(bb + b"\n").digest()))
            is_core = (a in core_a) and (b in core_b)
            dst = tier1 if is_core else tier2
            for sep in (b"", b"\n", b"\r\n", b"\\n", b"enter"):
                ab = ba + sep + bb
                dst.update([ab, sha_hex(ab).encode("ascii"), sha_raw(ab)])
                if sep in (b"", b"\n"):
                    dst.add(sha_hex(ab + b"\n").encode("ascii"))
                for ha, hb in ((ha0, hb0), (ha1, hb1)):
                    hh = ha + sep + hb
                    dst.update([hh, sha_hex(hh).encode("ascii"), sha_raw(hh)])
                    if sep == b"\n":
                        dst.update([hh + b"\n", sha_hex(hh + b"\n").encode("ascii")])
                        s2 = ha + b"  -\n" + hb + b"  -\n"
                        dst.update([sha_hex(s2).encode("ascii"), sha_hex(s2).upper().encode("ascii")])
                if sep in (b"", b"\n"):
                    dst.update([
                        ha0.upper() + sep + hb0.upper(),
                        ha0 + sep + bb,
                        ba + sep + hb0,
                        sha_hex(ha0 + sep + bb).encode("ascii"),
                        sha_hex(ba + sep + hb0).encode("ascii"),
                    ])
            for ra, rb in ((ra0, rb0), (ra1, rb1)):
                rr = ra + rb
                rr_nl = ra + b"\n" + rb
                xr = bytes(x ^ y for x, y in zip(ra, rb))
                dst.update([rr, rr_nl, xr, sha_hex(rr).encode("ascii"), sha_hex(rr_nl).encode("ascii"), sha_hex(xr).encode("ascii")])

    raw_soup_bytes = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_bytes().strip()
    for s_buf in (raw_soup_bytes, raw_soup_bytes[:1023], raw_soup_bytes[:1024]):
        tier1.update([s_buf, sha_hex(s_buf).encode("ascii"), sha_raw(s_buf)])

    tier1_list = sorted(x for x in tier1 if 1 <= len(x) <= 2048)
    tier2_list = sorted(x for x in (tier1 | tier2) if 1 <= len(x) <= 2048)
    return tier1_list, tier2_list, pair_key_iv_tuples


# ==============================================================================
# [3] Parallel Multi-KDF & PBKDF2 Workers
# ==============================================================================
def _fast_worker(args: tuple[list[bytes], list[tuple[str, bytes]], set[bytes]]) -> tuple[int, int, list[str]]:
    pw_chunk, ct_items, tier1_set = args
    evals = 0
    pad_ok = 0
    hits: list[str] = []
    for pw in pw_chunk:
        dig_pw = sha_raw(pw)
        md5_pw = hashlib.md5(pw).digest()
        raw_keys: list[tuple[str, bytes]] = [("sha256(pw)", dig_pw)]
        if len(pw) in (32, 48, 64):
            raw_keys.append(("raw_pw[:32]", pw[:32]))
        if len(pw) == 64:
            try:
                raw_keys.append(("fromhex(pw)", bytes.fromhex(pw.decode("ascii"))))
            except ValueError:
                pass
        in_t1 = pw in tier1_set

        for cname, ctb in ct_items:
            salt = ctb[8:16]
            body = ctb[16:]
            # 1. EVP_BytesToKey (AES-256 + AES-128)
            for md in ("sha256", "md5", "sha1", "sha512"):
                k, iv = evp_kdf(pw, salt, md, 48)
                evals += 1
                raw_pt = aes_decrypt(body, k, iv, "CBC")
                if gsmg_oracle.unpad_pkcs7(raw_pt) is not None:
                    pad_ok += 1
                res = evaluate_plaintext(raw_pt, is_cbc=True, check_nopad_secp=False)
                if res is not None:
                    hits.append(f"EVP({md},AES-256) | {cname} | pw={pw[:72]!r} -> {res}")
                if md in ("sha256", "md5"):
                    k128, iv128 = evp_kdf(pw, salt, md, 32)
                    evals += 1
                    raw128 = aes_decrypt(body, k128, iv128, "CBC")
                    if gsmg_oracle.unpad_pkcs7(raw128) is not None:
                        pad_ok += 1
                    res128 = evaluate_plaintext(raw128, is_cbc=True, check_nopad_secp=False)
                    if res128 is not None:
                        hits.append(f"EVP({md},AES-128) | {cname} | pw={pw[:72]!r} -> {res128}")
                    if in_t1:
                        for mode_s in ("CFB", "CTR"):
                            evals += 1
                            res_s = evaluate_plaintext(aes_decrypt(body, k, iv, mode_s), is_cbc=False)
                            if res_s is not None:
                                hits.append(f"STREAM({md},{mode_s}) | {cname} | pw={pw[:72]!r} -> {res_s}")

            # 2. PBKDF2 iter=1 (sha256, md5, sha512)
            for md in ("sha256", "md5", "sha512"):
                dk = pbkdf2_kdf(pw, salt, md, 1, 48)
                evals += 1
                raw_pt = aes_decrypt(body, dk[:32], dk[32:48], "CBC")
                if gsmg_oracle.unpad_pkcs7(raw_pt) is not None:
                    pad_ok += 1
                res = evaluate_plaintext(raw_pt, is_cbc=True, check_nopad_secp=False)
                if res is not None:
                    hits.append(f"PBKDF2({md},iter=1,AES-256) | {cname} | pw={pw[:72]!r} -> {res}")

            # 3. Raw -K / -iv
            ivs = raw_iv_variants(pw, salt, dig_pw, md5_pw)
            if not in_t1:
                ivs = ivs[:6]
            elif len(pw) >= 48:
                ivs.append(("raw_pw[32:48]", pw[32:48]))
            for ktag, rkey in raw_keys:
                for ivtag, riv in ivs:
                    evals += 1
                    raw_pt = aes_decrypt(body, rkey, riv, "CBC")
                    if gsmg_oracle.unpad_pkcs7(raw_pt) is not None:
                        pad_ok += 1
                    res = evaluate_plaintext(raw_pt, is_cbc=True, check_nopad_secp=False)
                    if res is not None:
                        hits.append(f"RAW_K_IV({ktag},{ivtag}) | {cname} | pw={pw[:72]!r} -> {res}")
    return evals, pad_ok, hits


def _oracle_worker(args: tuple[list[bytes], list[tuple[str, bytes]]]) -> tuple[int, list[str]]:
    pw_chunk, ct_items = args
    evals = 0
    hits: list[str] = []
    for pw in pw_chunk:
        for cname, ctb in ct_items:
            for md in ("sha256", "md5"):
                evals += 1
                res_o = gsmg_oracle.evaluar_candidato_aes(ctb, pw, md=md)
                if res_o is not None:
                    hits.append(f"ORACLE_DIRECT({md}) | {cname} | pw={pw[:72]!r} -> {res_o}")
    return evals, hits


def _pbkdf2_worker(args: tuple[list[bytes], list[tuple[str, bytes]], tuple[int, ...], tuple[str, ...]]) -> tuple[int, int, list[str]]:
    pw_chunk, ct_items, iters_tuple, mds_tuple = args
    evals = 0
    pad_ok = 0
    hits: list[str] = []
    for pw in pw_chunk:
        for cname, ct_raw in ct_items:
            salt = ct_raw[8:16]
            body = ct_raw[16:]
            for md in mds_tuple:
                for iters in iters_tuple:
                    dk = pbkdf2_kdf(pw, salt, md, iters, 48)
                    for klen in (32, 16):
                        evals += 1
                        raw_pt = aes_decrypt(body, dk[:klen], dk[klen : klen + 16], "CBC")
                        if gsmg_oracle.unpad_pkcs7(raw_pt) is not None:
                            pad_ok += 1
                        res = evaluate_plaintext(raw_pt, is_cbc=True, check_nopad_secp=(klen == 32 and iters == 10000))
                        if res is not None:
                            hits.append(f"PBKDF2({md},iter={iters},AES-{klen*8}) | {cname} | pw={pw[:72]!r} -> {res}")
    return evals, pad_ok, hits


def run_evaluation(
    tier1_list: list[bytes],
    tier2_list: list[bytes],
    pair_key_iv_tuples: list[tuple[bytes, bytes]],
) -> tuple[int, int, int, int, float]:
    print("\n" + "=" * 94)
    print("=== [3] MULTI-KDF & LINUX PIPELINE EVALUATION ACROSS 3 TARGET CIPHERTEXTS ===")
    print("=" * 94)

    ct_items = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    print(f"  Tier-1 Core (PBKDF2-10000/2048/1000/1 + CFB/CTR + Oracle): {len(tier1_list)}")
    print(f"  Tier-2 Full (EVP + PBKDF2-1 + Raw -K/-iv): {len(tier2_list)}")

    total_evals = 0
    total_pad_ok = 0
    all_hits: list[str] = []
    secp_direct_hits: list[str] = []
    t0 = time.time()

    # A) Direct SECP256K1 check on all 32B / 64B raw & hex64 buffers
    for pw in tier2_list:
        if len(pw) in (32, 64):
            ok, wallet, off = check_secp_offsets(pw, all_windows=(len(pw) == 32))
            if ok:
                secp_direct_hits.append(f"DIRECT_BUF | off={off} | wallet={wallet} | pw={pw.hex()}")
        if len(pw) == 64:
            try:
                raw_from_hex = bytes.fromhex(pw.decode("ascii"))
                ok, wallet, off = check_secp_offsets(raw_from_hex, all_windows=True)
                if ok:
                    secp_direct_hits.append(f"HEX64_BUF | off={off} | wallet={wallet} | hex={pw.decode('ascii')}")
            except ValueError:
                pass

    n_workers = min(12, max(2, os.cpu_count() or 4))
    tier1_set = set(tier1_list)

    # B) Parallel Fast Pass (EVP + PBKDF2-1 + Raw -K/-iv + CFB/CTR)
    t_fast = time.time()
    c2 = max(1, (len(tier2_list) + n_workers - 1) // n_workers)
    chunks2 = [tier2_list[i : i + c2] for i in range(0, len(tier2_list), c2)]
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for ev, pok, hlist in pool.map(_fast_worker, [(ch, ct_items, tier1_set) for ch in chunks2]):
            total_evals += ev
            total_pad_ok += pok
            all_hits.extend(hlist)

    for rkey, riv in pair_key_iv_tuples:
        for cname, ctb in ct_items:
            total_evals += 1
            raw_pt = aes_decrypt(ctb[16:], rkey, riv, "CBC")
            if gsmg_oracle.unpad_pkcs7(raw_pt) is not None:
                total_pad_ok += 1
            res = evaluate_plaintext(raw_pt, is_cbc=True, check_nopad_secp=False)
            if res is not None:
                all_hits.append(f"PAIR_K_IV(sha256_A,md5_B) | {cname} | k={rkey.hex()[:24]} -> {res}")
    print(f"  [Fast Pass ({n_workers}w)] EVP + PBKDF2(1) + Raw -K/-iv + CFB/CTR done in {time.time() - t_fast:.2f}s | evals={total_evals:,}")

    # C) Tier-1 Core direct `gsmg_oracle.evaluar_candidato_aes` (-nopad SECP256K1) in parallel
    t_core = time.time()
    c1 = max(1, (len(tier1_list) + n_workers - 1) // n_workers)
    chunks1 = [tier1_list[i : i + c1] for i in range(0, len(tier1_list), c1)]
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for ev, hlist in pool.map(_oracle_worker, [(ch, ct_items) for ch in chunks1]):
            total_evals += ev
            all_hits.extend(hlist)
    print(f"  [Core gsmg_oracle ({n_workers}w)] {len(tier1_list) * 6:,} evals done in {time.time() - t_core:.2f}s")

    # D) Parallel PBKDF2 on Tier-1 Core (iters 10000, 2048, 1000 x sha256, md5, sha512)
    t_pbk = time.time()
    iters_tuple = (10000, 2048, 1000)
    mds_tuple = ("sha256", "md5", "sha512")
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for ev, pok, hlist in pool.map(_pbkdf2_worker, [(ch, ct_items, iters_tuple, mds_tuple) for ch in chunks1]):
            total_evals += ev
            total_pad_ok += pok
            all_hits.extend(hlist)
    print(f"  [Parallel PBKDF2 ({n_workers}w)] iters={iters_tuple} x {mds_tuple} done in {time.time() - t_pbk:.2f}s")

    dt_all = time.time() - t0
    real_hits = [h for h in all_hits if "BAJA_ENTROPIA" not in h and "BAJA_ENTROPIA_ESTRUCTURADA" not in h]
    low_ent_hits = [h for h in all_hits if h not in real_hits]

    print("\n  --- SUMMARY ---")
    print(f"  Total AES Decrypts Evaluated: {total_evals:,} in {dt_all:.2f}s")
    print(f"  PKCS#7 Valid Padding Events (stochastic ~1/256): {total_pad_ok:,}")
    print(f"  Real Hits (SECP256K1 / ASCII / WIF / EBCDIC / Salted__): {len(real_hits)}")
    print(f"  Low-Entropy Alerts: {len(low_ent_hits)} | Direct SECP256K1 Buffer Hits: {len(secp_direct_hits)}")
    for h in real_hits[:30]:
        print(f"    [REAL HIT] {h}")
    for h in low_ent_hits[:10]:
        print(f"    [LOW ENT]  {h}")
    for h in secp_direct_hits[:10]:
        print(f"    [SECP HIT] {h}")

    return total_evals, total_pad_ok, len(real_hits), len(secp_direct_hits), dt_all


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out_path = BASE_DIR / "out_exp595b.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        section0_controls_and_ablations()
        section1_inspect_phase32()
        print("\n" + "=" * 94)
        print("=== [2] GENERATING 2019 LINUX BASH / OPENSSL QUIRK POOLS ===")
        print("=" * 94)
        tier1, tier2, pair_kiv = build_candidate_pools()
        print(f"  Built Tier-1={len(tier1)}, Tier-2={len(tier2)}, Pair(K,IV)={len(pair_kiv)}")
        n_ev, n_pad, n_real, n_secp, _ = run_evaluation(tier1, tier2, pair_kiv)
        print("\n" + "=" * 94)
        print(
            f"EXP 595B COMPLETED in {time.time() - t0:.2f}s | Tier1={len(tier1)} | Tier2={len(tier2)} "
            f"| Evals={n_ev:,} | PKCS7_OK={n_pad:,} | Real_Hits={n_real} | Direct_SECP={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
