"""
EXP 593: Complete Anatomy of the u=16 Hexadecimal Collapse in `dbbi[::-1]` (63 Tokens),
         Deterministic 16->Hex Bijections, `ct_salphaseion.txt` vs `ct_p32_trailing.txt`
         Byte-for-Byte Verification, and Reverse `(b,e)` / `(g,i)` on `faed[::-1]`,
         `clean70[::-1]`, and `S661[::-1]` (/strict-compliance).

  [0] Controls & Ablations (`/strict-compliance`):
      - Positive AES controls: `ct_phase2=648`, `ct_phase3=4090`, `ct_phase32=447`
      - Byte-for-byte identity & diff audit: `ct_salphaseion.txt` vs `ct_p32_trailing.txt`
      - 1,000x Monte Carlo random shuffle ablation of `dbbi` measuring `P(u <= 16)` under `(b,e)`
  [1] Complete Anatomy of the 16 Unique Tokens of `dbbi[::-1]` (63 Tokens):
      - All 63 tokens, 16 unique tokens & frequencies, 9x7 and 7x9 grids + ICs
      - Exact mechanism explaining why 3 forward tokens (`bh`, `ec`, `eh`) vanish (`u=19 -> 16`)
      - 63 -> 64 nibble padding and 63 -> 62 (31B) wall/boundary token drops
  [2] Deterministic Bijections `u16 -> 0..f` (63 Nibbles -> 64-Hex / 32-Byte Keys):
      - Lexicographical, length-split (7 singles + 9 doubles; 6 `b*` + 3 `e*` + 7 singles),
        first-appearance (`dbbi[::-1]` & forward suffix), frequency rank, and algebraic `% 16`
      - 16-nibble prefix/suffix padding (`h + H63`, `H63 + h`) -> ASCII, direct 64-hex OpenSSL
        passphrases, and SECP256K1 private key checks (big-endian & byte-reversed)
  [3] Reverse Suffix Tokenization (`(b,e)` & `(g,i)`) on `dbbi[::-1]`, `clean70[::-1]`, `faed[::-1]`, `S661[::-1]`
  [4] Cryptographic Oracle Evaluation (`gsmg_oracle.py`) on `ct_salphaseion.txt`,
      `ct_p32_trailing.txt`, `ct_cosmic.txt` + SECP256K1.
"""
from __future__ import annotations

import base64
import hashlib
import itertools
import random
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (  # noqa: E402
    VIC149,
    VIC_TABLE_32,
    decode_vic_digits,
    load_ct,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    ALPHA_9,
    TeeLogger,
    ascii_metrics,
    extract_clean70,
    index_of_coincidence,
    tokenize_escapes,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M91,
    PHASE2_ANS,
    PHASE31_HASH,
    PHASE31_HEXG,
    PHASE32_ANS,
    load_soup,
    sha_hex,
)
from test_exp592b_reverse_stream_dbbi_faed_s661_and_vic_mirror import (  # noqa: E402
    grid_ic,
    tokenize_left_absorb_ltr,
)

HEX_FWD = "0123456789abcdef"
HEX_REV = HEX_FWD[::-1]
WALL_COLS = frozenset((4, 6, 10))


def check_secp_both(bs32: bytes, label: str, secp_hits: list[tuple[str, str, str]]) -> None:
    """Checks 32-byte key in both big-endian and reversed byte order against GSMG wallets."""
    for endian, buf in (("be", bs32), ("le", bs32[::-1])):
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(buf)
        if ok:
            secp_hits.append((f"{label}:{endian}", buf.hex(), wallet or "?"))


def record_hex_even(
    hx: str,
    label: str,
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
    ascii_hits: list[tuple[float, int, str, bytes]],
    add_raw_bytes: bool = False,
    add_sha: bool = False,
) -> None:
    """Checks an even-length hex string via bytes->SECP256K1, ASCII metrics, and oracle pool."""
    pw_set.add(hx.encode("ascii"))
    if add_sha:
        pw_set.add(sha_hex(hx).encode("ascii"))
    bs = bytes.fromhex(hx)
    if add_raw_bytes and 1 <= len(bs) <= 800:
        pw_set.add(bs)
    if len(bs) >= 32:
        step = 1 if len(bs) <= 64 else max(1, (len(bs) - 32) // 16)
        offs = sorted({0, len(bs) - 32, *range(0, len(bs) - 31, step)})
        for off in offs:
            check_secp_both(bs[off : off + 32], f"{label}@{off}", secp_hits)
    for tag, buf in ((label, bs), (f"{label}:revB", bs[::-1])):
        ratio, pr, _, run = ascii_metrics(buf)
        if (ratio >= 0.80 and len(buf) >= 8) or run >= 8:
            ascii_hits.append((ratio, run, tag, buf))
            pw_set.add(buf)
            if pr == len(buf):
                pw_set.add(sha_hex(buf).encode("ascii"))


def col_readout(seq: list[str], rows: int, cols: int) -> list[str]:
    """Reads a row-major `rows x cols` token list column by column."""
    return [seq[r * cols + c] for c in range(cols) for r in range(rows)]


def tok_vals(tok: str, offset: int) -> tuple[int, int]:
    """Returns `(c1, c2)` numeric coordinates for a 1- or 2-char token."""
    if len(tok) == 1:
        return 0, ord(tok[0]) - offset
    return ord(tok[0]) - offset, ord(tok[1]) - offset


def section0_controls(soup: dict[str, str], dbbi: str, dbbi_rev: str) -> dict[str, object]:
    """[0] Positive controls, salph vs p32t byte-for-byte diff, and 1,000x MC shuffle ablation."""
    print("=" * 94 + "\n=== [0] CONTROLS & ABLATIONS (/strict-compliance) ===\n" + "=" * 94)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode(), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), PHASE31_HASH.encode(), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), sha_hex(PHASE32_ANS).encode(), md="sha256")
    assert res_p2 and res_p2.get("racha") == 648
    assert res_p3 and res_p3.get("racha") == 4090
    assert res_p32 and res_p32.get("racha") == 447 and VIC149 in res_p32["pt"].decode("latin1")
    assert bytes.fromhex(PHASE31_HEXG[2:])[::-1].startswith(b"The Times 03/Jan/2009")
    assert decode_vic_digits(VIC149, VIC_TABLE_32, ("1", "4")).lower() == M91
    print(f"  [CTRL 1 PASS] ct_phase2={res_p2['racha']} | ct_phase3={res_p3['racha']} | ct_phase32={res_p32['racha']} | VIC149->M91(91)")

    b64_salph = b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split()).decode("ascii")
    b64_p32t = b"".join((BASE_DIR / "ct_p32_trailing.txt").read_bytes().split()).decode("ascii")
    assert b64_salph == soup["H1_64"] + soup["H2_64"]
    raw_salph, raw_p32t = base64.b64decode(b64_salph), base64.b64decode(b64_p32t)
    assert len(raw_salph) == 96 and len(raw_p32t) == 96
    b64_eq_pos = [i for i, (a, b) in enumerate(zip(b64_salph, b64_p32t)) if a == b]
    byte_eq_pos = [i for i, (a, b) in enumerate(zip(raw_salph, raw_p32t)) if a == b]
    byte_diff_pos = [i for i in range(96) if raw_salph[i] != raw_p32t[i]]
    ham_bits = sum((a ^ b).bit_count() for a, b in zip(raw_salph, raw_p32t))
    ham_payload = sum((a ^ b).bit_count() for a, b in zip(raw_salph[16:], raw_p32t[16:]))
    print(f"  [CTRL 2 PASS] ct_salphaseion.txt vs ct_p32_trailing.txt IDENTICAL? {raw_salph == raw_p32t}")
    print(f"    Base64 (128B each): identical={len(b64_eq_pos)}/128 at {b64_eq_pos} (both have b64[63]='z': {b64_salph[63]}=={b64_p32t[63]})")
    print(f"    Decoded (96B each): identical={len(byte_eq_pos)}/96 at {byte_eq_pos} | diff={len(byte_diff_pos)}/96 bytes")
    print(f"    Salts: salph={raw_salph[8:16].hex()} vs p32t={raw_p32t[8:16].hex()} | Hamming={ham_bits}/768 bits (payload={ham_payload}/640)")
    print(f"    Payload entropies: salph={gsmg_oracle.entropia_shannon(raw_salph[16:]):.4f} | p32t={gsmg_oracle.entropia_shannon(raw_p32t[16:]):.4f}")

    assert gsmg_oracle.evaluar_candidato_aes(raw_salph, b"0" * 64, md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS)[::-1].encode(), md="sha256") is None

    rng = random.Random(593)
    chars = list(dbbi)
    u_be_list, n_be_list, u_gi_list = [], [], []
    n_le16_be = n_le16_exact63 = n_le16_gi = 0
    for _ in range(1000):
        rng.shuffle(chars)
        s = "".join(chars)
        t_be = tokenize_escapes(s, {"b", "e"})
        t_gi = tokenize_escapes(s, {"g", "i"})
        u_be, n_be, u_gi = len(set(t_be)), len(t_be), len(set(t_gi))
        u_be_list.append(u_be)
        n_be_list.append(n_be)
        u_gi_list.append(u_gi)
        if u_be <= 16:
            n_le16_be += 1
            if n_be == 63:
                n_le16_exact63 += 1
        if u_gi <= 16:
            n_le16_gi += 1
    p_be, p_be63, p_gi = n_le16_be / 1000.0, n_le16_exact63 / 1000.0, n_le16_gi / 1000.0
    print(
        f"  [ABL 1 PASS] MC 1,000x shuffles of dbbi(91) under (b,e): "
        f"u<=16 count={n_le16_be}/1000 (p={p_be:.4f}), (n==63 & u<=16)={n_le16_exact63}/1000 (p={p_be63:.4f}) | "
        f"u min/mean/max={min(u_be_list)}/{sum(u_be_list)/1000:.3f}/{max(u_be_list)} | "
        f"dist={sorted(Counter(u_be_list).items())}"
    )
    print(f"    MC 1,000x under (g,i): u<=16 count={n_le16_gi}/1000 (p={p_gi:.4f}), min/mean/max={min(u_gi_list)}/{sum(u_gi_list)/1000:.3f}/{max(u_gi_list)}")
    return {"raw_salph": raw_salph, "raw_p32t": raw_p32t, "mc_p_be": p_be, "mc_p_be63": p_be63, "mc_be_mean": sum(u_be_list) / 1000.0}


def section1_anatomy(dbbi: str, dbbi_rev: str) -> dict[str, object]:
    """[1] Full anatomy of the 63 tokens & 16 unique tokens of dbbi[::-1] under (b,e)."""
    print("\n" + "=" * 94 + "\n=== [1] ANATOMY OF THE 16 UNIQUE TOKENS OF `dbbi[::-1]` (63 TOKENS) ===\n" + "=" * 94)

    toks_fwd = tokenize_escapes(dbbi, {"b", "e"})
    toks_rev = tokenize_escapes(dbbi_rev, {"b", "e"})
    toks_ltr_suf = tokenize_left_absorb_ltr(dbbi, {"b", "e"})
    cnt_fwd, cnt_rev = Counter(toks_fwd), Counter(toks_rev)
    u19, u16 = sorted(cnt_fwd), sorted(cnt_rev)
    vanished = sorted(set(u19) - set(u16))
    assert len(toks_fwd) == 63 and len(u19) == 19
    assert len(toks_rev) == 63 and len(u16) == 16 and vanished == ["bh", "ec", "eh"]

    print(f"  dbbi     (91): {dbbi}")
    print(f"  dbbi_rev (91): {dbbi_rev}")
    print("  63 tokens of dbbi[::-1] (index:token):")
    for row_start in range(0, 63, 16):
        chunk = toks_rev[row_start : row_start + 16]
        print("   ", " ".join(f"{row_start + k:02d}:{t:2s}" for k, t in enumerate(chunk)))

    singles = [t for t in u16 if len(t) == 1]
    doubles = [t for t in u16 if len(t) == 2]
    b_dbls = [t for t in doubles if t.startswith("b")]
    e_dbls = [t for t in doubles if t.startswith("e")]
    print(f"\n  16 unique tokens ({len(singles)} singles {singles} + {len(doubles)} doubles [{len(b_dbls)} b* + {len(e_dbls)} e*]):")
    print("   ", ", ".join(f"{t}:{cnt_rev[t]}" for t in u16))
    print(f"    Singles total={sum(cnt_rev[t] for t in singles)}/63 | Doubles total={sum(cnt_rev[t] for t in doubles)}/63 (b*={sum(cnt_rev[t] for t in b_dbls)}, e*={sum(cnt_rev[t] for t in e_dbls)})")
    fwd_pos, vanished_spans = 0, {}
    for t in toks_fwd:
        if t in vanished:
            vanished_spans[t] = (fwd_pos, fwd_pos + len(t))
        fwd_pos += len(t)
    print(f"    Tokens vanished from forward (u=19 -> 16): {vanished} (subset rev<=fwd? {set(u16).issubset(set(u19))})")
    print("    Why they vanished: reversing dbbi shifts greedy pairing parity across `b/e` runs:")
    for vt, rise_ch, before_cnt, after_cnt in (("bh", "h", cnt_fwd["h"], cnt_rev["h"]), ("eh", "h", cnt_fwd["h"], cnt_rev["h"]), ("ec", "c", cnt_fwd["c"], cnt_rev["c"])):
        s0, s1 = vanished_spans[vt]
        print(f"      - fwd `{vt}` (dbbi[{s0}:{s1}]='{dbbi[s0:s1]}') splits in rev into `*{vt[0]} + {vt[1]}` (`{rise_ch}` rises {before_cnt}->{after_cnt});")
    print(f"      - `be`(fwd=9)->`eb`(rev=9), `eb`(fwd=3)->`be`(rev=1), and `dbbi` starts with `'d'` so rev ends in `'d'`, keeping standalone `'b'`=0 and `'e'`=0.")

    # All 36 escape pairs on dbbi[::-1]
    le16_pairs = []
    for c1, c2 in itertools.combinations(ALPHA_9, 2):
        ts = tokenize_escapes(dbbi_rev, {c1, c2})
        if len(set(ts)) <= 16:
            le16_pairs.append((len(ts), len(set(ts)), f"({c1},{c2})"))
    print(f"    All escape pairs with u<=16 on dbbi[::-1]: {sorted(le16_pairs)} (ONLY (b,e) gives n=63, u=16!)")

    # 9x7 and 7x9 grids + ICs
    for rows, cols in ((9, 7), (7, 9)):
        cic, ric = grid_ic(toks_rev, rows, cols)
        print(f"\n  Grid {rows}x{cols} of 63 tokens (colIC={cic:.4f}, rowIC={ric:.4f}, globalIC={index_of_coincidence(toks_rev):.4f}):")
        for r in range(rows):
            print(f"    r{r}: " + " ".join(f"{toks_rev[r * cols + c]:2s}" for c in range(cols)))

    # Wall/boundary alignment in dbbi 7x13
    pos = 0
    wall_only, wall_touch, tok_spans = [], [], []
    for idx, t in enumerate(toks_rev):
        fwd_idxs = [90 - p for p in range(pos, pos + len(t))]
        cols_13 = [i % 13 for i in fwd_idxs]
        rows_7 = [i // 13 for i in fwd_idxs]
        if all(c in WALL_COLS for c in cols_13):
            wall_only.append((idx, t, list(zip(rows_7, cols_13))))
        if any(c in WALL_COLS for c in cols_13):
            wall_touch.append(idx)
        tok_spans.append((idx, t, fwd_idxs, cols_13))
        pos += len(t)
    unique_once = [(idx, t) for idx, t in enumerate(toks_rev) if cnt_rev[t] == 1]
    print(f"\n  7x13 Wall & Boundary Anatomy (63 tokens):")
    print(f"    Tokens strictly inside C04/C06/C10 (len=1 walls): {wall_only} | Touching walls: {len(wall_touch)}/63")
    print(f"    Boundary tokens: idx 0='{toks_rev[0]}' (dbbi[89:91]='{dbbi[89:91]}'), idx 62='{toks_rev[62]}' (dbbi[0]='{dbbi[0]}') | Unique-count=1 tokens: {unique_once}")
    print(f"    Contrast LTR left-absorbing on fwd dbbi: n={len(toks_ltr_suf)}, u={len(set(toks_ltr_suf))} (vs RTL suffix n=63, u=16)")
    print(f"    63 nibbles + 1 leading/trailing nibble = 64 hex chars (32B = 256 bits) | Drop 1 token = 62 nibbles (31B = 248 bits)")
    return {
        "toks_rev": toks_rev,
        "toks_fwd": toks_fwd,
        "toks_ltr_suf": toks_ltr_suf,
        "u16": u16,
        "singles": singles,
        "doubles": doubles,
        "b_dbls": b_dbls,
        "e_dbls": e_dbls,
        "cnt_rev": cnt_rev,
        "wall_only_idxs": [x[0] for x in wall_only],
        "unique_once_idxs": [x[0] for x in unique_once],
    }


def build_16_hex_mappings(anat: dict[str, object]) -> list[tuple[str, dict[str, str]]]:
    """Constructs all natural deterministic bijections and algebraic mod-16 mappings u16 -> 0..f."""
    toks_rev: list[str] = anat["toks_rev"]  # type: ignore[assignment]
    u16: list[str] = anat["u16"]  # type: ignore[assignment]
    singles: list[str] = anat["singles"]  # type: ignore[assignment]
    doubles: list[str] = anat["doubles"]  # type: ignore[assignment]
    b_dbls: list[str] = anat["b_dbls"]  # type: ignore[assignment]
    e_dbls: list[str] = anat["e_dbls"]  # type: ignore[assignment]
    cnt_rev: Counter[str] = anat["cnt_rev"]  # type: ignore[assignment]

    mappings: list[tuple[str, dict[str, str]]] = []
    seen_tables: set[tuple[tuple[str, str], ...]] = set()

    def add_order(name: str, order16: list[str], add_rev: bool = True) -> None:
        assert len(order16) == 16 and set(order16) == set(u16), f"Bad order {name}: {order16}"
        for tag, digits in (("", HEX_FWD), ("_inv", HEX_REV)):
            if tag == "_inv" and not add_rev:
                continue
            mp = dict(zip(order16, digits))
            sig = tuple(sorted(mp.items()))
            if sig not in seen_tables:
                seen_tables.add(sig)
                mappings.append((f"{name}{tag}", mp))

    def add_explicit(name: str, mp: dict[str, str]) -> None:
        assert set(mp.keys()) == set(u16)
        sig = tuple(sorted(mp.items()))
        if sig not in seen_tables:
            seen_tables.add(sig)
            mappings.append((name, mp))

    # 1. Lexicographical & Length-grouped (7 singles + 9 doubles; 6 b* + 3 e* + 7 singles)
    add_order("lex", u16)
    add_order("len_s06_d7f", singles + doubles)  # _inv gives doubles->f..7, singles->6..0
    add_order("len_d08_s9f", doubles + singles)
    add_order("len_s17_d08f", [doubles[0]] + singles + doubles[1:])
    add_explicit("len_s17_d8f0_ex", {**dict(zip(singles, "1234567")), **dict(zip(doubles, "89abcdef0"))})
    add_explicit("len_d19_s0af_ex", {**dict(zip(doubles, "123456789")), **dict(zip(singles, "0abcdef"))})

    # Native value-preserving singles (a..i->1..9 leaves {0,2,5,a..f}; a..i->0..8 leaves {1,4,9,a..f})
    s19 = {t: str(ord(t) - 96) for t in singles}
    s08 = {t: str(ord(t) - 97) for t in singles}
    rem19, rem08 = "025abcdef", "149abcdef"
    add_explicit("singles19_dbl025af", {**s19, **dict(zip(doubles, rem19))})
    add_explicit("singles19_dblfa520", {**s19, **dict(zip(doubles, rem19[::-1]))})
    add_explicit("singles08_dbl149af", {**s08, **dict(zip(doubles, rem08))})
    add_explicit("singles08_dblfa941", {**s08, **dict(zip(doubles, rem08[::-1]))})

    # 7 singles + 3 e* = 10 decimal digits (0..9) | 6 b* = 6 hex letters (a..f)
    add_order("s_e_09_b_af", singles + e_dbls + b_dbls)
    add_order("e_s_09_b_af", e_dbls + singles + b_dbls)
    add_order("b_05_e_68_s_9f", b_dbls + e_dbls + singles)

    # 2. First appearance orders (dbbi[::-1] & forward suffix order)
    first_rev = list(dict.fromkeys(toks_rev))
    first_fwd_suf = list(dict.fromkeys(toks_rev[::-1]))
    last_rev = list(dict.fromkeys(toks_rev[::-1]))[::-1]  # by last occurrence ascending
    last_rev_desc = first_fwd_suf  # same as first appearance from end
    assert set(last_rev) == set(u16) and len(last_rev_desc) == 16

    add_order("first_rev", first_rev)
    add_order("first_rev_len", [t for t in first_rev if len(t) == 1] + [t for t in first_rev if len(t) == 2])
    add_order("first_fwd_suf", first_fwd_suf)
    add_order("first_fwd_suf_len", [t for t in first_fwd_suf if len(t) == 1] + [t for t in first_fwd_suf if len(t) == 2])
    add_order("last_rev_asc", last_rev)

    # 3. Frequency rank orders
    first_pos = {t: i for i, t in enumerate(first_rev)}
    freq_desc_lex = sorted(u16, key=lambda t: (-cnt_rev[t], t))
    freq_desc_first = sorted(u16, key=lambda t: (-cnt_rev[t], first_pos[t]))
    freq_asc_lex = sorted(u16, key=lambda t: (cnt_rev[t], t))
    freq_len_desc = sorted(singles, key=lambda t: (-cnt_rev[t], t)) + sorted(doubles, key=lambda t: (-cnt_rev[t], t))
    add_order("freq_desc_lex", freq_desc_lex)
    add_order("freq_desc_first", freq_desc_first)
    add_order("freq_asc_lex", freq_asc_lex)
    add_order("freq_len_desc", freq_len_desc)

    # 4. Algebraic formulas (ranked bijections + direct mod-16 mappings)
    for mode, off in (("19", 96), ("08", 97)):
        alg_specs = [
            ("sum", lambda c1, c2: c1 + c2),
            ("mul9", lambda c1, c2: c1 * 9 + c2),
            ("mul10", lambda c1, c2: c1 * 10 + c2),
            ("xor", lambda c1, c2: c1 ^ c2),
            ("revmul9", lambda c1, c2: c2 * 9 + c1),
            ("revmul10", lambda c1, c2: c2 * 10 + c1),
            ("prod", lambda c1, c2: c1 * c2),
        ]
        for aname, fn in alg_specs:
            scored = [(fn(*tok_vals(t, off)), t) for t in u16]
            if aname not in ("mul9", "mul10"):  # mul9/mul10 rank order == len_s06_d7f
                add_order(f"algrank_{aname}_{mode}", [t for _, t in sorted(scored)])
            direct_mp = {t: HEX_FWD[val % 16] for val, t in scored}
            add_explicit(f"algmod16_{aname}_{mode}", direct_mp)
        # Suffix-reversed algebraic formulas (`*b, *e` so c1 is first char in forward token)
        suf_mul9 = {t: HEX_FWD[((ord(t[::-1][0]) - off) * 9 + (0 if len(t) == 1 else ord(t[::-1][1]) - off)) % 16] for t in u16}
        add_explicit(f"algmod16_suf9_{mode}", suf_mul9)

    # Mirror 9..1 rank
    mir91 = sorted(u16, key=lambda t: ((0 if len(t) == 1 else 10 - (ord(t[0]) - 96)) * 10 + (10 - (ord(t[-1]) - 96)), t))
    add_order("alg_mir91", mir91)
    return mappings


def section2_bijections_and_padding(
    anat: dict[str, object],
    mappings: list[tuple[str, dict[str, str]]],
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
    ascii_hits: list[tuple[float, int, str, bytes]],
) -> None:
    """[2] Evaluates all deterministic u16->hex mappings with padding, trims, and grids."""
    print("\n" + "=" * 94 + "\n=== [2] DETERMINISTIC BIJECTIONS `u16 -> 0..f` (63 -> 64 HEX / 32 BYTES) ===\n" + "=" * 94)

    toks_rev: list[str] = anat["toks_rev"]  # type: ignore[assignment]
    toks_col9x7 = col_readout(toks_rev, 9, 7)
    toks_col7x9 = col_readout(toks_rev, 7, 9)
    drop_idxs = sorted({0, 62, *anat["wall_only_idxs"], *anat["unique_once_idxs"]})  # type: ignore[arg-type]

    uniq_h63: dict[str, list[str]] = {}
    n_h64_tested = n_secp_checks = n_drop62_checks = 0
    best_ascii: list[tuple[float, int, str, bytes]] = []

    for mname, mp in mappings:
        h63 = "".join(mp[t] for t in toks_rev)
        uniq_h63.setdefault(h63, []).append(mname)
        pw_set.add(h63.encode("ascii"))
        pw_set.add(h63[::-1].encode("ascii"))

        # All 16 prefix + 16 suffix single-nibble pads -> 64 hex chars (32 bytes)
        for h in HEX_FWD:
            for pos_tag, h64 in (("pre", h + h63), ("suf", h63 + h)):
                n_h64_tested += 1
                n_secp_checks += 2
                record_hex_even(
                    h64,
                    f"{mname}:{pos_tag}_{h}",
                    pw_set,
                    secp_hits,
                    best_ascii,
                    add_raw_bytes=(h in ("0", "f")),
                    add_sha=(h == "0"),
                )

        # Insert '0' at all 64 slots -> 32B SECP256K1 + ASCII check
        for slot in range(64):
            h64_ins = h63[:slot] + "0" + h63[slot:]
            bs32 = bytes.fromhex(h64_ins)
            n_secp_checks += 2
            check_secp_both(bs32, f"{mname}:ins0@{slot}", secp_hits)
            r, _, _, run = ascii_metrics(bs32)
            if r >= 0.80 or run >= 8:
                best_ascii.append((r, run, f"{mname}:ins0@{slot}", bs32))
                pw_set.add(bs32)

        # Reverse nibble stream + 9x7 / 7x9 column readouts (0-padded + SHA + SECP)
        for vtag, vseq in (("rev63", h63[::-1]), ("col9x7", "".join(mp[t] for t in toks_col9x7)), ("col7x9", "".join(mp[t] for t in toks_col7x9))):
            pw_set.add(vseq.encode("ascii"))
            for ptag, h64 in (("pre0", "0" + vseq), ("suf0", vseq + "0")):
                n_secp_checks += 2
                record_hex_even(h64, f"{mname}:{vtag}:{ptag}", pw_set, secp_hits, best_ascii, add_raw_bytes=True, add_sha=True)

        # 63 -> 62 tokens (31 bytes): all 63 single drops for ASCII check, key boundary drops for oracle
        for idx in range(63):
            h62 = h63[:idx] + h63[idx + 1 :]
            bs31 = bytes.fromhex(h62)
            n_drop62_checks += 1
            r, _, _, run = ascii_metrics(bs31)
            if r >= 0.80 or run >= 8:
                best_ascii.append((r, run, f"{mname}:drop@{idx}", bs31))
                pw_set.add(bs31)
            if idx in drop_idxs:
                pw_set.add(h62.encode("ascii"))
                pw_set.add(bs31)

    ascii_hits.extend(best_ascii)
    best_ascii.sort(key=lambda t: (t[0], t[1]), reverse=True)
    print(f"  Mappings generated: {len(mappings)} ({len(uniq_h63)} unique H63 strings)")
    for h63, names in list(uniq_h63.items())[:8]:
        print(f"    {names[0]:24s} -> H63={h63}")
    print(f"  Evaluated: {n_h64_tested} padded H64 (pre/suf 0..f), {n_drop62_checks} 31B drop-1 trims, {n_secp_checks} SECP256K1 checks")
    print(f"  Notable ASCII (>=80% or run>=8) in 32B/31B decodes: {len(best_ascii)} | Top 3={[(f'{r*100:.1f}%', run, lbl, bs[:24]) for r, run, lbl, bs in best_ascii[:3]]}")


def section3_apply_to_faed_clean70_s661(
    soup: dict[str, str],
    dbbi: str,
    dbbi_rev: str,
    mappings: list[tuple[str, dict[str, str]]],
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
    ascii_hits: list[tuple[float, int, str, bytes]],
) -> None:
    """[3] Applies reverse suffix tokenization (b,e) and (g,i) to dbbi_rev, clean70_rev, faed_rev, S661_rev."""
    print("\n" + "=" * 94 + "\n=== [3] REVERSE `(b,e)` & `(g,i)` ON `dbbi[::-1]`, `clean70[::-1]`, `faed[::-1]`, `S661[::-1]` ===\n" + "=" * 94)

    faed = soup["faed"]
    s661 = dbbi + faed
    rows_7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    c70_canon, _ = extract_clean70(rows_7, [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (4, 6, 10), (4, 6, 11), (0, 6, 11)])
    c70_4610 = "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10))

    targets = [
        ("dbbi_rev", dbbi_rev),
        ("c70_canon_rev", c70_canon[::-1]),
        ("c70_4610_rev", c70_4610[::-1]),
        ("faed_rev", faed[::-1]),
        ("S661_rev", s661[::-1]),
    ]

    # Part A: (b,e) across faed_rev, S661_rev, clean70_rev
    u16_be = set(mappings[0][1].keys())
    alg_only = [(n, m) for n, m in mappings if n.startswith("algmod16_")]
    core_names = {
        "lex", "lex_inv", "len_s06_d7f", "len_s06_d7f_inv",
        "singles19_dbl025af", "singles08_dbl149af", "s_e_09_b_af",
        "first_rev", "first_rev_inv", "first_fwd_suf",
        "freq_desc_lex", "freq_desc_lex_inv", "freq_asc_lex",
        "algrank_sum_19", "algrank_xor_19", "alg_mir91",
    }
    core_bijs = [(n, m) for n, m in mappings if n in core_names]
    n_eval_3 = 0

    for name, s in targets[1:]:
        ts = tokenize_escapes(s, {"b", "e"})
        in_u16 = [t for t in ts if t in u16_be]
        not_u16 = [t for t in ts if t not in u16_be]
        print(f"  (b,e) {name:14s}: n={len(ts):3d} u={len(set(ts)):2d} | in_u16={len(in_u16):3d} | extra={len(not_u16):2d} {sorted(set(not_u16))}")

        # 1) Algebraic mod16 formulas apply directly to all tokens (even when u > 16)
        for mode_tag, off in (("19", 96), ("08", 97)):
            for ftag, fn in (("sum", lambda a, b: a + b), ("mul9", lambda a, b: a * 9 + b), ("mul10", lambda a, b: a * 10 + b), ("xor", lambda a, b: a ^ b)):
                hx = "".join(HEX_FWD[fn(*tok_vals(t, off)) % 16] for t in ts)
                n_eval_3 += 1
                if len(hx) % 2 == 0:
                    record_hex_even(hx, f"be:{name}:{ftag}_{mode_tag}", pw_set, secp_hits, ascii_hits, add_raw_bytes=True, add_sha=True)
                else:
                    record_hex_even("0" + hx, f"be:{name}:{ftag}_{mode_tag}:pre0", pw_set, secp_hits, ascii_hits, add_raw_bytes=True, add_sha=True)
                    record_hex_even(hx + "0", f"be:{name}:{ftag}_{mode_tag}:suf0", pw_set, secp_hits, ascii_hits, add_raw_bytes=True, add_sha=True)

        # 2) Filtered u16 stream mapped through core bijections
        for mname, mp in core_bijs:
            hx_filt = "".join(mp[t] for t in in_u16)
            n_eval_3 += 1
            if len(hx_filt) % 2 == 0:
                record_hex_even(hx_filt, f"be_filt:{name}:{mname}", pw_set, secp_hits, ascii_hits, add_raw_bytes=(len(hx_filt) <= 64), add_sha=True)
            else:
                record_hex_even("0" + hx_filt, f"be_filt:{name}:{mname}:pre0", pw_set, secp_hits, ascii_hits, add_sha=True)
                record_hex_even(hx_filt + "0", f"be_filt:{name}:{mname}:suf0", pw_set, secp_hits, ascii_hits, add_sha=True)

        # 3) Map 25 unique tokens in faed_rev / S661_rev directly to hex via (rank % 16)
        if len(set(ts)) > 16:
            cnt = Counter(ts)
            for oname, u_ord in (("lex", sorted(cnt)), ("freq", [t for t, _ in cnt.most_common()]), ("first", list(dict.fromkeys(ts)))):
                mp25 = {t: HEX_FWD[i % 16] for i, t in enumerate(u_ord)}
                hx25 = "".join(mp25[t] for t in ts)
                n_eval_3 += 1
                if len(hx25) % 2 == 0:
                    record_hex_even(hx25, f"be_m16:{name}:{oname}", pw_set, secp_hits, ascii_hits, add_sha=True)
                else:
                    record_hex_even("0" + hx25, f"be_m16:{name}:{oname}:pre0", pw_set, secp_hits, ascii_hits, add_sha=True)

    # Part B: (g,i) where dbbi_rev ALSO has u=16 (79 tokens), and c70_canon_rev (58, u=15) + c70_4610_rev (60, u=13) are 100% subsets!
    td_gi = tokenize_escapes(dbbi_rev, {"g", "i"})
    u16_gi = sorted(set(td_gi))
    gi_singles = [t for t in u16_gi if len(t) == 1]
    gi_doubles = [t for t in u16_gi if len(t) == 2]
    gi_first = list(dict.fromkeys(td_gi))
    gi_cnt = Counter(td_gi)
    gi_freq = sorted(u16_gi, key=lambda t: (-gi_cnt[t], t))
    print(f"\n  (g,i) dbbi_rev: n={len(td_gi)} u={len(u16_gi)} singles={gi_singles} doubles={gi_doubles}")

    gi_orders = [
        ("gi_lex", u16_gi),
        ("gi_lex_inv", u16_gi[::-1]),
        ("gi_len", gi_singles + gi_doubles),
        ("gi_len_inv", (gi_singles + gi_doubles)[::-1]),
        ("gi_first", gi_first),
        ("gi_first_inv", gi_first[::-1]),
        ("gi_freq", gi_freq),
        ("gi_freq_inv", gi_freq[::-1]),
    ]
    for name, s in targets:
        ts_gi = tokenize_escapes(s, {"g", "i"})
        in_gi = [t for t in ts_gi if t in u16_gi]
        print(f"  (g,i) {name:14s}: n={len(ts_gi):3d} u={len(set(ts_gi)):2d} | in_u16_gi={len(in_gi):3d}/{len(ts_gi):3d}")
        for mname, ord_gi in gi_orders:
            mp = dict(zip(ord_gi, HEX_FWD))
            hx = "".join(mp[t] for t in in_gi)
            n_eval_3 += 1
            if len(hx) % 2 == 0:
                record_hex_even(hx, f"{mname}:{name}", pw_set, secp_hits, ascii_hits, add_raw_bytes=(len(hx) <= 80), add_sha=True)
            else:
                for ptag, hx_even in (("pre0", "0" + hx), ("suf0", hx + "0"), ("drop0", hx[1:]), ("dropL", hx[:-1])):
                    record_hex_even(hx_even, f"{mname}:{name}:{ptag}", pw_set, secp_hits, ascii_hits, add_raw_bytes=(len(hx_even) <= 80), add_sha=True)

    assert len(alg_only) >= 1
    print(f"  Section [3] hex streams processed: {n_eval_3} | Unique passphrases so far: {len(pw_set)}")


def section4_oracle(
    cts: list[tuple[str, bytes]],
    pw_set: set[bytes],
    secp_hits: list[tuple[str, str, str]],
    ascii_hits: list[tuple[float, int, str, bytes]],
) -> tuple[int, int, int, float]:
    """[4] Evaluates all generated hex passphrases & byte buffers in gsmg_oracle.py."""
    print("\n" + "=" * 94 + "\n=== [4] CRYPTOGRAPHIC ORACLE (`gsmg_oracle.py`) & SECP256K1 SUMMARY ===\n" + "=" * 94)

    pw_list = sorted(pw for pw in pw_set if 1 <= len(pw) <= 1024)
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Unique passphrases: {len(pw_list)} | Targets: {[c[0] for c in cts]} x (sha256, md5) -> {n_evals} AES evals")

    t0 = time.time()
    aes_hits = 0
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    aes_hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0

    ascii_hits.sort(key=lambda t: (t[0], t[1]), reverse=True)
    print(f"  Oracle completed in {dt:.2f}s | AES Hits={aes_hits} | SECP256K1 Hits={len(secp_hits)} | Notable ASCII={len(ascii_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    if ascii_hits:
        print(f"  Top 5 ASCII buffers: {[(f'{r*100:.1f}%', run, lbl, bs[:28]) for r, run, lbl, bs in ascii_hits[:5]]}")
    return len(pw_list), n_evals, aes_hits, dt


def main() -> None:
    tee = TeeLogger(BASE_DIR / "out_exp593.txt")
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        dbbi = soup["dbbi"]
        dbbi_rev = dbbi[::-1]
        ctrl = section0_controls(soup, dbbi, dbbi_rev)
        anat = section1_anatomy(dbbi, dbbi_rev)
        mappings = build_16_hex_mappings(anat)

        pw_set: set[bytes] = set()
        secp_hits: list[tuple[str, str, str]] = []
        ascii_hits: list[tuple[float, int, str, bytes]] = []

        section2_bijections_and_padding(anat, mappings, pw_set, secp_hits, ascii_hits)
        section3_apply_to_faed_clean70_s661(soup, dbbi, dbbi_rev, mappings, pw_set, secp_hits, ascii_hits)

        cts = [
            ("ct_salphaseion.txt", ctrl["raw_salph"]),  # type: ignore[list-item]
            ("ct_p32_trailing.txt", ctrl["raw_p32t"]),  # type: ignore[list-item]
            ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
        ]
        n_pws, n_evals, aes_hits, dt_eval = section4_oracle(cts, pw_set, secp_hits, ascii_hits)
        print("\n" + "=" * 94)
        print(
            f"EXP 593 FINISHED in {time.time() - t0:.2f}s | Passphrases={n_pws} | "
            f"Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={aes_hits} | SECP_Hits={len(secp_hits)}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
