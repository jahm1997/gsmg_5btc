"""
EXP 598 — Two Untested Hypotheses:
  [A] Periodic-91 (and structural periods 90/92/13/7/63/70/19/30/57/10) & `dbbi`-Spaced
      Zero-Insertion / Zero-Replacement on `faed` (570 chars -> BigInt -> Hex -> Bytes).
  [B] Via 2: Non-English Structured Payloads (`Salted__` / `U2FsdGVkX1` Base64, Base32,
      WIF `5/K/L`, 64-Hex / `0x`, 2-digit & 3-digit ASCII/Byte encodings) in `faed`
      (436 Tokens, 570 chars), `dbbi` (63 Tokens, 91 chars), and `S661` (532 Tokens).

  [0] Positive & Ablation Controls (`/strict-compliance`):
      - `[CTRL 1 PASS]`: `ct_phase2=648B`, `ct_phase3=4090B`, `ct_phase32=2422B (racha=447)`
        via `gsmg_oracle.evaluar_candidato_aes`, plus canonical soup tokenization counts.
      - `[CTRL 2 PASS]`: Zero-insertion on `AGDA_no_o` (`60 -> 63`) recovers
        `b'lastwordsbeforearchichoice'` (`26/26` ASCII) while 1-slot shift fails (`< 15/26`),
        plus synthetic periodic-91 roundtrip & 1-slot shift ablation.
      - `[CTRL 3 PASS]` & `[ABL 1 PASS]`: Non-English detector catches `ct_salphaseion`
        (`U2FsdGVkX1...` -> `Salted__`), planted uncompressed/compressed Base58Check WIFs
        (`5...`, `K...`), planted 64-hex / `0x`-hex keys, and isomorphic `Salted__` hex
        (`53616c7465645f5f`), while rejecting mutated/random noise (`0` false positives).
  [1] Part A — Periodic & `dbbi`-Spaced Zero-Insertion/Replacement on `faed` (570):
      - A1: Periods `[91, 90, 92, 13, 7, 63, 70, 19, 30, 57, 10]` across all offsets `0..P-1`
        (input-period insert, output-period insert, and periodic zero-replacement; `1..9` & `0..8`,
        forward & reversed; Big-Endian & Little-Endian BigInt -> bytes).
      - A2: `dbbi` (91 digits `1..9` & `0..8`, fwd & rev) as run-lengths (`sum=422`, `sum=331`,
        once & cyclic) and as 91-position masks (`b`, `e`, `a`, walls, `bceg`, parity, `a..i`)
        tiled `6*91+24=570` (plus prefix/suffix 91) on `faed` (insert & replace `'0'`).
  [2] Part B (Via 2) — Non-English Targets in `faed` (436 Tokens / 570), `dbbi` (63 Tokens / 91), `S661` (532):
      - B1: Exact repeat/isomorphism scan (`U2FsdGVkX1`, `Salted__`, `53616c7465645f5f`,
        `KNQWY5DFMRPV6`, `ct_salphaseion`, `ct_p32_trailing`, `1GSMG...`, `17ucy...`, SHA-256),
        statistical `IC`/`H`/`u` calibration vs MC random Base64/Base58/Base32/Hex, and
        direct/pairwise (`436 = 4*109 = 2*218`) Base64/Base32/byte projections.
      - B2: 64-char Hex (`<= 16` unique tokens) & 51/52-char WIF feasibility in `dbbi` (63 tokens
        & 91 chars / `dbbi_64` windows) and `faed`/`S661` sliding windows.
      - B3: 2-digit (`570 = 2*285`) & 3-digit (`570 = 3*190`) Base-10 / Base-9 ASCII & Byte
        decodings on `faed` (570) & `dbbi` (91) scanning for `Salted__`, Base64, WIF, Hex, UTF-8.
  [3] Fast Cryptographic Oracle (`<= 2,500` unique passphrases, `< 45s` total, no PBKDF2):
      - Evaluates curated pool via `gsmg_oracle.evaluar_candidato_aes` (`sha256` & `md5`)
        on `ct_salphaseion.txt`, `ct_p32_trailing.txt`, `ct_cosmic.txt`, plus `SECP256K1`.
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
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Sequence

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

TARGET_CTS = ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")

PHASE2_ANS = "causality"
PHASE31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

ALPHA_9 = "abcdefghi"
TRANS_19 = str.maketrans("abcdefghio", "1234567890")
TRANS_08 = str.maketrans("abcdefghio", "0123456789")

B64_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
B64_SET = frozenset(B64_ALPHA.encode("ascii") + b"=")
B32_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
B32_SET = frozenset(B32_ALPHA.encode("ascii") + b"=")
B58_ALPHA = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_INDEX = {ch: i for i, ch in enumerate(B58_ALPHA)}
HEX_FWD = "0123456789abcdef"

_PRINT_TRANS = bytes.maketrans(
    bytes(range(256)),
    bytes(49 if (32 <= i <= 126) else 48 for i in range(256)),
)
_AZ_TRANS = bytes.maketrans(
    bytes(range(256)),
    bytes(49 if ((65 <= i <= 90) or (97 <= i <= 122)) else 48 for i in range(256)),
)
_RACHA_TRANS = bytes.maketrans(
    bytes(range(256)),
    bytes(49 if (32 <= i <= 126 or i in (9, 10, 13)) else 48 for i in range(256)),
)

RE_B64 = re.compile(rb"[A-Za-z0-9+/]{16,}={0,2}")
RE_B32 = re.compile(rb"[A-Z2-7]{16,}={0,6}")
RE_WIF = re.compile(rb"(?:^|[^1-9A-HJ-NP-Za-km-z])([5KL][1-9A-HJ-NP-Za-km-z]{50,51})(?:$|[^1-9A-HJ-NP-Za-km-z])")
RE_HEX64 = re.compile(rb"(?:0x)?[0-9a-fA-F]{64}")

ADDR_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
ADDR_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
M91 = (
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
    "ANDTHEYALSONEEDFUNDSTOLIVE"
).lower()
LASTWORDS = "lastwordsbeforearchichoice"


class TeeLogger:
    """Duplicates stdout to a UTF-8 file while preserving terminal output."""

    def __init__(self, out_path: Path) -> None:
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


def load_ct(name: str) -> bytes:
    """Loads an OpenSSL ciphertext file (raw or base64-encoded)."""
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_soup() -> dict[str, str]:
    """Extracts canonical segments from sopa_salphaseion_cruda.txt."""
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw.split("z")
    return {
        "raw": raw,
        "dbbi": p0[:91],
        "abba1": p0[91:195],
        "faed": p0[195:],
        "s661": p0[:91] + p0[195:],
        "agda": agda,
        "cfob": cfob,
        "p3": p3,
        "p4": p4,
        "abba2": p4[:40],
    }


def sha256_hex(data: str | bytes) -> str:
    b = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(b).hexdigest()


def tokenize_escapes(s: str, escapes: set[str] | frozenset[str]) -> list[str]:
    """Greedy left-to-right straddling checkerboard tokenization."""
    out: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] in escapes and i + 1 < n:
            out.append(s[i : i + 2])
            i += 2
        else:
            out.append(s[i])
            i += 1
    return out


def decode_bigint_be_le(dec_str: str) -> tuple[bytes, bytes]:
    """Converts decimal string -> BigInt -> minimal big-endian and little-endian bytes."""
    clean = dec_str.lstrip("0")
    if not clean:
        return b"\x00", b"\x00"
    val = int(clean, 10)
    nb = max(1, (val.bit_length() + 7) // 8)
    be = val.to_bytes(nb, "big")
    return be, be[::-1]


def ascii_metrics(bs: bytes) -> tuple[float, int, int, int]:
    """Returns `(printable_ratio, printable_count, az_count, max_printable_streak)` in C-speed."""
    if not bs:
        return 0.0, 0, 0, 0
    pr = bs.translate(_PRINT_TRANS).count(b"1")
    az = bs.translate(_AZ_TRANS).count(b"1")
    run = len(max(bs.translate(_RACHA_TRANS).split(b"0"), key=len))
    return pr / len(bs), pr, az, run


def index_of_coincidence(seq: Sequence[str] | Sequence[int]) -> float:
    """Friedman Index of Coincidence."""
    n = len(seq)
    if n < 2:
        return 0.0
    cnt = Counter(seq)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def shannon_entropy_seq(seq: Sequence[str] | Sequence[int]) -> float:
    """Shannon entropy (bits/symbol) of any discrete sequence."""
    n = len(seq)
    if n == 0:
        return 0.0
    cnt = Counter(seq)
    return -sum((v / n) * math.log2(v / n) for v in cnt.values())


def canon_pattern(seq: Sequence) -> tuple[int, ...]:
    """Canonical first-appearance isomorphism signature for any sequence."""
    mp: dict = {}
    out: list[int] = []
    for item in seq:
        idx = mp.get(item)
        if idx is None:
            idx = len(mp)
            mp[item] = idx
        out.append(idx)
    return tuple(out)


def base58_encode_check(payload: bytes) -> str:
    """Base58Check encoder (used for WIF positive controls)."""
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    full = payload + chk
    num = int.from_bytes(full, "big")
    chars: list[str] = []
    while num > 0:
        num, rem = divmod(num, 58)
        chars.append(B58_ALPHA[rem])
    for b in full:
        if b == 0:
            chars.append("1")
        else:
            break
    return "".join(reversed(chars))


def base58_decode_check(s: str) -> tuple[bool, bytes | None, str]:
    """Base58Check decoder and WIF validator."""
    if not s or any(ch not in B58_INDEX for ch in s):
        return False, None, "invalid_char"
    num = 0
    for ch in s:
        num = num * 58 + B58_INDEX[ch]
    raw = num.to_bytes((num.bit_length() + 7) // 8, "big") if num else b""
    pad = 0
    for ch in s:
        if ch == "1":
            pad += 1
        else:
            break
    full = b"\x00" * pad + raw
    if len(full) < 5:
        return False, None, "too_short"
    payload, chk = full[:-4], full[-4:]
    if hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4] != chk:
        return False, None, "bad_checksum"
    if payload[0] in (0x80, 0xEF):
        if len(payload) == 33:
            return True, payload[1:], "WIF_UNCOMPRESSED"
        if len(payload) == 34 and payload[-1] == 0x01:
            return True, payload[1:33], "WIF_COMPRESSED"
    return True, payload, f"B58CHECK_V{payload[0]:02x}"


def detect_non_english_bytes(
    bs: bytes,
    check_utf8_print: bool = True,
    check_hex64: bool = True,
) -> dict[str, object]:
    """
    Fast lossless scanner for Salted__, Base64(U2FsdGVkX1/Salted__), Base32,
    WIF (regex + Base58Check), 64-Hex / 0x-Hex, Salted__ hex, and valid UTF-8.
    """
    n = len(bs)
    if n == 0:
        return {"hits": [], "ratio": 0.0, "run": 0, "utf8_ok": False, "n": 0, "secp_keys": []}

    hits: list[str] = []
    secp_keys: list[bytes] = []

    has_salted = b"Salted__" in bs
    if bs.startswith(b"Salted__"):
        hits.append("SALTED_PREFIX")
    elif has_salted:
        hits.append("SALTED_EMBEDDED")

    if b"U2FsdGVkX1" in bs:
        hits.append("B64_U2FSD_LITERAL")
    if b"53616c7465645f5f" in bs or b"53616C7465645F5F" in bs:
        hits.append("HEX_SALTED_LITERAL")
    if b"KNQWY5DFMRPV6" in bs:
        hits.append("B32_SALTED_LITERAL")

    pr = bs.translate(_PRINT_TRANS).count(b"1")
    ratio = pr / n
    run = len(max(bs.translate(_RACHA_TRANS).split(b"0"), key=len))

    utf8_ok = False
    if check_utf8_print and (ratio >= 0.70 or n <= 96):
        try:
            txt = bs.decode("utf-8", errors="strict")
            if all(ch.isprintable() or ch in "\r\n\t" for ch in txt) and len(txt) >= 12:
                utf8_ok = True
                if ratio >= 0.85 and len(txt) >= 16:
                    hits.append("UTF8_PRINTABLE")
        except UnicodeDecodeError:
            pass

    # Only run regex / Base64 / Base32 / WIF / Hex decoding when printable streak >= 12 or hits exist
    if run >= 12 or ratio >= 0.65 or hits:
        for m in RE_B64.finditer(bs):
            tok = m.group(0)
            padded = tok + b"=" * ((-len(tok)) % 4)
            try:
                dec = base64.b64decode(padded, validate=True)
                if dec.startswith(b"Salted__") or b"Salted__" in dec:
                    hits.append(f"B64_DEC_SALTED({len(dec)}B)")
                elif len(dec) >= 12 and (dec.translate(_PRINT_TRANS).count(b"1") / len(dec)) >= 0.85:
                    hits.append(f"B64_DEC_PRINT({len(dec)}B)")
            except Exception:
                pass

        for m in RE_B32.finditer(bs):
            tok = m.group(0)
            padded = tok + b"=" * ((-len(tok)) % 8)
            try:
                dec = base64.b32decode(padded, casefold=False)
                if dec.startswith(b"Salted__") or b"Salted__" in dec:
                    hits.append(f"B32_DEC_SALTED({len(dec)}B)")
                elif len(dec) >= 12 and (dec.translate(_PRINT_TRANS).count(b"1") / len(dec)) >= 0.85:
                    hits.append(f"B32_DEC_PRINT({len(dec)}B)")
            except Exception:
                pass

        for m in RE_WIF.finditer(bs):
            w_str = m.group(1).decode("ascii")
            if len(w_str) in (51, 52):
                ok, payload, kind = base58_decode_check(w_str)
                if ok and payload is not None and len(payload) == 32:
                    hits.append(f"WIF_VALID({kind})")
                    secp_keys.append(payload)
                else:
                    hits.append(f"WIF_REGEX_BADCHK({len(w_str)})")

        if check_hex64:
            for m in RE_HEX64.finditer(bs):
                hx = m.group(0).decode("ascii")
                hx64 = hx[2:] if hx.startswith("0x") else hx
                hits.append("HEX64_PREFIX_0X" if hx.startswith("0x") else "HEX64_STR")
                secp_keys.append(bytes.fromhex(hx64))

    return {
        "hits": list(dict.fromkeys(hits)),
        "ratio": ratio,
        "run": run,
        "utf8_ok": utf8_ok,
        "n": n,
        "secp_keys": secp_keys,
    }


def periodic_zero_insert_input(s: str, period: int, offset: int) -> str:
    """Inserts `'0'` before every input index `i` where `i % period == offset`."""
    out: list[str] = []
    for i, ch in enumerate(s):
        if i % period == offset:
            out.append("0")
        out.append(ch)
    return "".join(out)


def periodic_zero_insert_output(s: str, period: int, offset: int) -> str:
    """Places `'0'` at output indices `k % period == offset`, filling all 570 digits elsewhere."""
    out: list[str] = []
    src_i = 0
    out_i = 0
    n = len(s)
    while src_i < n:
        if out_i % period == offset:
            out.append("0")
        else:
            out.append(s[src_i])
            src_i += 1
        out_i += 1
    return "".join(out)


def periodic_zero_replace(s: str, period: int, offset: int) -> str:
    """Replaces characters at `i % period == offset` with `'0'`."""
    return "".join("0" if (i % period == offset) else ch for i, ch in enumerate(s))


class CandidateCurator:
    """Prioritized deduplicated candidate registry strictly bounded by `max_oracle`."""

    def __init__(self, max_oracle: int = 2450) -> None:
        self.max_oracle = max_oracle
        self.tier1: list[bytes] = []
        self.tier2: list[bytes] = []
        self.seen: set[bytes] = set()
        self.secp_32b: dict[bytes, str] = {}

    def add(self, cand: str | bytes, label: str = "", tier: int = 1, check_secp: bool = True) -> None:
        if not cand:
            return
        raw = cand.encode("latin1") if isinstance(cand, str) else cand
        if not raw:
            return
        if check_secp:
            if len(raw) == 32:
                self.secp_32b.setdefault(raw, label or "raw32")
            self.secp_32b.setdefault(hashlib.sha256(raw).digest(), f"{label}:sha256")
        if raw in self.seen:
            return
        self.seen.add(raw)
        if tier == 1:
            self.tier1.append(raw)
        else:
            self.tier2.append(raw)

    def add_secp_only(self, key32: bytes, label: str) -> None:
        if len(key32) == 32:
            self.secp_32b.setdefault(key32, label)

    def build_pool(self) -> tuple[list[bytes], dict[str, int]]:
        """Builds unique passphrase list (raw + sha256_hex) strictly <= `max_oracle`."""
        pool: list[bytes] = []
        seen_pool: set[bytes] = set()
        dropped = 0

        def push(pw: bytes) -> bool:
            if pw in seen_pool:
                return True
            if len(pool) >= self.max_oracle:
                return False
            seen_pool.add(pw)
            pool.append(pw)
            return True

        for raw in self.tier1 + self.tier2:
            if not push(raw):
                dropped += 1
                continue
            if not (len(raw) == 64 and all(c in b"0123456789abcdefABCDEF" for c in raw)):
                h_hex = hashlib.sha256(raw).hexdigest().encode("ascii")
                push(h_hex)

        return pool, {
            "tier1": len(self.tier1),
            "tier2": len(self.tier2),
            "total_raw": len(self.seen),
            "oracle_unique": len(pool),
            "dropped_raw": dropped,
            "secp_32b": len(self.secp_32b),
        }


def section0_controls() -> dict[str, object]:
    """[0] Positive & Ablation Controls (`/strict-compliance`)."""
    print("=" * 94)
    print("=== [0] POSITIVE & ABLATION CONTROLS (/strict-compliance) ===")
    print("=" * 94)

    # CTRL 1: Real solved phases via gsmg_oracle.evaluar_candidato_aes
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha256_hex(PHASE2_ANS).encode(), md="sha256")
    r3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), PHASE31_HASH.encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), sha256_hex(PHASE32_ANS).encode(), md="sha256")
    assert r2 is not None and len(r2["pt"]) == 648 and r2["racha"] == 648
    assert r3 is not None and len(r3["pt"]) == 4090 and r3["racha"] == 4090
    assert r32 is not None and len(r32["pt"]) == 2422 and r32["racha"] == 447

    soup = load_soup()
    dbbi, faed, s661 = soup["dbbi"], soup["faed"], soup["s661"]
    assert len(dbbi) == 91 and len(faed) == 570 and len(s661) == 661
    toks_faed_fwd = tokenize_escapes(faed, {"g", "i"})
    toks_faed_rev = tokenize_escapes(faed[::-1], {"g", "i"})
    toks_dbbi_fwd = tokenize_escapes(dbbi, {"b", "e"})
    toks_dbbi_rev = tokenize_escapes(dbbi[::-1], {"b", "e"})
    toks_s661_fwd = tokenize_escapes(s661, {"b", "e"})
    assert len(toks_faed_fwd) == 436 and len(set(toks_faed_fwd)) == 25
    assert len(toks_faed_rev) == 436 and len(set(toks_faed_rev)) == 25
    assert len(toks_dbbi_fwd) == 63 and len(set(toks_dbbi_fwd)) == 19
    assert len(toks_dbbi_rev) == 63 and len(set(toks_dbbi_rev)) == 16
    assert len(toks_s661_fwd) == 532 and len(set(toks_s661_fwd)) == 25

    print(
        f"  [CTRL 1 PASS] ct_phase2={len(r2['pt'])}B (racha={r2['racha']}) | "
        f"ct_phase3={len(r3['pt'])}B (racha={r3['racha']}) | "
        f"ct_phase32={len(r32['pt'])}B (racha={r32['racha']})"
    )
    print(
        f"    Soup tokens: faed(g,i)=436 (u=25 fwd/rev) | dbbi(b,e)=63 (u=19 fwd / u=16 rev) | "
        f"S661(b,e)=532 (u=25)"
    )

    # CTRL 2: AGDA_no_o zero-insertion (60 -> 63) + 1-slot shift ablation + periodic-91 roundtrip
    agda_str = soup["agda"]
    o_idx = [i for i, ch in enumerate(agda_str) if ch == "o"]
    assert len(agda_str) == 63 and o_idx == [6, 31, 51]
    agda_no_o = agda_str.replace("o", "").translate(TRANS_19)
    assert len(agda_no_o) == 60

    def insert_zeros_output_positions(digits_no_z: str, zero_positions: set[int], total_len: int) -> str:
        it = iter(digits_no_z)
        return "".join("0" if k in zero_positions else next(it) for k in range(total_len))

    agda_restored, _ = decode_bigint_be_le(insert_zeros_output_positions(agda_no_o, set(o_idx), 63))
    agda_shift_p1, _ = decode_bigint_be_le(insert_zeros_output_positions(agda_no_o, {p + 1 for p in o_idx}, 63))
    agda_shift_m1, _ = decode_bigint_be_le(insert_zeros_output_positions(agda_no_o, {p - 1 for p in o_idx}, 63))
    _, pr0, _, _ = ascii_metrics(agda_restored)
    _, pr_p1, _, _ = ascii_metrics(agda_shift_p1)
    _, pr_m1, _, _ = ascii_metrics(agda_shift_m1)
    assert agda_restored == LASTWORDS.encode("ascii") and pr0 == 26
    assert pr_p1 < 15 and pr_m1 < 15

    # Synthetic periodic-91 roundtrip on faed-sized digit stream
    syn_570 = faed.translate(TRANS_19)
    syn_ins = periodic_zero_insert_output(syn_570, 91, 17)
    syn_be, _ = decode_bigint_be_le(syn_ins)
    syn_recovered_digits = syn_ins.replace("0", "")
    assert syn_recovered_digits == syn_570
    syn_re_be, _ = decode_bigint_be_le(periodic_zero_insert_output(syn_recovered_digits, 91, 17))
    syn_shift_be, _ = decode_bigint_be_le(periodic_zero_insert_output(syn_recovered_digits, 91, 18))
    assert syn_re_be == syn_be and syn_shift_be != syn_be
    print(
        f"  [CTRL 2 PASS] AGDA_no_o (60->63): exact={agda_restored!r} ({pr0}/26 ASCII) | "
        f"shift+1={pr_p1}/26 (<15), shift-1={pr_m1}/26 (<15) | periodic-91(off=17) roundtrip OK"
    )

    # CTRL 3 & ABL 1: Non-English detector controls (Salted__ Base64, WIF 5/K, Hex64, Isomorphism) + Noise ablation
    ct_salph_b64 = b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split())
    det_salph = detect_non_english_bytes(ct_salph_b64)
    assert "B64_U2FSD_LITERAL" in det_salph["hits"] and any(h.startswith("B64_DEC_SALTED") for h in det_salph["hits"])

    planted_key32 = hashlib.sha256(b"EXP598_CTRL3_WIF_HEX_KEY").digest()
    planted_wif_5 = base58_encode_check(b"\x80" + planted_key32)
    planted_wif_k = base58_encode_check(b"\x80" + planted_key32 + b"\x01")
    assert planted_wif_5.startswith("5") and len(planted_wif_5) == 51
    assert planted_wif_k[0] in ("K", "L") and len(planted_wif_k) == 52
    det_w5 = detect_non_english_bytes(f"prefix:{planted_wif_5}:end".encode("ascii"))
    det_wk = detect_non_english_bytes(planted_wif_k.encode("ascii"))
    assert "WIF_VALID(WIF_UNCOMPRESSED)" in det_w5["hits"] and planted_key32 in det_w5["secp_keys"]
    assert "WIF_VALID(WIF_COMPRESSED)" in det_wk["hits"] and planted_key32 in det_wk["secp_keys"]

    planted_hex64 = planted_key32.hex()
    det_hx = detect_non_english_bytes(f"0x{planted_hex64}".encode("ascii"))
    assert "HEX64_PREFIX_0X" in det_hx["hits"] and planted_key32 in det_hx["secp_keys"]

    # Isomorphism control: Salted__ hex & U2FsdGVkX1 homophonic mapping
    salted_hex_pat = canon_pattern("53616c7465645f5f")
    hom_salted = ["t" + str(ord(c)) for c in "53616c7465645f5f"]
    assert canon_pattern(hom_salted) == salted_hex_pat

    # ABL 1: 1-char mutated Base64, 1-char mutated WIF, and 50 random 240B + 50 random 436-tok streams
    mut_salph_b64 = b"X" + ct_salph_b64[1:]
    det_mut_b64 = detect_non_english_bytes(mut_salph_b64)
    assert not any("SALTED" in str(h) for h in det_mut_b64["hits"])

    mut_wif = planted_wif_k[:-1] + ("2" if planted_wif_k[-1] != "2" else "3")
    det_mut_wif = detect_non_english_bytes(mut_wif.encode("ascii"))
    assert not any(str(h).startswith("WIF_VALID") for h in det_mut_wif["hits"])

    rng = random.Random(598)
    fp_bytes = 0
    for _ in range(50):
        rb = bytes(rng.randrange(256) for _ in range(240))
        d_rb = detect_non_english_bytes(rb)
        if d_rb["hits"]:
            fp_bytes += 1
    fp_iso = 0
    pool_25 = [f"T{k}" for k in range(25)]
    for _ in range(50):
        rseq = [rng.choice(pool_25) for _ in range(436)]
        for i in range(len(rseq) - 15):
            if rseq[i] == rseq[i + 9] and rseq[i + 2] == rseq[i + 4] and canon_pattern(rseq[i : i + 16]) == salted_hex_pat:
                fp_iso += 1
    assert fp_bytes == 0 and fp_iso == 0
    print(
        f"  [CTRL 3 PASS] Detected ct_salphaseion ({det_salph['hits']}), planted WIF-5 ({len(planted_wif_5)}c) & "
        f"WIF-{planted_wif_k[0]} ({len(planted_wif_k)}c), 0x+64hex ({len(planted_hex64)}c), & Salted__-hex iso!"
    )
    print(
        f"  [ABL 1 PASS] Mutated B64/WIF rejected cleanly; 50x random 240B FP={fp_bytes}/50, "
        f"50x random 436-tok Salted__-hex iso FP={fp_iso}/50."
    )

    return {
        "soup": soup,
        "toks_faed_fwd": toks_faed_fwd,
        "toks_faed_rev": toks_faed_rev,
        "toks_dbbi_fwd": toks_dbbi_fwd,
        "toks_dbbi_rev": toks_dbbi_rev,
        "toks_s661_fwd": toks_s661_fwd,
    }


def section1_part_a(soup: dict[str, str], curator: CandidateCurator) -> dict[str, object]:
    """[1] Part A — Periodic-91 & `dbbi`-Spaced Zero-Insertion/Replacement on `faed` (570)."""
    print("\n" + "=" * 94)
    print("=== [1] PART A — PERIODIC-91 & dbbi-SPACED ZERO-INSERTION/REPLACEMENT ON faed (570) ===")
    print("=" * 94)

    faed = soup["faed"]
    dbbi = soup["dbbi"]
    faed_bases = [
        ("faed_19", faed.translate(TRANS_19)),
        ("faed_08", faed.translate(TRANS_08)),
        ("faed_rev_19", faed[::-1].translate(TRANS_19)),
        ("faed_rev_08", faed[::-1].translate(TRANS_08)),
    ]

    all_hits: list[tuple[str, list[str], bytes]] = []
    top_ratio: list[tuple[float, int, int, str, bytes]] = []
    top_run: list[tuple[int, float, int, str, bytes]] = []
    utf8_count = 0
    eval_variants = 0
    eval_buffers = 0

    def inspect_dec_string(label: str, s_dec: str, tier: int = 2, record_oracle: bool = False) -> None:
        nonlocal utf8_count, eval_variants, eval_buffers
        eval_variants += 1
        be, le = decode_bigint_be_le(s_dec)
        for end_tag, bs in (("BE", be), ("LE", le)):
            eval_buffers += 1
            det = detect_non_english_bytes(bs)
            ratio = float(det["ratio"])
            run = int(det["run"])
            if det["utf8_ok"]:
                utf8_count += 1
            lbl_full = f"{label}:{end_tag}"
            if det["hits"]:
                all_hits.append((lbl_full, list(det["hits"]), bs))
                curator.add(bs, lbl_full, tier=1)
                for k32 in det["secp_keys"]:
                    curator.add_secp_only(k32, lbl_full)
            top_ratio.append((ratio, run, len(bs), lbl_full, bs))
            top_run.append((run, ratio, len(bs), lbl_full, bs))
            if ratio >= 0.60 or run >= 10:
                curator.add(bs, lbl_full, tier=1)
            elif record_oracle:
                curator.add(bs, lbl_full, tier=tier, check_secp=False)
        if len(top_ratio) > 600:
            top_ratio.sort(key=lambda t: (t[0], t[1]), reverse=True)
            del top_ratio[40:]
            top_run.sort(key=lambda t: (t[0], t[1]), reverse=True)
            del top_run[40:]

    # Baseline faed unchanged
    for bname, bdig in faed_bases:
        inspect_dec_string(f"A0:baseline:{bname}", bdig, tier=1, record_oracle=True)

    # A1: Periodic zero-insertion & zero-replacement
    periods = (91, 90, 92, 13, 7, 63, 70, 19, 30, 57, 10)
    a1_start_variants = eval_variants
    for p in periods:
        for off in range(p):
            for bname, bdig in faed_bases:
                is_canon = (p in (91, 90, 92, 13, 19, 30, 57, 63, 70, 7, 10) and off == 0 and bname == "faed_19")
                s_in = periodic_zero_insert_input(bdig, p, off)
                inspect_dec_string(f"A1:ins_in:P{p}:off{off}:{bname}", s_in, tier=2, record_oracle=is_canon)
                if off == 0 and len(bdig) % p == 0:
                    inspect_dec_string(f"A1:ins_in_tail0:P{p}:{bname}", bdig + "0", tier=2, record_oracle=(p in (19, 30, 57, 10) and bname == "faed_19"))
                s_out = periodic_zero_insert_output(bdig, p, off)
                inspect_dec_string(f"A1:ins_out:P{p}:off{off}:{bname}", s_out, tier=2, record_oracle=is_canon)
                s_rep = periodic_zero_replace(bdig, p, off)
                inspect_dec_string(f"A1:rep:P{p}:off{off}:{bname}", s_rep, tier=2, record_oracle=is_canon)

    a1_variants = eval_variants - a1_start_variants
    print(
        f"  [A1] Periodic periods={periods} (all offsets 0..P-1, ins_in/ins_out/rep, 1..9 & 0..8, fwd/rev): "
        f"{a1_variants} variants ({a1_variants * 2} BE/LE buffers)"
    )

    # A2: dbbi as Zero-Spacing / Mask on faed
    a2_start_variants = eval_variants
    dbbi_steps = {
        "dbbi_19": [ord(c) - 96 for c in dbbi],
        "dbbi_08": [ord(c) - 97 for c in dbbi],
        "dbbi_rev_19": [ord(c) - 96 for c in dbbi[::-1]],
        "dbbi_rev_08": [ord(c) - 97 for c in dbbi[::-1]],
    }
    assert sum(dbbi_steps["dbbi_19"]) == 422 and sum(dbbi_steps["dbbi_08"]) == 331

    for sname, steps in dbbi_steps.items():
        for bname, bdig in faed_bases:
            n = len(bdig)
            # 1) Non-cyclic (once): 91 steps then tail
            for lead0 in (False, True):
                out_ins: list[str] = ["0"] if lead0 else []
                pos = 0
                rep_chars = list(bdig)
                for st in steps:
                    if pos >= n:
                        break
                    nxt = min(n, pos + st)
                    out_ins.append(bdig[pos:nxt])
                    out_ins.append("0")
                    if nxt < n:
                        rep_chars[nxt] = "0"
                    pos = nxt
                if pos < n:
                    out_ins.append(bdig[pos:])
                is_c = (sname == "dbbi_19" and bname == "faed_19" and not lead0)
                inspect_dec_string(f"A2:rlen_once_ins:{sname}:lead{int(lead0)}:{bname}", "".join(out_ins), tier=1 if is_c else 2, record_oracle=is_c)
                if not lead0:
                    inspect_dec_string(f"A2:rlen_once_rep:{sname}:{bname}", "".join(rep_chars), tier=1 if is_c else 2, record_oracle=is_c)

            # 2) Cyclic extension up to 570
            for lead0 in (False, True):
                out_cyc: list[str] = ["0"] if lead0 else []
                pos = 0
                k_step = 0
                rep_cyc = list(bdig)
                while pos < n:
                    st = steps[k_step % 91]
                    k_step += 1
                    nxt = min(n, pos + st)
                    out_cyc.append(bdig[pos:nxt])
                    if nxt < n:
                        out_cyc.append("0")
                        rep_cyc[nxt] = "0"
                    elif st == 0:
                        out_cyc.append("0")
                    pos = nxt
                    if st == 0 and k_step > 1000:
                        break
                is_c = (sname == "dbbi_19" and bname == "faed_19" and not lead0)
                inspect_dec_string(f"A2:rlen_cyc_ins:{sname}:lead{int(lead0)}:{bname}", "".join(out_cyc), tier=1 if is_c else 2, record_oracle=is_c)
                if not lead0:
                    inspect_dec_string(f"A2:rlen_cyc_rep:{sname}:{bname}", "".join(rep_cyc), tier=1 if is_c else 2, record_oracle=is_c)

    # dbbi 91-position masks (6*91=546 + 24, prefix 91, suffix 91)
    c4610_walls = {r * 13 + c for r in range(7) for c in (4, 6, 10)}
    canon_walls = {r * 13 + c for r in range(7) for c in ((4, 6, 10) if r < 5 else (4, 6, 11))}
    mask_sets: dict[str, set[int]] = {
        "b25": {i for i, c in enumerate(dbbi) if c == "b"},
        "e18": {i for i, c in enumerate(dbbi) if c == "e"},
        "a3": {i for i, c in enumerate(dbbi) if c == "a"},
        "be43": {i for i, c in enumerate(dbbi) if c in ("b", "e")},
        "ba28": {i for i, c in enumerate(dbbi) if c in ("b", "a")},
        "walls_c4610": c4610_walls,
        "walls_canon": canon_walls,
        "bwalls15": {i for i in c4610_walls if dbbi[i] == "b"},
        "bwalls17": {i for i in canon_walls if dbbi[i] == "b"},
        "primes_bceg": {i for i, c in enumerate(dbbi) if c in "bceg"},
        "even_19": {i for i, c in enumerate(dbbi) if (ord(c) - 96) % 2 == 0},
        "odd_19": {i for i, c in enumerate(dbbi) if (ord(c) - 96) % 2 == 1},
    }
    for ch in ALPHA_9:
        if ch not in ("a", "b", "e"):
            mask_sets[f"ch_{ch}"] = {i for i, c in enumerate(dbbi) if c == ch}

    for mname, mset in mask_sets.items():
        pos_tile = {i for i in range(570) if (i % 91) in mset}
        pos_pref = set(mset)
        pos_suff = {570 - 91 + i for i in mset}
        for pname, pset in (("tile6x91", pos_tile), ("pref91", pos_pref), ("suff91", pos_suff)):
            for bname, bdig in faed_bases:
                is_c = (pname == "tile6x91" and mname in ("b25", "e18", "a3", "walls_c4610", "bwalls15") and bname == "faed_19")
                s_bef = "".join(("0" + c) if i in pset else c for i, c in enumerate(bdig))
                s_aft = "".join((c + "0") if i in pset else c for i, c in enumerate(bdig))
                s_rep = "".join("0" if i in pset else c for i, c in enumerate(bdig))
                inspect_dec_string(f"A2:mask_bef:{mname}:{pname}:{bname}", s_bef, tier=2, record_oracle=is_c)
                inspect_dec_string(f"A2:mask_aft:{mname}:{pname}:{bname}", s_aft, tier=2, record_oracle=is_c)
                inspect_dec_string(f"A2:mask_rep:{mname}:{pname}:{bname}", s_rep, tier=2, record_oracle=is_c)

    # Also character-equality mask dbbi[i%91] == faed[i]
    eq_pos = {i for i in range(570) if dbbi[i % 91] == faed[i]}
    for bname, bdig in faed_bases:
        inspect_dec_string(f"A2:eq_bef:{bname}", "".join(("0" + c) if i in eq_pos else c for i, c in enumerate(bdig)), tier=2, record_oracle=(bname == "faed_19"))
        inspect_dec_string(f"A2:eq_rep:{bname}", "".join("0" if i in eq_pos else c for i, c in enumerate(bdig)), tier=2, record_oracle=(bname == "faed_19"))

    a2_variants = eval_variants - a2_start_variants
    top_ratio.sort(key=lambda t: (t[0], t[1]), reverse=True)
    top_run.sort(key=lambda t: (t[0], t[1]), reverse=True)
    for ratio, run, blen, lbl, bs in top_ratio[:8]:
        curator.add(bs, f"top_ratio:{lbl}", tier=1)
    for run, ratio, blen, lbl, bs in top_run[:8]:
        curator.add(bs, f"top_run:{lbl}", tier=1)
    print(
        f"  [A2] dbbi run-length & 91-mask projections: {a2_variants} variants ({a2_variants * 2} BE/LE buffers)"
    )
    print(
        f"  [Part A Totals] Variants={eval_variants} | BE/LE Buffers={eval_buffers} | "
        f"Non-English Structural Hits={len(all_hits)} | Valid UTF-8={utf8_count}"
    )
    for lbl, hits, bs in all_hits[:10]:
        print(f"    [HIT] {lbl}: {hits} | {bs[:48]!r}")
    print("  Top 5 Part A by Printable ASCII Ratio:")
    for ratio, run, blen, lbl, bs in top_ratio[:5]:
        print(f"    ratio={ratio*100:5.2f}% run={run:2d} len={blen:3d}B [{lbl}] -> {bs[:24]!r}")
    print("  Top 5 Part A by Max Printable Streak:")
    for run, ratio, blen, lbl, bs in top_run[:5]:
        print(f"    run={run:2d} ratio={ratio*100:5.2f}% len={blen:3d}B [{lbl}] -> {bs[:24]!r}")

    return {
        "variants": eval_variants,
        "buffers": eval_buffers,
        "hits": all_hits,
        "utf8_count": utf8_count,
        "best_ratio": top_ratio[0] if top_ratio else None,
        "best_run": top_run[0] if top_run else None,
    }


def section2_part_b(ctx: dict[str, object], curator: CandidateCurator) -> dict[str, object]:
    """[2] Part B (Via 2) — Non-English Targets (Base64/Base32/WIF/Hex/2-3 Digit) in `faed`, `dbbi`, `S661`."""
    print("\n" + "=" * 94)
    print("=== [2] PART B (VIA 2) — NON-ENGLISH TARGETS (B64 / B32 / WIF / HEX / 2-3 DIGIT) ===")
    print("=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    dbbi, faed, s661 = soup["dbbi"], soup["faed"], soup["s661"]
    toks_faed_fwd: list[str] = ctx["toks_faed_fwd"]  # type: ignore[assignment]
    toks_faed_rev: list[str] = ctx["toks_faed_rev"]  # type: ignore[assignment]
    toks_dbbi_fwd: list[str] = ctx["toks_dbbi_fwd"]  # type: ignore[assignment]
    toks_dbbi_rev: list[str] = ctx["toks_dbbi_rev"]  # type: ignore[assignment]
    toks_s661_fwd: list[str] = ctx["toks_s661_fwd"]  # type: ignore[assignment]

    ct_salph_b64 = "".join((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").split())
    ct_p32t_b64 = "".join((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").split())
    ct_cosmic_b64 = "".join((BASE_DIR / "ct_cosmic.txt").read_text(encoding="utf-8").split())

    # ------------------------------------------------------------------
    # B1: Statistical Profile & Exact Pattern-Isomorphism Scan
    # ------------------------------------------------------------------
    print("  [B1] Alphabet/IC/Entropy Profile & Pattern-Isomorphism Scan:")
    streams = [
        ("faed_gi_fwd(436)", toks_faed_fwd),
        ("faed_gi_rev(436)", toks_faed_rev),
        ("dbbi_be_fwd(63)", toks_dbbi_fwd),
        ("dbbi_be_rev(63)", toks_dbbi_rev),
        ("dbbi_raw(91)", list(dbbi)),
        ("s661_be_fwd(532)", toks_s661_fwd),
        ("ct_salph_b64(128)", list(ct_salph_b64)),
        ("ct_p32t_b64(128)", list(ct_p32t_b64)),
    ]
    for name, seq in streams:
        u = len(set(seq))
        ic = index_of_coincidence(seq)
        ent = shannon_entropy_seq(seq)
        w10_dist = sum(len(set(seq[i : i + 10])) == 10 for i in range(max(0, len(seq) - 9)))
        w52_u = [len(set(seq[i : i + 52])) for i in range(max(0, len(seq) - 51))]
        w64_u = [len(set(seq[i : i + 64])) for i in range(max(0, len(seq) - 63))]
        w128_u = [len(set(seq[i : i + 128])) for i in range(max(0, len(seq) - 127))]
        w52_s = f"{min(w52_u)}..{max(w52_u)}" if w52_u else "-"
        w64_s = f"{min(w64_u)}..{max(w64_u)}" if w64_u else "-"
        w128_s = f"{min(w128_u)}..{max(w128_u)}" if w128_u else "-"
        print(
            f"    {name:19s} | n={len(seq):3d} u={u:2d} IC={ic:.5f} H={ent:.4f}b | "
            f"u10_exact={w10_dist:2d} w52_u={w52_s:6s} w64_u={w64_s:6s} w128_u={w128_s}"
        )

    # Monte Carlo reference baselines (200 draws each) for random Base64, Base58 WIF, Base32, Hex64
    rng = random.Random(5980)
    sim_specs = [
        ("MC_Base64(436)", B64_ALPHA, 436),
        ("MC_Base64(128)", B64_ALPHA, 128),
        ("MC_Base32(436)", B32_ALPHA, 436),
        ("MC_Base58_WIF(52)", B58_ALPHA, 52),
        ("MC_Hex64(64)", HEX_FWD, 64),
    ]
    for sname, alph, slen in sim_specs:
        us, ics, hs = [], [], []
        for _ in range(200):
            draw = [rng.choice(alph) for _ in range(slen)]
            us.append(len(set(draw)))
            ics.append(index_of_coincidence(draw))
            hs.append(shannon_entropy_seq(draw))
        print(
            f"    {sname:19s} | u={min(us)}..{max(us)} (mean={sum(us)/200:.1f}) | "
            f"IC={sum(ics)/200:.5f} | H={sum(hs)/200:.4f}b"
        )

    # Canonical patterns to scan against all token/char streams
    pattern_targets = [
        ("Salted__", list("Salted__")),
        ("Salted___hex(16)", list("53616c7465645f5f")),
        ("Salted___b32(16)", list("KNQWY5DFMRPV6===")),
        ("Salted___b32_13", list("KNQWY5DFMRPV6")),
        ("U2FsdGVkX1(10)", list("U2FsdGVkX1")),
        ("ct_salph[:16]", list(ct_salph_b64[:16])),
        ("ct_salph[:32]", list(ct_salph_b64[:32])),
        ("ct_salph[:64]", list(ct_salph_b64[:64])),
        ("ct_salph(128)", list(ct_salph_b64)),
        ("ct_p32t[:16]", list(ct_p32t_b64[:16])),
        ("ct_p32t[:32]", list(ct_p32t_b64[:32])),
        ("ct_p32t(128)", list(ct_p32t_b64)),
        ("ct_cosmic[:16]", list(ct_cosmic_b64[:16])),
        ("ADDR_HALF(34)", list(ADDR_HALF)),
        ("ADDR_LUCY(34)", list(ADDR_LUCY)),
        ("sha256_causality(64)", list(sha256_hex(PHASE2_ANS))),
        ("sha256_lastwords(64)", list(sha256_hex(LASTWORDS))),
        ("sha256_p32(64)", list(sha256_hex(PHASE32_ANS))),
        ("sha256_479484(64)", list(sha256_hex("479484"))),
        ("sha256_msl(64)", list(sha256_hex("matrixsumlist"))),
    ]
    pat_compiled = [(tname, len(tseq), canon_pattern(tseq)) for tname, tseq in pattern_targets]
    iso_hits: list[tuple[str, str, int]] = []
    u10_windows: list[tuple[str, int, list[str]]] = []

    for sname, seq in streams[:6]:
        n = len(seq)
        p5_cache = [canon_pattern(seq[off : off + 5]) for off in range(max(0, n - 4))]
        for tname, tlen, tpat in pat_compiled:
            if n < tlen:
                continue
            p5 = tpat[:5]
            for off in range(n - tlen + 1):
                if p5_cache[off] == p5 and canon_pattern(seq[off : off + tlen]) == tpat:
                    if tname == "U2FsdGVkX1(10)":
                        u10_windows.append((sname, off, list(seq[off : off + tlen])))
                    else:
                        iso_hits.append((sname, tname, off))

    print(f"  Pattern-isomorphism hits (excl. generic U2FsdGVkX1 10-distinct): {len(iso_hits)} -> {iso_hits}")
    salted_pat = canon_pattern("Salted__")
    mc_salted_436 = sum(
        sum(
            (lambda s: sum(s[i + 6] == s[i + 7] and len(set(s[i : i + 7])) == 7 for i in range(429)))(
                [rng.randrange(25) for _ in range(436)]
            )
            for _ in range(1)
        )
        for _ in range(100)
    ) / 100.0
    mc_salted_63 = sum(
        sum(
            (lambda s: sum(s[i + 6] == s[i + 7] and len(set(s[i : i + 7])) == 7 for i in range(56)))(
                [rng.randrange(19) for _ in range(63)]
            )
            for _ in range(1)
        )
        for _ in range(100)
    ) / 100.0
    print(
        f"    MC null expected 'Salted__' pattern (0..6,6): 436tok(25sym)={mc_salted_436:.2f} | "
        f"63tok(19sym)={mc_salted_63:.2f}; dbbi_be_fwd[47:] has {63-47}=16 toks={toks_dbbi_fwd[47:]}"
    )
    print(f"  10-distinct (`U2FsdGVkX1`) windows: {len(u10_windows)}")
    for sname, off, win in u10_windows:
        seq_ref = dict(streams[:6])[sname]
        rem_u = len(set(seq_ref[off : off + 128])) if off + 128 <= len(seq_ref) else len(set(seq_ref[off:]))
        print(f"    {sname}@{off:3d}: {win} (u in [off:off+128]={rem_u})")

    # Check 64-token windows with u <= 16 in faed_gi_fwd/rev & s661_be_fwd
    w16_windows: list[tuple[str, int, int]] = []
    for sname, seq in (("faed_gi_fwd", toks_faed_fwd), ("faed_gi_rev", toks_faed_rev), ("s661_be_fwd", toks_s661_fwd)):
        for off in range(len(seq) - 63):
            win = seq[off : off + 64]
            u_w = len(set(win))
            if u_w <= 16:
                w16_windows.append((sname, off, u_w))
    print(f"  64-token windows with u <= 16 (Hex-feasible alphabet): {len(w16_windows)} (sample: {w16_windows[:6]})")

    # Direct & Pairwise encodings of faed (436 = 4*109 = 2*218) & S661 (532 = 4*133 = 2*266)
    b1_hits: list[tuple[str, list[str], bytes]] = []
    b1_best_ratio: list[tuple[float, int, str, bytes]] = []

    def check_partb_buf(
        lbl: str,
        bs: bytes,
        tier: int = 2,
        record: bool = False,
        check_utf8: bool = True,
        check_hex64: bool = True,
    ) -> None:
        if not bs:
            return
        det = detect_non_english_bytes(bs, check_utf8_print=check_utf8, check_hex64=check_hex64)
        ratio, run = float(det["ratio"]), int(det["run"])
        if det["hits"]:
            b1_hits.append((lbl, list(det["hits"]), bs))
            curator.add(bs, lbl, tier=1)
            for k32 in det["secp_keys"]:
                curator.add_secp_only(k32, lbl)
        if check_utf8:
            b1_best_ratio.append((ratio, run, lbl, bs))
            if len(b1_best_ratio) > 300:
                b1_best_ratio.sort(key=lambda t: (t[0], t[1]), reverse=True)
                del b1_best_ratio[30:]
        if (check_utf8 and (ratio >= 0.72 or run >= 10)) or det["hits"]:
            curator.add(bs, lbl, tier=1)
        elif record:
            curator.add(bs, lbl, tier=tier, check_secp=False)

    for sname, seq in (("faed436_fwd", toks_faed_fwd), ("faed436_rev", toks_faed_rev), ("s661_532_fwd", toks_s661_fwd)):
        cnt = Counter(seq)
        orders = {
            "alpha": sorted(cnt),
            "first": list(dict.fromkeys(seq)),
            "fdesc": [t for t, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))],
            "fasc": [t for t, _ in sorted(cnt.items(), key=lambda kv: (kv[1], kv[0]))],
        }
        top25_salph = [c for c, _ in Counter(ct_salph_b64).most_common(25)]
        top25_p32t = [c for c, _ in Counter(ct_p32t_b64).most_common(25)]

        for oname, ord25 in orders.items():
            mp_idx = {t: i for i, t in enumerate(ord25)}
            ids = [mp_idx[t] for t in seq]

            # 1) Base64 / Base32 / ASCII single-token alphabets (25 symbols -> subset of B64 / B32)
            for aname, alph in (
                ("B64_AZ", B64_ALPHA[:25]),
                ("B64_az", B64_ALPHA[26:51]),
                ("B32_AZ", B32_ALPHA[:25]),
                ("B64_salph25", "".join(top25_salph)),
                ("B64_p32t25", "".join(top25_p32t)),
            ):
                if len(alph) < 25:
                    continue
                s_mapped = "".join(alph[x] for x in ids).encode("ascii")
                check_partb_buf(f"B1:{sname}:{oname}:{aname}", s_mapped, check_utf8=False)
                if aname.startswith("B64") and len(s_mapped) % 4 == 0:
                    try:
                        dec64 = base64.b64decode(s_mapped, validate=True)
                        check_partb_buf(f"B1:{sname}:{oname}:{aname}:b64dec", dec64, record=(oname in ("alpha", "fdesc")))
                    except Exception:
                        pass
                elif aname.startswith("B32"):
                    pad32 = s_mapped + b"=" * ((-len(s_mapped)) % 8)
                    try:
                        dec32 = base64.b32decode(pad32)
                        check_partb_buf(f"B1:{sname}:{oname}:{aname}:b32dec", dec32)
                    except Exception:
                        pass

            # 2) Pairwise 2-token -> 1 byte (436 = 2*218; 532 = 2*266)
            half = len(ids) // 2
            pairings = (
                ("adj", [(ids[2 * i], ids[2 * i + 1]) for i in range(half)]),
                ("adj_sw", [(ids[2 * i + 1], ids[2 * i]) for i in range(half)]),
                ("split", [(ids[i], ids[i + half]) for i in range(half)]),
            )
            for pname, pairs in pairings:
                b_25 = bytes((a * 25 + b) % 256 for a, b in pairs)
                b_16 = bytes(((a % 16) * 16 + (b % 16)) for a, b in pairs)
                b_10 = bytes((a * 10 + b) % 256 for a, b in pairs)
                check_partb_buf(f"B1:pair25:{sname}:{oname}:{pname}", b_25, record=(oname == "alpha" and pname == "adj"))
                check_partb_buf(f"B1:pair16:{sname}:{oname}:{pname}", b_16, record=(oname == "fdesc" and pname == "adj"))
                check_partb_buf(f"B1:pair10:{sname}:{oname}:{pname}", b_10)

            # 3) Check 64-token windows with u <= 16 -> Hex -> 32B SECP256K1
            w_added = 0
            for w_sname, off, _ in w16_windows:
                if (w_sname == "faed_gi_fwd" and sname == "faed436_fwd") or (
                    w_sname == "faed_gi_rev" and sname == "faed436_rev"
                ) or (w_sname == "s661_be_fwd" and sname == "s661_532_fwd"):
                    if oname in ("alpha", "first", "fdesc"):
                        win = seq[off : off + 64]
                        w_ord = list(dict.fromkeys(win)) if oname == "first" else sorted(set(win))
                        w_mp = {t: HEX_FWD[k] for k, t in enumerate(w_ord)}
                        hx64 = "".join(w_mp[t] for t in win)
                        curator.add_secp_only(bytes.fromhex(hx64), f"B1:w64_{w_sname}@{off}:{oname}")
                        if w_added < 5 and oname == "alpha":
                            curator.add(hx64, f"B1:w64_{w_sname}@{off}:{oname}", tier=2, check_secp=False)
                            w_added += 1

    # ------------------------------------------------------------------
    # B2: 64-char Hex / 52-char WIF in `dbbi` (63 tokens) & `dbbi` (91 chars)
    # ------------------------------------------------------------------
    print("\n  [B2] 64-char Hex & 51/52-char WIF Checks in `dbbi` (63 tokens & 91 chars):")
    dbbi_col7x13 = "".join(dbbi[r * 13 + c] for c in range(13) for r in range(7))
    cnt_drev = Counter(toks_dbbi_rev)
    u16_drev = sorted(cnt_drev)
    assert len(u16_drev) == 16

    # 1) dbbi_rev 63 nibbles + 1 nibble -> 64 hex (32B SECP256K1 + oracle)
    drev_orders = [
        ("lex", u16_drev),
        ("lex_inv", u16_drev[::-1]),
        ("first", list(dict.fromkeys(toks_dbbi_rev))),
        ("fdesc", [t for t, _ in sorted(cnt_drev.items(), key=lambda kv: (-kv[1], kv[0]))]),
        ("fasc", [t for t, _ in sorted(cnt_drev.items(), key=lambda kv: (kv[1], kv[0]))]),
        ("s19_rem", sorted(t for t in u16_drev if len(t) == 1) + sorted(t for t in u16_drev if len(t) == 2)),
    ]
    drev_pad_count = 0
    for oname, ord16 in drev_orders:
        mp = {t: HEX_FWD[k] for k, t in enumerate(ord16)}
        hx63 = "".join(mp[t] for t in toks_dbbi_rev)
        curator.add(hx63, f"B2:drev63:{oname}", tier=1)
        for nib in HEX_FWD:
            for side, hx64 in (("lead", nib + hx63), ("trail", hx63 + nib)):
                k32 = bytes.fromhex(hx64)
                curator.add_secp_only(k32, f"B2:drev64_{side}_{nib}:{oname}")
                drev_pad_count += 1
                if nib in ("0", "f") and oname in ("lex", "fdesc", "first"):
                    curator.add(hx64, f"B2:drev64_{side}_{nib}:{oname}", tier=1, check_secp=False)
        # Also test dropping 1st or last token -> 62 hex (31B) -> check printable/UTF-8
        check_partb_buf(f"B2:drev62_head:{oname}", bytes.fromhex(hx63[:62]))
        check_partb_buf(f"B2:drev62_tail:{oname}", bytes.fromhex(hx63[1:]))

    # 2) dbbi (91 chars) BigInt, Base64 (padded to 92 or [:88]), & 64-char windows
    for dname, dstr in (("dbbi_fwd", dbbi), ("dbbi_rev", dbbi[::-1]), ("dbbi_col7x13", dbbi_col7x13)):
        for mname, tr in (("1..9", TRANS_19), ("0..8", TRANS_08)):
            sdec = dstr.translate(tr)
            be, le = decode_bigint_be_le(sdec)
            check_partb_buf(f"B2:{dname}:{mname}:BE", be, tier=1, record=True)
            check_partb_buf(f"B2:{dname}:{mname}:LE", le, tier=1, record=True)
            check_partb_buf(f"B2:{dname}:{mname}:BE_hex", be.hex().encode("ascii"), record=False, check_utf8=False, check_hex64=False)

        # Base64 interpretations of 91-char dbbi (padded with '=' to 92 -> 69B, or [:88] -> 66B)
        for bname, bs_in in (
            ("raw_lower_pad", (dstr + "=").encode("ascii")),
            ("raw_upper_pad", (dstr.upper() + "=").encode("ascii")),
            ("raw_lower_88", dstr[:88].encode("ascii")),
            ("raw_upper_88", dstr[:88].upper().encode("ascii")),
            ("dig19_pad", (dstr.translate(TRANS_19) + "=").encode("ascii")),
            ("dig08_pad", (dstr.translate(TRANS_08) + "=").encode("ascii")),
        ):
            try:
                dec = base64.b64decode(bs_in, validate=True)
                check_partb_buf(f"B2:b64_{dname}:{bname}", dec, record=(bname == "raw_lower_pad"))
            except Exception:
                pass

    # 3) dbbi (63 tokens fwd) -> WIF / Base58 / Base64 / ASCII direct mappings (19 unique tokens)
    cnt_dfwd = Counter(toks_dbbi_fwd)
    for oname, ord19 in (
        ("alpha", sorted(cnt_dfwd)),
        ("first", list(dict.fromkeys(toks_dbbi_fwd))),
        ("fdesc", [t for t, _ in sorted(cnt_dfwd.items(), key=lambda kv: (-kv[1], kv[0]))]),
    ):
        mp19 = {t: i for i, t in enumerate(ord19)}
        for aname, alph in (
            ("B58_19", B58_ALPHA[:19]),
            ("B64_AZ19", B64_ALPHA[:19]),
            ("B32_19", B32_ALPHA[:19]),
        ):
            mapped = "".join(alph[mp19[t]] for t in toks_dbbi_fwd).encode("ascii")
            check_partb_buf(f"B2:dfwd63:{oname}:{aname}", mapped, record=(aname == "B58_19"), check_utf8=False)

    print(
        f"    dbbi_rev 64-hex padded keys queued for SECP256K1: {drev_pad_count} | "
        f"63-token WIF feasibility: u_fwd=19 (typical 52c WIF has u=28..41, min_u(random)=~27)"
    )

    # ------------------------------------------------------------------
    # B3: 2-Digit & 3-Digit ASCII / Byte Encodings of `faed` (570) & `dbbi` (91)
    # ------------------------------------------------------------------
    print("\n  [B3] 2-Digit & 3-Digit Base-10 / Base-9 ASCII & Byte Encodings (`faed` 570 & `dbbi` 91):")
    faed_19x30_col = "".join(faed[r * 30 + c] for c in range(30) for r in range(19))
    faed_30x19_col = "".join(faed[r * 19 + c] for c in range(19) for r in range(30))

    b3_variants = 0
    b3_hits_start = len(b1_hits)

    def eval_chunk_values(base_lbl: str, vals: list[int], is_faed: bool = True, is_b9: bool = False) -> None:
        nonlocal b3_variants
        # Byte projections
        raw_b = bytes(v % 256 for v in vals)
        check_partb_buf(f"{base_lbl}:mod256", raw_b, record=(is_faed and not is_b9 and "fwd:1..9" in base_lbl))
        check_partb_buf(f"{base_lbl}:mod256_rev", raw_b[::-1])
        if all(0 <= v <= 255 for v in vals):
            if max(vals) <= 99:
                check_partb_buf(f"{base_lbl}:plus21", bytes((v + 21) % 256 for v in vals), check_utf8=False)
                check_partb_buf(f"{base_lbl}:plus32", bytes((v + 32) % 256 for v in vals), check_utf8=False)
                if max(vals) <= 80:
                    check_partb_buf(f"{base_lbl}:plus42", bytes((v + 42) % 256 for v in vals), check_utf8=False)
        check_partb_buf(f"{base_lbl}:div4", bytes((v // 4) % 256 for v in vals))
        check_partb_buf(f"{base_lbl}:mod128", bytes(v % 128 for v in vals))
        check_partb_buf(f"{base_lbl}:pr95", bytes((v % 95) + 32 for v in vals), check_utf8=False)
        # String alphabet projections (Base64 / Base58 / Base32 / Hex / A..Z)
        s_b64 = "".join(B64_ALPHA[v % 64] for v in vals).encode("ascii")
        check_partb_buf(f"{base_lbl}:b64", s_b64, check_utf8=False)
        trim64 = s_b64[: len(s_b64) - (len(s_b64) % 4)]
        if len(trim64) >= 16:
            try:
                check_partb_buf(f"{base_lbl}:b64_dec", base64.b64decode(trim64, validate=True))
            except Exception:
                pass
        s_b58 = "".join(B58_ALPHA[v % 58] for v in vals).encode("ascii")
        check_partb_buf(f"{base_lbl}:b58", s_b58, check_utf8=False)
        s_b32 = "".join(B32_ALPHA[v % 32] for v in vals).encode("ascii")
        check_partb_buf(f"{base_lbl}:b32", s_b32, check_utf8=False)
        s_hex = "".join(HEX_FWD[v % 16] for v in vals).encode("ascii")
        check_partb_buf(f"{base_lbl}:hex16", s_hex, record=(not is_faed and "fwd:1..9" in base_lbl), check_utf8=False, check_hex64=False)
        s_az = "".join(chr(97 + (v % 26)) for v in vals).encode("ascii")
        check_partb_buf(f"{base_lbl}:az26", s_az, record=(is_faed and not is_b9 and "fwd:1..9" in base_lbl), check_utf8=False)
        b3_variants += 12

    # faed (570 = 2*285 = 3*190)
    faed_forms = (
        ("faed_fwd", faed),
        ("faed_rev", faed[::-1]),
        ("faed_19x30c", faed_19x30_col),
        ("faed_30x19c", faed_30x19_col),
    )
    for fname, fstr in faed_forms:
        for mname, tr, b0 in (("1..9", TRANS_19, 1), ("0..8", TRANS_08, 0)):
            digs = [int(c) for c in fstr.translate(tr)]
            # 2-digit (285 chunks)
            v2_b10 = [10 * digs[i] + digs[i + 1] for i in range(0, 570, 2)]
            v2_b10_r = [10 * digs[i + 1] + digs[i] for i in range(0, 570, 2)]
            v2_b9 = [9 * (digs[i] - b0) + (digs[i + 1] - b0) for i in range(0, 570, 2)]
            eval_chunk_values(f"B3:{fname}:{mname}:2d_b10", v2_b10, is_faed=True, is_b9=False)
            eval_chunk_values(f"B3:{fname}:{mname}:2d_b10r", v2_b10_r, is_faed=True, is_b9=False)
            eval_chunk_values(f"B3:{fname}:{mname}:2d_b9", v2_b9, is_faed=True, is_b9=True)
            # 3-digit (190 chunks)
            v3_b10 = [100 * digs[i] + 10 * digs[i + 1] + digs[i + 2] for i in range(0, 570, 3)]
            v3_b10_r = [100 * digs[i + 2] + 10 * digs[i + 1] + digs[i] for i in range(0, 570, 3)]
            v3_b9 = [81 * (digs[i] - b0) + 9 * (digs[i + 1] - b0) + (digs[i + 2] - b0) for i in range(0, 570, 3)]
            eval_chunk_values(f"B3:{fname}:{mname}:3d_b10", v3_b10, is_faed=True, is_b9=False)
            eval_chunk_values(f"B3:{fname}:{mname}:3d_b10r", v3_b10_r, is_faed=True, is_b9=False)
            eval_chunk_values(f"B3:{fname}:{mname}:3d_b9", v3_b9, is_faed=True, is_b9=True)

    # dbbi (91 chars: [:90], [1:], '0'+dbbi, dbbi+'0', '00'+dbbi, dbbi+'00')
    for dname, dstr in (("dbbi_fwd", dbbi), ("dbbi_rev", dbbi[::-1]), ("dbbi_col", dbbi_col7x13)):
        for mname, tr, b0 in (("1..9", TRANS_19, 1), ("0..8", TRANS_08, 0)):
            sdig = dstr.translate(tr)
            for tag2, sub2 in (("pref90", sdig[:90]), ("suff90", sdig[1:]), ("z0_92", "0" + sdig), ("92_z0", sdig + "0")):
                d2 = [int(c) for c in sub2]
                v2_10 = [10 * d2[i] + d2[i + 1] for i in range(0, len(d2), 2)]
                eval_chunk_values(f"B3:{dname}:{mname}:2d_{tag2}_b10", v2_10, is_faed=False, is_b9=False)
                if tag2 in ("pref90", "suff90"):
                    v2_9 = [9 * (d2[i] - b0) + (d2[i + 1] - b0) for i in range(0, len(d2), 2)]
                    eval_chunk_values(f"B3:{dname}:{mname}:2d_{tag2}_b9", v2_9, is_faed=False, is_b9=True)
            for tag3, sub3 in (("pref90", sdig[:90]), ("suff90", sdig[1:]), ("z00_93", "00" + sdig), ("93_z00", sdig + "00")):
                d3 = [int(c) for c in sub3]
                v3_10 = [100 * d3[i] + 10 * d3[i + 1] + d3[i + 2] for i in range(0, len(d3), 3)]
                eval_chunk_values(f"B3:{dname}:{mname}:3d_{tag3}_b10", v3_10, is_faed=False, is_b9=False)
                if tag3 in ("pref90", "suff90"):
                    v3_9 = [81 * (d3[i] - b0) + 9 * (d3[i + 1] - b0) + (d3[i + 2] - b0) for i in range(0, len(d3), 3)]
                    eval_chunk_values(f"B3:{dname}:{mname}:3d_{tag3}_b9", v3_9, is_faed=False, is_b9=True)

    b1_best_ratio.sort(key=lambda t: (t[0], t[1]), reverse=True)
    print(f"    B3 variants evaluated={b3_variants} | New Non-English hits={len(b1_hits) - b3_hits_start}")
    print(f"  [Part B Totals] Non-English Structural Hits={len(b1_hits)} | Pattern-Iso Hits={len(iso_hits)}")
    for lbl, hits, bs in b1_hits[:10]:
        print(f"    [HIT] {lbl}: {hits} | {bs[:48]!r}")
    print("  Top 8 Part B Buffers by Printable ASCII Ratio:")
    for ratio, run, lbl, bs in b1_best_ratio[:8]:
        print(f"    ratio={ratio*100:5.2f}% run={run:2d} len={len(bs):3d}B [{lbl}] -> {bs[:28]!r}")

    return {
        "iso_hits": iso_hits,
        "u10_windows": len(u10_windows),
        "w16_windows": len(w16_windows),
        "b3_variants": b3_variants,
        "hits": b1_hits,
        "best_ratio": b1_best_ratio[0] if b1_best_ratio else None,
    }


def _worker_aes_chunk(args: tuple[str, bytes, list[bytes], str]) -> list[dict]:
    cname, ct_raw, pw_chunk, md = args
    hits: list[dict] = []
    for pw in pw_chunk:
        res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
        if res is not None:
            hits.append(
                {
                    "ct": cname,
                    "md": md,
                    "pw_repr": repr(pw[:80]),
                    "tipo": res["tipo"],
                    "modo": res.get("modo"),
                    "racha": res.get("racha"),
                    "entropia": res.get("entropia"),
                    "wallet": res.get("wallet"),
                    "pt_preview": repr(res["pt"][:96]),
                }
            )
    return hits


def _worker_secp_chunk(items: list[tuple[bytes, str]]) -> list[tuple[str, str, str]]:
    hits: list[tuple[str, str, str]] = []
    for key32, lbl in items:
        for end, b in (("be", key32), ("le", key32[::-1])):
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(b)
            if ok:
                hits.append((f"{lbl}:{end}", b.hex(), wallet or "?"))
    return hits


def section3_oracle(curator: CandidateCurator) -> dict[str, object]:
    """[3] Fast Cryptographic Oracle (<= 2,500 unique passphrases, no PBKDF2)."""
    print("\n" + "=" * 94)
    print("=== [3] FAST CRYPTOGRAPHIC ORACLE (`gsmg_oracle.py`, <= 2,500 PASSPHRASES) ===")
    print("=" * 94)

    oracle_pws, stats = curator.build_pool()
    assert len(oracle_pws) <= 2500, f"Oracle budget exceeded: {len(oracle_pws)}"
    cts = [(name, load_ct(name)) for name in TARGET_CTS]
    workers = min(16, os.cpu_count() or 4)
    secp_items = list(curator.secp_32b.items())

    print(
        f"  Pool stats: {stats} | workers={workers} | "
        f"Planned AES evals = {len(oracle_pws)} x 3 x 2 = {len(oracle_pws) * 6} | "
        f"SECP checks = {len(secp_items) * 2}"
    )

    t0 = time.perf_counter()
    aes_hits: list[dict] = []
    secp_hits: list[tuple[str, str, str]] = []

    with ProcessPoolExecutor(max_workers=workers) as pool:
        secp_chunks = [secp_items[i : i + 200] for i in range(0, len(secp_items), 200)]
        for res in pool.map(_worker_secp_chunk, secp_chunks):
            secp_hits.extend(res)

        chunk_sz = 40
        tasks = [
            (cname, ct_raw, oracle_pws[i : i + chunk_sz], md)
            for cname, ct_raw in cts
            for md in ("sha256", "md5")
            for i in range(0, len(oracle_pws), chunk_sz)
        ]
        for res in pool.map(_worker_aes_chunk, tasks):
            aes_hits.extend(res)

    dt = time.perf_counter() - t0
    real_hits = [h for h in aes_hits if not str(h.get("tipo", "")).startswith("BAJA_ENTROPIA")]
    low_ent = [h for h in aes_hits if str(h.get("tipo", "")).startswith("BAJA_ENTROPIA")]
    print(
        f"  Oracle finished in {dt:.2f}s | Unique_PWs={len(oracle_pws)} | "
        f"AES_Evals={len(oracle_pws) * 6} | SECP_Checks={len(secp_items) * 2}"
    )
    print(
        f"  Results: Real_AES_Hits={len(real_hits)} | LowEnt_Stochastic={len(low_ent)} | "
        f"SECP_Direct_Hits={len(secp_hits)}"
    )
    for h in real_hits[:20]:
        print("   [AES_REAL_HIT]", h)
    for h in secp_hits[:20]:
        print("   [SECP_HIT]", h)
    for h in low_ent[:6]:
        print("   [LOW_ENT_NOISE]", h)

    return {
        "stats": stats,
        "oracle_dt": dt,
        "aes_evals": len(oracle_pws) * 6,
        "secp_checks": len(secp_items) * 2,
        "real_hits": len(real_hits),
        "low_ent": len(low_ent),
        "secp_hits": len(secp_hits),
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    tee = TeeLogger(BASE_DIR / "out_exp598.txt")
    old_stdout = sys.stdout
    sys.stdout = tee
    try:
        print("=" * 94)
        print("EXP 598 — PERIODIC-91 & dbbi-SPACED ZERO-INSERTION ON faed + VIA 2 NON-ENGLISH TARGETS")
        print("=" * 94)

        t_s0 = time.perf_counter()
        ctx = section0_controls()
        t_s1 = time.perf_counter()
        curator = CandidateCurator(max_oracle=850)
        res_a = section1_part_a(ctx["soup"], curator)  # type: ignore[arg-type]
        t_s2 = time.perf_counter()
        res_b = section2_part_b(ctx, curator)
        t_s3 = time.perf_counter()
        # Canonical 4-slot recipe combinations with dbbi_rev 63-hex and faed hashes
        prefix4 = "479484matrixsumlistciaobellao"
        for tok in (
            ctx["soup"]["faed"],  # type: ignore[index]
            ctx["soup"]["dbbi"],  # type: ignore[index]
            sha256_hex(ctx["soup"]["faed"]),  # type: ignore[index]
            sha256_hex(ctx["soup"]["dbbi"]),  # type: ignore[index]
        ):
            curator.add(f"{prefix4}{tok}", "recipe4:canon", tier=1)
        summary = section3_oracle(curator)

        tot_dt = time.perf_counter() - t0
        print(
            f"  [Timings] sec0={t_s1 - t_s0:.2f}s | sec1={t_s2 - t_s1:.2f}s | "
            f"sec2={t_s3 - t_s2:.2f}s | sec3={summary['oracle_dt']:.2f}s | total={tot_dt:.2f}s"
        )
        assert tot_dt < 45.0, f"Time budget exceeded: {tot_dt:.2f}s"
        print("\n" + "=" * 94)
        print(
            f"EXP 598 FINISHED in {tot_dt:.2f}s | Oracle={summary['oracle_dt']:.2f}s | "
            f"Unique_PWs={summary['stats']['oracle_unique']} | AES_Evals={summary['aes_evals']} | "
            f"SECP_Checks={summary['secp_checks']} | PartA_Bufs={res_a['buffers']} | "
            f"PartB_B3_Vars={res_b['b3_variants']} | Real_Hits={summary['real_hits']} | "
            f"LowEnt={summary['low_ent']} | SECP_Hits={summary['secp_hits']}"
        )
        print("=" * 94)
    finally:
        sys.stdout = old_stdout
        tee.close()


if __name__ == "__main__":
    main()
