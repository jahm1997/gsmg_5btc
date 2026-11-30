"""
EXP 597 — Via 1: `7 x 23 = 161` of `#8446` + `"along the way, some characters need to be 'zeroed out'"`
          + First Verse of Poem #1710 (`"Roses are White but often Red"`) & Card Color Swap (`White <-> Red`).

  [0] Positive & Ablation Controls (`/strict-compliance`):
      - `[CTRL 1 PASS]`: `ct_phase2=648B`, `ct_phase3=4090B`, `ct_phase32=2422B` (`racha=447`) via `gsmg_oracle`.
      - `[CTRL 2 PASS]`: Exact 161B H8 bit-reversed + byte-reversed decode of `#8446`
        (`16+13+26+7+25+39+27+8 = 161 = 7 x 23`), printing all 8 tokens + `7x23` & `23x7` grids.
      - `[CTRL 3 PASS]` & `[ABL 1 PASS]`: OpenSSL EVP `sha256` roundtrip on a planted `zeroed out`
        string via `gsmg_oracle` and clean 1-char / trailing-newline / unzeroed ablations.
  [1] Part A — `7 x 23 = 161` Grid of `#8446` + Assembled Filled-In Lengths + `"zeroed out"`:
      - Reshapes `#8446` (and length-matched assembled slots hitting `161`, `7xN`, `23xN`, `16xN`)
        into `7x23` and `23x7`; inspects rows, columns, diagonals, and `matrixsumlist`-style
        (`ord(c)` / `A1Z26` / `A0Z25`) sums.
      - Applies `"zeroed out"` (`-> '0'`, delete, `-> 'a'`, `-> '\x00'`) on prime indices (0/1-based),
        prime letters/digits (`2357`, `bcegkmsw`, `cdflnrtx`, ASCII primes), vowels/`o`/`0`/`a`/`1`/`9`,
        grid prime rows/cols, and `matrixsumlist` (`6108766549978798108108736759668`) / `479484`.
  [2] Part B — First Verse of Poem #1710 (`"Roses are White but often Red"`) & `White <-> Red` Swap:
      - Audits Piece 1 cards (`4 red, 3 blue, 1 black`) and Piece 2 / Genesis `14x14`
        (`86 black, 85 white, 15 blue, 9 yellow, 1 #FEFEFE`) under `White <-> Red`.
      - Computes 196-cell prime sums, shifted 24-colored prime sums, `14x14` determinant/trace/msl
        variants, `479484` `W<->R` adjustments, Harvard classes, and combinations with `#8446`.
  [3] Fast Cryptographic Oracle (`<= 4,000` unique passphrases, `< 30s`):
      - Evaluates curated pool via `gsmg_oracle.evaluar_candidato_aes` (`sha256` & `md5`) across
        `ct_cosmic.txt`, `ct_salphaseion.txt`, and `ct_p32_trailing.txt`, plus direct `SECP256K1`
        and a 100-candidate `PBKDF2-10000` top-tier check.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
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

H8_TOKENS = (
    "yellowblueprimes",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yinyang",
    "wewontgiveawaythepassword",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "verylaststepisatruegiveaway",
    "promised",
)
H8_EXPECTED = "".join(H8_TOKENS)
TAUNT_99 = "".join(H8_TOKENS[4:])
MSL_DEC = "6108766549978798108108736759668"
MSL_VEC_28 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9, 8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]

POEM_1710 = (
    "Roses are White but often Red. "
    "Yellow has a number and so does Blue. "
    "Go back to the first puzzle piece without further ado."
)
PIECE1_CARDS = (
    ("K", "banking - war", "war"),
    ("B", "ca", "ca"),
    ("B", "dig_i", "digi+"),
    ("B", "lock_lo", "lo"),
    ("R", "crypto_gic", "gic"),
    ("R", "n_you", "nyou"),
    ("R", "open_lock_n_ing", "ning"),
    ("R", "t", "t-"),
)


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


def first_n_primes(n: int) -> list[int]:
    out: list[int] = []
    cand = 2
    while len(out) < n:
        if is_prime(cand):
            out.append(cand)
        cand += 1
    return out


PRIMES_SET = frozenset(i for i in range(1, 2000) if is_prime(i))
PRIMES_250 = first_n_primes(250)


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


def encrypt_openssl_salted(pt: bytes, passphrase: bytes, salt: bytes, md: str = "sha256") -> bytes:
    """Encrypts plaintext into OpenSSL Salted__ AES-256-CBC format using EVP_BytesToKey."""
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    enc = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).encryptor()
    return b"Salted__" + salt + enc.update(padded) + enc.finalize()


class CandidateCurator:
    """Deduplicated prioritized candidate registry bounded strictly by `max_oracle`."""

    def __init__(self, max_oracle: int = 2600):
        self.max_oracle = max_oracle
        self.tier1_raw: list[bytes] = []
        self.tier2_raw: list[bytes] = []
        self.seen_raw: set[bytes] = set()
        self.pbkdf2_top: list[bytes] = []
        self.seen_pbkdf2: set[bytes] = set()
        self.secp_32b: dict[bytes, str] = {}

    def add(self, cand: str | bytes, label: str = "", tier: int = 1, pbkdf2: bool = False) -> None:
        if not cand:
            return
        raw = cand.encode("utf-8") if isinstance(cand, str) else cand
        if not raw or raw in self.seen_raw:
            return
        self.seen_raw.add(raw)
        if tier == 1:
            self.tier1_raw.append(raw)
        else:
            self.tier2_raw.append(raw)
        h_raw = raw if len(raw) == 32 else hashlib.sha256(raw).digest()
        self.secp_32b.setdefault(h_raw, label or "cand")
        if pbkdf2 and len(self.pbkdf2_top) < 80 and raw not in self.seen_pbkdf2:
            self.seen_pbkdf2.add(raw)
            self.pbkdf2_top.append(raw)

    def build_oracle_pool(self) -> tuple[list[bytes], dict[str, int]]:
        """Builds unique passphrase list (raw + sha256_hex) strictly <= `max_oracle`."""
        pool: list[bytes] = []
        seen: set[bytes] = set()
        dropped_raw = 0

        def push(pw: bytes) -> bool:
            if pw in seen:
                return True
            if len(pool) >= self.max_oracle:
                return False
            seen.add(pw)
            pool.append(pw)
            return True

        for raw in self.tier1_raw + self.tier2_raw:
            if not push(raw):
                dropped_raw += 1
                continue
            if len(raw) != 64 or not all(c in b"0123456789abcdefABCDEF" for c in raw):
                h_hex = hashlib.sha256(raw).hexdigest().encode("ascii")
                push(h_hex)

        stats = {
            "tier1_raw": len(self.tier1_raw),
            "tier2_raw": len(self.tier2_raw),
            "total_raw": len(self.seen_raw),
            "oracle_unique": len(pool),
            "dropped_raw": dropped_raw,
            "pbkdf2_top": len(self.pbkdf2_top),
            "secp_32b": len(self.secp_32b),
        }
        return pool, stats


def print_grid(label: str, s: str, rows: int, cols: int) -> list[str]:
    grid = [s[r * cols : (r + 1) * cols] for r in range(rows)]
    print(f"\n  [{label} ({rows} x {cols} = {len(s)})]")
    for r, row in enumerate(grid):
        s_a1 = sum(ord(c) - 96 for c in row if "a" <= c <= "z")
        s_ord = sum(ord(c) for c in row)
        print(f"    R{r:02d}: {row} | a1z26={s_a1:3d} ord={s_ord}")
    col_a1 = [sum((ord(grid[r][c]) - 96) for r in range(rows) if "a" <= grid[r][c] <= "z") for c in range(cols)]
    col_ord = [sum(ord(grid[r][c]) for r in range(rows)) for c in range(cols)]
    print(f"    ColSums(A1Z26): {col_a1}")
    print(f"    ColSums(ord)  : {col_ord}")
    return grid


def section0_controls() -> tuple[str, list[str], dict]:
    """[0] Positive & Ablation Controls (/strict-compliance)."""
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
    print(
        f"  [CTRL 1 PASS] ct_phase2={len(r2['pt'])}B (racha={r2['racha']}) | "
        f"ct_phase3={len(r3['pt'])}B (racha={r3['racha']}) | "
        f"ct_phase32={len(r32['pt'])}B (racha={r32['racha']})"
    )

    # CTRL 2: Exact 161B #8446 H8 decode & 7x23 / 23x7 grids
    decoded_8446 = bytes(int(b[::-1], 2) for b in H8_8446_BITS.split())[::-1].decode("ascii")
    assert len(decoded_8446) == 161 and decoded_8446 == H8_EXPECTED
    tok_lens = [len(t) for t in H8_TOKENS]
    assert tok_lens == [16, 13, 26, 7, 25, 39, 27, 8] and sum(tok_lens) == 161
    print(f"  [CTRL 2 PASS] #8446 H8 exact 161B = 7 x 23 | 8 tokens={list(zip(H8_TOKENS, tok_lens))}")
    print(f"  #8446 full string: {decoded_8446}")
    print_grid("#8446 Grid A", decoded_8446, 7, 23)
    print_grid("#8446 Grid B", decoded_8446, 23, 7)

    # CTRL 3 + ABL 1: Planted zeroed-out string OpenSSL sha256 roundtrip & 1-char ablation
    base_str = "gsmg5btczeroedoutcontrolstring2026"
    planted_zeroed = "".join("0" if (i + 1) in PRIMES_SET else ch for i, ch in enumerate(base_str))
    planted_pt = b"EXP597_ZEROED_OUT_POSITIVE_CONTROL_PLAINTEXT_48B"
    salt = b"597CTRL0"
    pw_planted = sha256_hex(planted_zeroed).encode("ascii")
    blob = encrypt_openssl_salted(planted_pt, pw_planted, salt, md="sha256")
    res_ctrl3 = gsmg_oracle.evaluar_candidato_aes(blob, pw_planted, md="sha256")
    assert res_ctrl3 is not None and res_ctrl3["pt"] == planted_pt

    # 1-char ablation on planted zeroed-out string (flip char 1 back / flip another char / add \n / unzeroed)
    abl_1char = "0" + planted_zeroed[1:]
    abl_unzeroed = base_str
    abl_nl = planted_zeroed + "\n"
    assert gsmg_oracle.evaluar_candidato_aes(blob, sha256_hex(abl_1char).encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(blob, sha256_hex(abl_unzeroed).encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(blob, sha256_hex(abl_nl).encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha256_hex("causality\n").encode(), md="sha256") is None
    assert gsmg_oracle.check_secp256k1_privkey(b"\x00" * 32) == (False, None)
    print(f"  [CTRL 3 PASS] Planted zeroed-out OpenSSL sha256 roundtrip OK (48B recovered)")
    print(f"  [ABL 1 PASS] 1-char mutation, unzeroed base, trailing '\\n', and null-scalar ablations all fail cleanly")

    g_rows: list[str] = json.loads((BASE_DIR / "tablero_genesis_14x14.json").read_text(encoding="utf-8"))
    js_txt = (BASE_DIR / "hj_content_matrix.js").read_text(encoding="utf-8")
    mat_obj = json.loads(js_txt[js_txt.find("export const MATRIX = ") + len("export const MATRIX = ") :].strip().rstrip(";"))
    return decoded_8446, g_rows, mat_obj


def zero_out_variants(s: str, pred_fn, mode: str) -> str:
    """Applies `'0'`, `'del'`, `'a'`, or `'nul'` replacement on characters/indices selected by `pred_fn(i, ch)`."""
    if mode == "0":
        return "".join("0" if pred_fn(i, ch) else ch for i, ch in enumerate(s))
    if mode == "del":
        return "".join(ch for i, ch in enumerate(s) if not pred_fn(i, ch))
    if mode == "a":
        return "".join("a" if pred_fn(i, ch) else ch for i, ch in enumerate(s))
    if mode == "nul":
        return "".join("\x00" if pred_fn(i, ch) else ch for i, ch in enumerate(s))
    raise ValueError(mode)


def extract_grid_readings(s: str, rows: int, cols: int) -> list[tuple[str, str]]:
    """Extracts rows, cols, transpose, diagonals, serpentine, spiral, and sums from a rows x cols grid."""
    assert len(s) == rows * cols
    g = [s[r * cols : (r + 1) * cols] for r in range(rows)]
    out: list[tuple[str, str]] = []

    # Transpose (col-major), reverse col-major, serpentine
    col_major = "".join(g[r][c] for c in range(cols) for r in range(rows))
    col_rev = "".join(g[r][c] for c in range(cols - 1, -1, -1) for r in range(rows))
    serp_r = "".join(g[r] if r % 2 == 0 else g[r][::-1] for r in range(rows))
    serp_c = "".join(
        "".join(g[r][c] for r in (range(rows) if c % 2 == 0 else range(rows - 1, -1, -1)))
        for c in range(cols)
    )
    out.extend([
        (f"{rows}x{cols}_colmajor", col_major),
        (f"{rows}x{cols}_colrev", col_rev),
        (f"{rows}x{cols}_serp_r", serp_r),
        (f"{rows}x{cols}_serp_c", serp_c),
        (f"{rows}x{cols}_row_heads", "".join(row[0] for row in g)),
        (f"{rows}x{cols}_row_tails", "".join(row[-1] for row in g)),
        (f"{rows}x{cols}_col_heads", g[0]),
        (f"{rows}x{cols}_col_tails", g[-1]),
    ])

    # Spiral inward CW
    top, bot, left, right = 0, rows - 1, 0, cols - 1
    sp_chars: list[str] = []
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            sp_chars.append(g[top][c])
        top += 1
        for r in range(top, bot + 1):
            sp_chars.append(g[r][right])
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1):
                sp_chars.append(g[bot][c])
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1):
                sp_chars.append(g[r][left])
            left += 1
    out.append((f"{rows}x{cols}_spiral_cw", "".join(sp_chars)))

    # Wrapped modular diagonals (since gcd(rows, cols) == 1 for 7x23, slope (1,1) & (1,-1) visit ALL 161 cells!)
    if np.gcd(rows, cols) == 1:
        diag_wrap_p = "".join(g[i % rows][i % cols] for i in range(rows * cols))
        diag_wrap_m = "".join(g[i % rows][(-i) % cols] for i in range(rows * cols))
        out.append((f"{rows}x{cols}_wrapdiag_p", diag_wrap_p))
        out.append((f"{rows}x{cols}_wrapdiag_m", diag_wrap_m))

    # Bounded diagonals r+c = k and r-c = k
    diag_sum = "".join(g[r][c] for k in range(rows + cols - 1) for r in range(rows) for c in range(cols) if r + c == k)
    diag_diff = "".join(g[r][c] for k in range(-(cols - 1), rows) for r in range(rows) for c in range(cols) if r - c == k)
    out.append((f"{rows}x{cols}_diag_rc_sum", diag_sum))
    out.append((f"{rows}x{cols}_diag_rc_diff", diag_diff))

    # Corner square main diagonals
    m = min(rows, cols)
    out.append((f"{rows}x{cols}_main_diag", "".join(g[i][i] for i in range(m))))
    out.append((f"{rows}x{cols}_anti_diag", "".join(g[i][cols - 1 - i] for i in range(m))))

    # matrixsumlist-style row/col sums (ord, A1Z26, A0Z25)
    for tag, fn in (
        ("ord", lambda ch: ord(ch)),
        ("a1", lambda ch: (ord(ch) - 96) if "a" <= ch <= "z" else int(ch) if ch.isdigit() else ord(ch)),
        ("a0", lambda ch: (ord(ch) - 97) if "a" <= ch <= "z" else int(ch) if ch.isdigit() else ord(ch)),
    ):
        rs = [sum(fn(g[r][c]) for c in range(cols)) for r in range(rows)]
        cs = [sum(fn(g[r][c]) for r in range(rows)) for c in range(cols)]
        out.append((f"{rows}x{cols}_{tag}_msl", "".join(map(str, rs + cs))))
        out.append((f"{rows}x{cols}_{tag}_rsums", "".join(map(str, rs))))
        out.append((f"{rows}x{cols}_{tag}_csums", "".join(map(str, cs))))
    return out


def text_ic(s: str) -> float:
    letters = [c for c in s.lower() if "a" <= c <= "z"]
    n = len(letters)
    if n < 2:
        return 0.0
    from collections import Counter
    cnt = Counter(letters)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def section1_part_a(h8: str, curator: CandidateCurator) -> None:
    """[1] Part A — 7x23=161 Grid of #8446, Assembled Lengths & Zeroed Out."""
    print("\n" + "=" * 94)
    print("=== [1] PART A — 7x23 = 161 GRID OF #8446, ASSEMBLED LENGTHS & 'ZEROED OUT' ===")
    print("=" * 94)

    # 1A. #8446 7x23 & 23x7 grid readings & wrapped diagonals
    r_7x23 = extract_grid_readings(h8, 7, 23)
    r_23x7 = extract_grid_readings(h8, 23, 7)
    for lbl, val in r_7x23 + r_23x7:
        curator.add(val, f"h8_grid:{lbl}", tier=1)
        if not lbl.endswith("_rsums") and not lbl.endswith("_csums"):
            curator.add(val[::-1], f"h8_grid:{lbl}_rev", tier=2)
    alpha_readings = [(text_ic(val), lbl, val) for lbl, val in r_7x23 + r_23x7 if val.isalpha()]
    alpha_readings.sort(reverse=True)
    print(f"  [1A] #8446 7x23 wrapped diag (+1,+1) head: {dict(r_7x23)['7x23_wrapdiag_p'][:46]}")
    print(f"       #8446 7x23 A1Z26 row+col msl      : {dict(r_7x23)['7x23_a1_msl']}")
    print(f"       #8446 23x7 A1Z26 row+col msl      : {dict(r_23x7)['23x7_a1_msl']}")
    print("       Top 3 #8446 grid readings by IC   :", [(round(ic, 5), lbl, val[:28]) for ic, lbl, val in alpha_readings[:3]])

    # 1B. Assembled filled-in versions checking 161 = 7x23, 7xN, 23xN, 16xN
    ybp_map = {
        "479484": "479484",
        "484479": "484479",
        "479": "479",
        "484": "484",
        "963": "963",
        "PRY": "112329476167737989",
        "PRB": "23571317193137414353597183",
        "PRY+PRB": "11232947616773798923571317193137414353597183",
        "ybp_lit": "yellowblueprimes",
    }
    msl_map = {
        "msl_dec": MSL_DEC,
        "422": "422",
        "3079": "3079",
        "3501": "3501",
        "msl_lit": "matrixsumlist",
    }
    lw_map = {
        "ciaobellao": "ciaobellao",
        "BellaCiao": "BellaCiao",
        "jacque": "jacquefrescogiveitjustonesecond",
        "jacque_heis": "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "lw_lit": "lastwordsbeforearchichoice",
    }
    yy_map = {
        "empty": "",
        "yinyang": "yinyang",
        "86": "86",
        "77": "77",
        "-86": "-86",
        "8686": "8686",
        "8685": "8685",
        "8698": "8698",
        "10195": "10195",
        "thehalfofit": "thehalfofit",
        "halfandbetterhalf": "halfandbetterhalf",
        "thetwowhoareone": "thetwowhoareone",
        "theunityofopposites": "theunityofopposites",
        "taijitu": "taijitu",
        "ardhanarishvara": "ardhanarishvara",
    }

    exact_161_assem: list[tuple[str, str]] = []
    special_mod_assem: list[tuple[str, str, int, int]] = []
    for yn, yv in ybp_map.items():
        for mn, mv in msl_map.items():
            for ln, lv in lw_map.items():
                for zn, zv in yy_map.items():
                    s4 = yv + mv + lv + zv
                    s8 = s4 + TAUNT_99
                    if len(s4) == 161:
                        exact_161_assem.append((f"4s:{yn}+{mn}+{ln}+{zn}", s4))
                    if len(s8) == 161:
                        exact_161_assem.append((f"8s:{yn}+{mn}+{ln}+{zn}", s8))
                    if mn == "msl_dec" and ln in ("ciaobellao", "jacque", "jacque_heis"):
                        for tag, ss in (("4s", s4), ("8s", s8)):
                            L = len(ss)
                            if L in (49, 64, 69, 92, 96, 115, 128, 138, 144, 161):
                                special_mod_assem.append((f"{tag}:{yn}+{ln}+{zn}", ss, L, L // 7 if L % 7 == 0 else L // 16 if L % 16 == 0 else L // 23))

    print(f"  [1B] Assembled exact len=161 matches: {len(exact_161_assem)} | special 7xN/16xN/23xN matches: {len(special_mod_assem)}")
    for lbl, ss in exact_161_assem[:3]:
        print(f"    len=161 -> {lbl:42s} | {ss[:55]}...")
        curator.add(ss, f"assem161:{lbl}", tier=1, pbkdf2=True)
        for glbl, gval in extract_grid_readings(ss, 7, 23)[:6] + extract_grid_readings(ss, 23, 7)[:2]:
            curator.add(gval, f"assem161:{lbl}:{glbl}", tier=2)
    for lbl, ss, L, k in special_mod_assem[:6]:
        curator.add(ss, f"assem_mod:{lbl}:{L}", tier=1)
        if L % 7 == 0:
            for glbl, gval in extract_grid_readings(ss, 7, L // 7)[:3]:
                curator.add(gval, f"assem7x:{lbl}:{glbl}", tier=2)
        elif L % 23 == 0:
            for glbl, gval in extract_grid_readings(ss, L // 23, 23)[:3]:
                curator.add(gval, f"assem23x:{lbl}:{glbl}", tier=2)
        elif L % 16 == 0:
            for glbl, gval in extract_grid_readings(ss, L // 16, 16)[:2]:
                curator.add(gval, f"assem16x:{lbl}:{glbl}", tier=2)

    # 1C. "Zeroed out" on #8446 (161B), 62B header, and assembled Cosmic passphrases
    a1_primes = set("bcegkmsqw")  # A1Z26 primes 2,3,5,7,11,13,17,19,23
    a0_primes = set("cdfhlntrx")  # A0Z25 primes 2,3,5,7,11,13,17,19,23
    ascii_prime_chars = {chr(c) for c in range(32, 127) if is_prime(c)}
    prime_digits = set("2357")
    vowels = set("aeiouAEIOU")

    zero_rules_common = [
        ("p_idx0", lambda i, ch: i in PRIMES_SET),
        ("p_idx1", lambda i, ch: (i + 1) in PRIMES_SET),
        ("comp_idx1", lambda i, ch: (i + 1) >= 4 and (i + 1) not in PRIMES_SET),
        ("p_digits", lambda i, ch: ch in prime_digits),
        ("a1_p_let", lambda i, ch: ch.lower() in a1_primes),
        ("a0_p_let", lambda i, ch: ch.lower() in a0_primes),
        ("ascii_p", lambda i, ch: ch in ascii_prime_chars),
        ("vowels", lambda i, ch: ch in vowels),
        ("char_o", lambda i, ch: ch.lower() == "o"),
        ("char_0", lambda i, ch: ch == "0"),
        ("char_a", lambda i, ch: ch.lower() == "a"),
        ("char_1", lambda i, ch: ch == "1"),
        ("char_9", lambda i, ch: ch == "9"),
    ]

    # Apply to #8446 (161B) & 62B 4-ingredient header & 7x23 grid masks
    header_62 = "".join(H8_TOKENS[:4])
    for s_tag, base_s in (("h8_161", h8), ("h8_62", header_62)):
        for rname, pred in zero_rules_common:
            if "digits" in rname or rname in ("char_0", "char_1", "char_9"):
                continue
            for mode in ("0", "del", "a", "nul"):
                z = zero_out_variants(base_s, pred, mode)
                curator.add(z, f"z_{s_tag}:{rname}:{mode}", tier=1 if mode in ("0", "del") else 2, pbkdf2=(s_tag == "h8_161" and rname in ("p_idx0", "p_idx1") and mode == "0"))

    # Grid-specific zero-out on #8446 7x23 and 23x7 (zero out prime rows / prime cols / prime (r,c))
    for rows, cols in ((7, 23), (23, 7)):
        grid_preds = [
            ("prime_rows_1b", lambda r, c: (r + 1) in PRIMES_SET),
            ("prime_cols_1b", lambda r, c: (c + 1) in PRIMES_SET),
            ("prime_rows_0b", lambda r, c: r in PRIMES_SET),
            ("prime_cols_0b", lambda r, c: c in PRIMES_SET),
            ("prime_r_plus_c", lambda r, c: (r + c) in PRIMES_SET),
        ]
        for gp_name, gpred in grid_preds:
            for mode in ("0", "del"):
                z_grid = "".join(
                    ("" if mode == "del" else "0") if gpred(i // cols, i % cols) else ch
                    for i, ch in enumerate(h8)
                )
                curator.add(z_grid, f"z_grid_{rows}x{cols}:{gp_name}:{mode}", tier=2)

    # Apply to assembled final Cosmic passphrases (`479484 + msl + ciaobellao + yy`)
    core_yys = ("", "yinyang", "86", "77", "-86", "8686", "8698", "10195", "thehalfofit", "halfandbetterhalf", "thetwowhoareone")
    assembled_anchors: list[tuple[str, str]] = []
    for yy in core_yys:
        assembled_anchors.append((f"4s:{yy or 'EMPTY'}", f"479484{MSL_DEC}ciaobellao{yy}"))
        if yy in ("", "yinyang", "8686"):
            assembled_anchors.append((f"4s_sp:{yy or 'EMPTY'}", f"479484 {MSL_DEC} ciaobellao {yy}".strip()))
            assembled_anchors.append((f"6s:{yy or 'EMPTY'}", f"479484{MSL_DEC}ciaobellao{PHASE32_ANS}{yy}"))
            assembled_anchors.append((f"8s:{yy or 'EMPTY'}", f"479484{MSL_DEC}ciaobellao{yy}{TAUNT_99}"))

    for a_tag, a_str in assembled_anchors:
        is_full_rules = a_tag in ("4s:EMPTY", "4s:yinyang", "4s:8686", "4s:86", "4s:10195", "4s:thehalfofit")
        for rname, pred in zero_rules_common:
            if not is_full_rules and rname not in ("p_idx0", "p_idx1", "p_digits", "vowels", "char_o", "char_0", "a1_p_let"):
                continue
            modes = ("0", "del", "a", "nul") if a_tag in ("4s:EMPTY", "4s:yinyang") else ("0", "del")
            for mode in modes:
                z = zero_out_variants(a_str, pred, mode)
                curator.add(
                    z,
                    f"z_assem:{a_tag}:{rname}:{mode}",
                    tier=1 if (is_full_rules and mode in ("0", "del")) else 2,
                    pbkdf2=(a_tag in ("4s:yinyang", "4s:8686", "4s:EMPTY") and rname in ("p_idx0", "p_idx1", "p_digits") and mode == "0"),
                )

    # 1D. `matrixsumlist` (31d) & `479484` zeroed out at prime positions & `yellowblueprimes` positions!
    # Y/B positions inside the 24 colored cells (0-based and 1-based)
    y_idx24_0 = {4, 8, 9, 14, 17, 18, 20, 21, 23}
    b_idx24_0 = {0, 1, 2, 3, 5, 6, 7, 10, 11, 12, 13, 15, 16, 19, 22}
    y_rows_14 = {0, 4, 5, 6, 7, 9, 10, 12}
    y_cols_14 = {6, 7, 9, 10, 11, 12, 13}
    y_rc_28 = y_rows_14 | {14 + c for c in y_cols_14}
    b_rows_14 = {0, 1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13}
    b_cols_14 = {0, 1, 2, 3, 4, 5, 7, 8, 10, 13}
    b_rc_28 = b_rows_14 | {14 + c for c in b_cols_14}

    msl_zeroed: list[tuple[str, str]] = []
    for rname, pred in (
        ("p_idx0", lambda i, ch: i in PRIMES_SET),
        ("p_idx1", lambda i, ch: (i + 1) in PRIMES_SET),
        ("p_digits", lambda i, ch: ch in prime_digits),
        ("y_idx24_0", lambda i, ch: i in y_idx24_0),
        ("y_idx24_1", lambda i, ch: (i + 1) in {x + 1 for x in y_idx24_0}),
        ("b_idx24_0", lambda i, ch: i in b_idx24_0),
        ("y_rc28", lambda i, ch: i in y_rc_28),
        ("ybp_digits_4798", lambda i, ch: ch in "4798"),
        ("ybp_idx_479", lambda i, ch: i in {4, 7, 9} or (i + 1) in {4, 7, 9}),
        ("char_0", lambda i, ch: ch == "0"),
        ("char_1", lambda i, ch: ch == "1"),
        ("char_9", lambda i, ch: ch == "9"),
        ("char_10_keep", lambda i, ch: ch not in "019"),
    ):
        for mode in ("0", "del", "a"):
            zm = zero_out_variants(MSL_DEC, pred, mode)
            msl_zeroed.append((f"{rname}_{mode}", zm))
            curator.add(zm, f"msl_z:{rname}:{mode}", tier=2)

    # Also zero out the 28-entry MSL_VEC_28 before joining
    for vname, vset in (
        ("p_idx0", {i for i in range(28) if i in PRIMES_SET}),
        ("p_idx1", {i for i in range(28) if (i + 1) in PRIMES_SET}),
        ("y_rc28", y_rc_28),
        ("b_rc28", b_rc_28),
        ("y_only_keep", set(range(28)) - y_rc_28),
    ):
        msl_vec_z0 = "".join("0" if i in vset else str(v) for i, v in enumerate(MSL_VEC_28))
        msl_vec_zd = "".join(str(v) for i, v in enumerate(MSL_VEC_28) if i not in vset)
        msl_zeroed.append((f"vec28_{vname}_0", msl_vec_z0))
        msl_zeroed.append((f"vec28_{vname}_del", msl_vec_zd))

    # Zeroed-out 479484
    ybp_zeroed: list[tuple[str, str]] = [("479484", "479484")]
    for rname, pred in (
        ("p_idx0", lambda i, ch: i in PRIMES_SET),
        ("p_idx1", lambda i, ch: (i + 1) in PRIMES_SET),
        ("p_digits", lambda i, ch: ch in prime_digits),
        ("non_p_digits", lambda i, ch: ch not in prime_digits),
        ("char_4", lambda i, ch: ch == "4"),
        ("char_9", lambda i, ch: ch == "9"),
    ):
        for mode in ("0", "del"):
            zy = zero_out_variants("479484", pred, mode)
            if zy:
                ybp_zeroed.append((f"ybp_{rname}_{mode}", zy))

    # Re-assemble `ybp_z + msl_z + ciaobellao + yy`
    for y_tag, y_val in ybp_zeroed:
        if y_tag != "479484" and y_val not in ("470080", "400404", "409484", "49484"):
            continue
        for m_tag, m_val in msl_zeroed[:22]:
            if m_tag.endswith("_a"):
                continue
            if y_tag != "479484" and m_tag not in ("p_idx0_0", "p_idx1_0", "p_digits_0", "char_0_del", "y_rc28_0"):
                continue
            for yy in ("", "yinyang", "8686"):
                curator.add(f"{y_val}{m_val}ciaobellao{yy}", f"re_z:{y_tag}+{m_tag}+{yy or 'E'}", tier=1 if y_tag == "479484" else 2)
    print(f"  [1C-1D] Added zeroed-out rules across #8446, assembled Cosmic passphrases, MSL (31d/28vec), and 479484.")


def section2_part_b(g_rows: list[str], mat_obj: dict, curator: CandidateCurator) -> None:
    """[2] Part B — First Verse of Poem #1710 (`Roses are White but often Red`) & `White <-> Red`."""
    print("\n" + "=" * 94)
    print("=== [2] PART B — POEM #1710 ('ROSES ARE WHITE BUT OFTEN RED') & WHITE <-> RED SWAP ===")
    print("=" * 94)

    flat = "".join(g_rows)
    cnt_k, cnt_w, cnt_f, cnt_b, cnt_y = (flat.count(ch) for ch in ("K", "W", "F", "B", "Y"))
    p1_k, p1_b, p1_r = 1, 3, 4
    print(f"  Poem #1710: {POEM_1710}")
    print(f"  Piece 1 (8 cards): Black={p1_k}, Blue={p1_b}, Red={p1_r} | words={[w for _,_,w in PIECE1_CARDS]}")
    print(f"  Piece 2 (Genesis 14x14): Black={cnt_k}, White={cnt_w}, FEFEFE={cnt_f} (W+F={cnt_w+cnt_f}), Blue={cnt_b}, Yellow={cnt_y}")

    # 2A. 196-cell prime sums under spiral_ccw & row_major + shifted 24-colored prime sums
    spiral = mat_obj["spiral"]
    row_coords = [(r, c) for r in range(14) for c in range(14)]
    col_coords = [(r, c) for c in range(14) for r in range(14)]

    prime_sums_report: dict[str, dict[str, int]] = {}
    for oname, coords in (("spiral_ccw", spiral), ("row_major", row_coords), ("col_major", col_coords)):
        psums = {ch: 0 for ch in "KWFBY"}
        for i, (r, c) in enumerate(coords):
            psums[g_rows[r][c]] += PRIMES_250[i]
        prime_sums_report[oname] = psums
        print(
            f"  196-prime sums ({oname:10s}): K={psums['K']} W={psums['W']} F={psums['F']} "
            f"(W+F={psums['W']+psums['F']}) B={psums['B']} Y={psums['Y']} (Y+B={psums['Y']+psums['B']})"
        )

    center_2x2 = {(6, 6), (6, 7), (7, 6), (7, 7)}
    center_primes = [PRIMES_250[i] for i, (r, c) in enumerate(spiral) if (r, c) in center_2x2]
    print(f"  Center 4 White cells (spiral 193..196): primes={center_primes} sum={sum(center_primes)}")

    colored_24 = [(i, r, c, g_rows[r][c]) for i, (r, c) in enumerate(spiral) if g_rows[r][c] in ("Y", "B")]
    colored_25_f = [(i, r, c, g_rows[r][c]) for i, (r, c) in enumerate(spiral) if g_rows[r][c] in ("Y", "B", "F")]
    y_sum_25f = sum(PRIMES_250[idx] for idx, (_, _, _, ch) in enumerate(colored_25_f) if ch == "Y")
    b_sum_25f = sum(PRIMES_250[idx] for idx, (_, _, _, ch) in enumerate(colored_25_f) if ch == "B")
    f_prime_25f = [PRIMES_250[idx] for idx, (_, _, _, ch) in enumerate(colored_25_f) if ch == "F"][0]
    print(f"  25-colored (Y+B+F) primes: Y={y_sum_25f}, B={b_sum_25f}, F={f_prime_25f} | Y+B={y_sum_25f+b_sum_25f}")

    y_idx24 = [idx for idx, (_, _, _, ch) in enumerate(colored_24) if ch == "Y"]
    b_idx24 = [idx for idx, (_, _, _, ch) in enumerate(colored_24) if ch == "B"]
    shifted_ybp: list[tuple[str, int, int]] = [("ybf25", y_sum_25f, b_sum_25f)]
    for sh_name, shift in (("red4", 4), ("fefefe1", 1), ("blue3", 3), ("cards8", 8), ("yellow9", 9), ("w85", 85), ("wf86", 86)):
        ys = sum(PRIMES_250[idx + shift] for idx in y_idx24)
        bs = sum(PRIMES_250[idx + shift] for idx in b_idx24)
        shifted_ybp.append((sh_name, ys, bs))
    print("  24-colored prime shifts:", [(n, y, b, y + b) for n, y, b in shifted_ybp[:5]])

    # 2B. 14x14 Matrix invariants & MSL under White <-> Red / Piece 1 color maps
    msl_wr_variants: list[tuple[str, str, int, int]] = []
    for name, pred in (
        ("K_only", lambda ch: ch == "K"),
        ("W_plus_Y_plus_F", lambda ch: ch in ("W", "Y", "F")),
        ("W_only", lambda ch: ch == "W"),
        ("W_plus_F", lambda ch: ch in ("W", "F")),
        ("W_plus_B", lambda ch: ch in ("W", "B")),
        ("W_plus_F_plus_B", lambda ch: ch in ("W", "F", "B")),
        ("K_plus_Y", lambda ch: ch in ("K", "Y")),
        ("K_plus_B_plus_F", lambda ch: ch in ("K", "B", "F")),
        ("B_plus_Y", lambda ch: ch in ("B", "Y")),
    ):
        mat = np.array([[1 if pred(g_rows[r][c]) else 0 for c in range(14)] for r in range(14)], dtype=np.int64)
        rs = [int(x) for x in mat.sum(axis=1)]
        cs = [int(x) for x in mat.sum(axis=0)]
        det_val = round(float(np.linalg.det(mat.astype(float))))
        tr_val = int(np.trace(mat))
        msl_str = "".join(map(str, rs + cs))
        msl_wr_variants.append((name, msl_str, det_val, tr_val))
        print(f"  14x14 binary ({name:15s}): det={det_val:4d} tr={tr_val:2d} msl={msl_str}")

    weighted_variants: list[tuple[str, str, int]] = []
    for wname, wmap in (
        ("Res_WtoR(K0,W2,F2,B6,Y4)", {"K": 0, "W": 2, "F": 2, "B": 6, "Y": 4}),
        ("Res_F_to_R(K0,W9,F2,B6,Y4)", {"K": 0, "W": 9, "F": 2, "B": 6, "Y": 4}),
        ("Res_canon(K0,W9,F9,B6,Y4)", {"K": 0, "W": 9, "F": 9, "B": 6, "Y": 4}),
        ("Cards_WtoR(K1,W4,F4,B3,Y0)", {"K": 1, "W": 4, "F": 4, "B": 3, "Y": 0}),
        ("Cards_F_only(K1,W0,F4,B3,Y0)", {"K": 1, "W": 0, "F": 4, "B": 3, "Y": 0}),
    ):
        rs = [sum(wmap[g_rows[r][c]] for c in range(14)) for r in range(14)]
        cs = [sum(wmap[g_rows[r][c]] for r in range(14)) for c in range(14)]
        tot = sum(rs)
        weighted_variants.append((wname, "".join(map(str, rs + cs)), tot))
        print(f"  14x14 weighted ({wname:28s}): total={tot} msl={''.join(map(str, rs + cs))[:40]}...")

    # 2C. Clean numeric/text tokens from Poem 1st verse + W<->R swap + 479484 adjusted + Harvard
    poem_tokens = [
        "rosesarewhitebutoftenred",
        "rosesarewhite",
        "butoftenred",
        "whitered",
        "redwhite",
        "whiteoftenred",
        "whiteisred",
        "rediswhite",
        "431",
        "134",
        "413",
        "341",
        "4310",
        "8586159",
        "8685159",
        "8686159",
        "86851159",
        "86851591",
        "85431",
        "86431",
        "485159",
        "486159",
        "864159",
        "854159",
        "8785189",
        "874189",
        "8786189",
        "418",
        "184",
        "854",
        "864",
        "485",
        "486",
        "81",
        "82",
        "89",
        "90",
        "340",
        "344",
        "18",
        "12",
        "45",
        "87",
        "85",
        "900",
        "298",
        "893",
        "475",
        "135",
        "K1B3R4",
        "4R3B1K",
        "KBBBRRRR",
        "KBBBRRRW",
        "KBBBWWWW",
        "06662222",
        "02226664",
        "472484",
        "484472",
        "472",
        "956",
        "4732",
        "641713",
        "1354",
        "523535",
        "599655",
        "801973",
        "48898",
        "49869",
        "4889865176757",
        "4986965176757",
        "49478111",
        "45080",
        "45643",
        "OBAFGKM",
        "obafgkm",
        "OBMFGKA",
        "obmfgka",
        "B2G5",
        "G5B2",
        "G2V",
        "B2V",
        "A0V",
        "M0V",
        "A3M7",
        "M7A3",
        "2537",
        "3527",
        "37",
        "73",
        "warcadigilogicnyouningt",
        "warningcautionlogicdigyoubanking",
    ]
    # Add 479484 adjusted by W<->R deltas & center/FEFEFE prime sums
    ybp_wr_adj = [
        "472484", "484472", "472", "956",
        str(479 + 4) + str(484 + 4),
        str(479 - 4) + str(484 - 4),
        str(479 + 85) + str(484 + 4),
        str(479 + 4) + str(484 + 85),
        str(479 * 4) + str(484 * 4),
        str(479484 + 971), str(479484 - 971),
        str(479484 + 563), str(479484 - 563),
        str(479484 + 4732),
        str(prime_sums_report["spiral_ccw"]["Y"]) + str(prime_sums_report["spiral_ccw"]["B"]),
        str(prime_sums_report["row_major"]["Y"]) + str(prime_sums_report["row_major"]["B"]),
    ]
    for sh_name, ys, bs in shifted_ybp:
        ybp_wr_adj.append(f"{ys}{bs}")
        ybp_wr_adj.append(f"{ys}_{bs}")

    # Direct additions (tier 1 so none dropped)
    for tok in poem_tokens + ybp_wr_adj:
        curator.add(tok, f"partB_direct:{tok}", tier=1, pbkdf2=(tok in ("472484", "641713", "497490", "4732")))

    # Combine Part B tokens with #8446 anchors systematically
    for idx_t, tok in enumerate(poem_tokens[:32]):
        for sep in ("", "_"):
            curator.add(f"479484{sep}{MSL_DEC}{sep}ciaobellao{sep}{tok}", f"pB_slot4:{tok}:{sep}", tier=1, pbkdf2=(tok in ("rosesarewhitebutoftenred", "431", "8586159", "472484", "B2G5", "OBAFGKM")))
        for yy in ("8686", ""):
            curator.add(f"{tok}{MSL_DEC}ciaobellao{yy}", f"pB_slot1:{tok}:{yy or 'E'}", tier=1)
        if idx_t < 10 or tok in ("472484", "641713", "OBAFGKM", "B2G5"):
            curator.add(f"{H8_EXPECTED}{tok}", f"pB_h8:{tok}", tier=2)
            curator.add(f"{tok}{H8_EXPECTED}", f"h8_pB:{tok}", tier=2)

    # Combine adjusted 479484 (`W<->R`) and swapped 14x14 `msl` variants in 4-slot recipe
    for y_adj in list(dict.fromkeys(ybp_wr_adj))[:16]:
        for yy in ("yinyang", "8686", ""):
            curator.add(f"{y_adj}{MSL_DEC}ciaobellao{yy}", f"ybp_wr:{y_adj}:{yy or 'E'}", tier=1)

    for idx_m, (mname, mstr, _, _) in enumerate(msl_wr_variants):
        for ybp in ("479484", "472484"):
            if ybp == "472484" and idx_m >= 5:
                continue
            for yy in ("yinyang", "8686", ""):
                curator.add(f"{ybp}{mstr}ciaobellao{yy}", f"msl_wr:{mname}:{ybp}:{yy or 'E'}", tier=1 if ybp == "479484" else 2)

    for wname, wstr, wtot in weighted_variants:
        for yy in ("yinyang", "8686", ""):
            curator.add(f"479484{wstr}ciaobellao{yy}", f"wmsl:{wname}:{yy or 'E'}", tier=1)
        curator.add(f"479484{MSL_DEC}ciaobellao{wtot}", f"wtot:{wname}", tier=1)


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


def _worker_pbkdf2_chunk(args: tuple[str, bytes, list[bytes]]) -> list[dict]:
    cname, ct_raw, pw_chunk = args
    salt, ct_enc = ct_raw[8:16], ct_raw[16:]
    hits: list[dict] = []
    for pw in pw_chunk:
        dk = hashlib.pbkdf2_hmac("sha256", pw, salt, 10000, 48)
        pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, dk[:32], dk[32:48])
        pt_unp = gsmg_oracle.unpad_pkcs7(pt_nopad)
        r_np = gsmg_oracle.racha_imprimible(pt_nopad)
        r_un = gsmg_oracle.racha_imprimible(pt_unp) if pt_unp is not None else 0
        if r_np >= 24 or r_un >= 24:
            hits.append({"ct": cname, "md": "pbkdf2_10000_sha256", "pw_repr": repr(pw[:80]), "racha": max(r_np, r_un), "pt_preview": repr((pt_unp or pt_nopad)[:80])})
        if pt_unp is not None and len(pt_unp) >= 32:
            for off in range(0, len(pt_unp) - 31):
                ok, w = gsmg_oracle.check_secp256k1_privkey(pt_unp[off : off + 32])
                if ok:
                    hits.append({"ct": cname, "md": "pbkdf2_10000_sha256", "pw_repr": repr(pw[:80]), "tipo": "SECP256K1_HIT", "wallet": w})
    return hits


def _worker_secp_chunk(items: list[tuple[bytes, str]]) -> list[tuple[str, str, str]]:
    hits: list[tuple[str, str, str]] = []
    for buf, lbl in items:
        for end, b in (("be", buf), ("le", buf[::-1])):
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(b)
            if ok:
                hits.append((f"{lbl}:{end}", b.hex(), wallet or "?"))
    return hits


def section3_oracle(curator: CandidateCurator) -> dict[str, object]:
    """[3] Fast Cryptographic Oracle (<= 4,000 unique passphrases, < 30s)."""
    print("\n" + "=" * 94)
    print("=== [3] FAST CRYPTOGRAPHIC ORACLE (`gsmg_oracle.py`, <= 4,000 PASSPHRASES) ===")
    print("=" * 94)

    oracle_pws, stats = curator.build_oracle_pool()
    assert len(oracle_pws) <= 4000, f"Oracle budget exceeded: {len(oracle_pws)}"
    cts = [(name, load_ct(name)) for name in TARGET_CTS]
    workers = min(16, os.cpu_count() or 4)

    print(
        f"  Pool stats: {stats} | workers={workers} | "
        f"Planned gsmg_oracle AES evals = {len(oracle_pws)} x 3 x 2 = {len(oracle_pws) * 6}"
    )

    t0 = time.perf_counter()
    aes_hits: list[dict] = []
    pbkdf2_hits: list[dict] = []
    secp_hits: list[tuple[str, str, str]] = []

    with ProcessPoolExecutor(max_workers=workers) as pool:
        # 1. Direct SECP256K1 checks on 32B hashes/buffers
        secp_items = list(curator.secp_32b.items())
        secp_chunks = [secp_items[i : i + 250] for i in range(0, len(secp_items), 250)]
        for res in pool.map(_worker_secp_chunk, secp_chunks):
            secp_hits.extend(res)

        # 2. gsmg_oracle.evaluar_candidato_aes across all 3 targets x (sha256, md5)
        chunk_sz = 180
        tasks = [
            (cname, ct_raw, oracle_pws[i : i + chunk_sz], md)
            for cname, ct_raw in cts
            for md in ("sha256", "md5")
            for i in range(0, len(oracle_pws), chunk_sz)
        ]
        for res in pool.map(_worker_aes_chunk, tasks):
            aes_hits.extend(res)

        # 3. Top-100 PBKDF2-HMAC-SHA256 (10,000 iters) check (subset of already counted passphrases)
        pb_tasks = [(cname, ct_raw, curator.pbkdf2_top) for cname, ct_raw in cts]
        for res in pool.map(_worker_pbkdf2_chunk, pb_tasks):
            pbkdf2_hits.extend(res)

    dt = time.perf_counter() - t0
    real_hits = [h for h in aes_hits if not str(h.get("tipo", "")).startswith("BAJA_ENTROPIA")]
    low_ent = [h for h in aes_hits if str(h.get("tipo", "")).startswith("BAJA_ENTROPIA")]
    print(
        f"  Oracle finished in {dt:.2f}s | Unique PWs={len(oracle_pws)} | "
        f"AES_Evals={len(oracle_pws) * 6} + PBKDF2={len(curator.pbkdf2_top) * 3} | "
        f"SECP_Checks={len(secp_items) * 2}"
    )
    print(
        f"  Results: Real_AES_Hits={len(real_hits)} | LowEnt_Stochastic={len(low_ent)} | "
        f"PBKDF2_Hits={len(pbkdf2_hits)} | SECP_Direct_Hits={len(secp_hits)}"
    )
    for h in real_hits[:20]:
        print("   [AES_REAL_HIT]", h)
    for h in pbkdf2_hits[:20]:
        print("   [PBKDF2_HIT]", h)
    for h in secp_hits[:20]:
        print("   [SECP_HIT]", h)
    for h in low_ent[:6]:
        print("   [LOW_ENT_NOISE]", h)

    return {
        "stats": stats,
        "oracle_dt": dt,
        "aes_evals": len(oracle_pws) * 6,
        "pbkdf2_evals": len(curator.pbkdf2_top) * 3,
        "secp_checks": len(secp_items) * 2,
        "real_hits": len(real_hits),
        "low_ent": len(low_ent),
        "pbkdf2_hits": len(pbkdf2_hits),
        "secp_hits": len(secp_hits),
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    tee = TeeLogger(BASE_DIR / "out_exp597.txt")
    old_stdout = sys.stdout
    sys.stdout = tee
    try:
        print("=" * 94)
        print("EXP 597 — VIA 1: 7x23 = 161 OF #8446, 'ZEROED OUT', & POEM #1710 (WHITE <-> RED)")
        print("=" * 94)

        h8, g_rows, mat_obj = section0_controls()
        curator = CandidateCurator(max_oracle=3000)
        section1_part_a(h8, curator)
        section2_part_b(g_rows, mat_obj, curator)
        summary = section3_oracle(curator)

        tot_dt = time.perf_counter() - t0
        print("\n" + "=" * 94)
        print(
            f"EXP 597 FINISHED in {tot_dt:.2f}s | Oracle={summary['oracle_dt']:.2f}s | "
            f"Unique_PWs={summary['stats']['oracle_unique']} | AES_Evals={summary['aes_evals']} | "
            f"Real_Hits={summary['real_hits']} | LowEnt={summary['low_ent']} | "
            f"PBKDF2_Hits={summary['pbkdf2_hits']} | SECP_Hits={summary['secp_hits']}"
        )
        print("=" * 94)
    finally:
        sys.stdout = old_stdout
        tee.close()


if __name__ == "__main__":
    main()
