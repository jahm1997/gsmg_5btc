"""
EXP 596: Exact 436 <-> 436 Bijective Crossing (`faed` 436 Tokens vs `p32_trail` 436 Bytes),
         `p32_mid` (1,539B = 19x81 = 57x27) <-> `faed` (570B = 19x30 = 57x10),
         and `dbbi` (91) <-> `M91` (91) Columnar/Rank/Index Coupling (/strict-compliance).

  [0] Positive & Ablation Controls (`/strict-compliance`):
      - `[CTRL 1 PASS]`: `ct_phase2=648B`, `ct_phase3=4090B`, `ct_phase32=2422B (447 + 1539 + 436)`,
        IBM1141/cp273 + Beaufort(`THEMATRIXHASYOU`) == `architect_full_monologue.txt` (1,539B),
        `VIC149 -> M91` (91B), and byte-exact anatomy of `p32_trail` (436B).
      - `[CTRL 2 PASS]`: `faed` tokenized with `(g, i)` == 436 tokens (25 unique) in fwd & rev;
        `dbbi` tokenized with `(b, e)` == 63 tokens (19 unique fwd, 16 unique rev).
      - `[CTRL 3 PASS]`: Synthetic 436B bijection (`H(B|T)=0.000` -> collapse under shuffle)
        and synthetic width-7/width-13 `M91` columnar round-trip + counterfactual AES ablations.
      - `[ABL 1 PASS]`: 200x Monte Carlo shuffle baselines for `H(byte|tok_id)`, MI, QG,
        printable ASCII ratio, `p32_mid <-> faed` (Pearson r & tiled MI), and `dbbi <-> M91`.
  [1] 1-to-1 Bijective Crossing: 436 Tokens of `faed` <-> 436 Bytes of `p32_trail`:
      - Token indices (first-appearance, alpha, freq-desc/asc, 5x5 Polybius), numeric sums
        (`1..18`, `1..9`, `0..8`), and 2-digit concatenations (`1..99`, `0..88`, `10..99`).
      - Crossed against `p32_trail`, `p32_trail[::-1]`, line/newline rotations (+ full 436-shift scan)
        via XOR, `(±) % 256`, `(±) % 26` on letters, and Conditional Entropy / MI vs 200x MC null.
      - Dedicated 128-byte Base64 slice (`ct_p32_trailing.txt`) crossing & mod-64 Base64 shifts.
  [2] Structural Coupling: `p32_mid` (1,539 = 19x81 = 57x27) <-> `faed` (570 = 19x30 = 57x10)
      and `dbbi` (91) <-> `M91` (91) columnar (width 7/13 + full 7!), rank-sort & index tests.
  [3] Fast Cryptographic Oracle (`< 20s`, <= 2,000 unique passphrases) on `ct_salphaseion.txt`,
      `ct_p32_trailing.txt`, `ct_cosmic.txt` (`sha256` & `md5`) + SECP256K1.
"""
from __future__ import annotations

import base64
import hashlib
import itertools
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Callable, Iterable, Sequence

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (  # noqa: E402
    VIC149,
    VIC_TABLE_32,
    decode_vic_digits,
    load_ct,
    load_quadgrams,
    score_qg,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    TRANS_08,
    TRANS_19,
    TeeLogger,
    ascii_metrics,
    extract_clean70,
    index_of_coincidence,
    tokenize_escapes,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M91,
    MSL_DEC,
    PHASE2_ANS,
    PHASE31_HASH,
    PHASE32_ANS,
    load_soup,
    sha_hex,
)
from test_exp589_k91_soup_6blocks_sha256_bef_and_s661_532tokens import (  # noqa: E402
    find_words,
    mean_std,
)
from test_exp594_even_odd_hex_bipartition_and_vic_columnar_transposition_faed import (  # noqa: E402
    columnar_decrypt,
    columnar_encrypt,
    disrupted_decrypt,
    disrupted_encrypt,
    rank_order,
)

B64_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
B64_INDEX = {ord(ch): i for i, ch in enumerate(B64_ALPHA)}
B64_SET = frozenset(B64_ALPHA.encode("ascii") + b"=")
POLY_AZ25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"


def entropy_from_np_counts(counts: np.ndarray, total: int) -> float:
    """Computes Shannon entropy (bits/symbol) from a NumPy array of positive counts."""
    nz = counts[counts > 0].astype(np.float64)
    if nz.size == 0 or total <= 0:
        return 0.0
    p = nz / float(total)
    return float(-np.sum(p * np.log2(p)))


def cond_entropy_and_mi_np(
    src_ids: np.ndarray,
    tgt_vals: np.ndarray,
    hy_precomputed: float | None = None,
) -> tuple[float, float, float]:
    """Fast vectorized `(H(Y), H(Y|X), I(X;Y))` for integer arrays (`0..255` target)."""
    n = int(src_ids.size)
    hy = entropy_from_np_counts(np.bincount(tgt_vals), n) if hy_precomputed is None else hy_precomputed
    hx = entropy_from_np_counts(np.bincount(src_ids), n)
    h_joint = entropy_from_np_counts(np.bincount(src_ids * 256 + tgt_vals), n)
    hy_x = h_joint - hx
    return hy, hy_x, hy - hy_x


def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Computes Pearson correlation coefficient for two equal-length numeric vectors."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def build_token_encodings(toks: Sequence[str]) -> dict[str, list[int]]:
    """Builds canonical 0..24, 5x5 Polybius, sum, and 2-digit encodings for 436 tokens."""
    cnt = Counter(toks)
    first_order = list(dict.fromkeys(toks))
    alpha_order = sorted(cnt.keys())
    freq_desc_order = [t for t, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))]
    freq_asc_order = list(reversed(freq_desc_order))

    m_first = {t: i for i, t in enumerate(first_order)}
    m_alpha = {t: i for i, t in enumerate(alpha_order)}
    m_fdesc = {t: i for i, t in enumerate(freq_desc_order)}
    m_fasc = {t: i for i, t in enumerate(freq_asc_order)}

    return {
        "idx_first": [m_first[t] for t in toks],
        "idx_alpha": [m_alpha[t] for t in toks],
        "idx_freq_desc": [m_fdesc[t] for t in toks],
        "idx_freq_asc": [m_fasc[t] for t in toks],
        "poly_col_alpha": [(m_alpha[t] % 5) * 5 + (m_alpha[t] // 5) for t in toks],
        "poly11_alpha": [10 * (m_alpha[t] // 5 + 1) + (m_alpha[t] % 5 + 1) for t in toks],
        "poly11_first": [10 * (m_first[t] // 5 + 1) + (m_first[t] % 5 + 1) for t in toks],
        "poly11_fdesc": [10 * (m_fdesc[t] // 5 + 1) + (m_fdesc[t] % 5 + 1) for t in toks],
        "poly_az_alpha": [ord(POLY_AZ25[m_alpha[t]]) for t in toks],
        "poly_az_fdesc": [ord(POLY_AZ25[m_fdesc[t]]) for t in toks],
        "sum19_raw": [sum(ord(c) - 96 for c in t) for t in toks],
        "sum08_raw": [sum(ord(c) - 97 for c in t) for t in toks],
        "sum_mod9_19": [((sum(ord(c) - 96 for c in t) - 1) % 9) + 1 for t in toks],
        "sum_mod9_08": [sum(ord(c) - 97 for c in t) % 9 for t in toks],
        "concat19": [int(t.translate(TRANS_19)) for t in toks],
        "concat08": [int(t.translate(TRANS_08)) for t in toks],
        "concat19_11_99": [int(t.translate(TRANS_19)) if len(t) == 2 else 11 * (ord(t) - 96) for t in toks],
        "concat19_rpad": [int(t.translate(TRANS_19)) if len(t) == 2 else 10 * (ord(t) - 96) for t in toks],
    }


class CandidatePool:
    """Bounded two-tier candidate collector with deduplication and fast SECP256K1 checks."""

    def __init__(self, max_oracle: int = 520) -> None:
        self.max_oracle = max_oracle
        self.tier1: list[bytes] = []
        self.tier2: list[bytes] = []
        self.seen_t1: set[bytes] = set()
        self.seen_t2: set[bytes] = set()
        self.secp_seen: set[bytes] = set()
        self.secp_hits: list[tuple[str, str, str]] = []

    def check_secp32(self, key32: bytes, label: str) -> None:
        """Checks a single 32-byte key (BE and LE) against GSMG SECP256K1 addresses."""
        for tag, cand in (("be", key32), ("le", key32[::-1])):
            if cand in self.secp_seen:
                continue
            self.secp_seen.add(cand)
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(cand)
            if ok:
                self.secp_hits.append((f"{label}:{tag}", cand.hex(), wallet or "?"))

    def add(
        self,
        val: bytes | str,
        label: str,
        tier: int = 1,
        add_sha: bool = True,
        check_secp_slices: bool = False,
    ) -> None:
        """Registers candidate passphrase (and optional SHA-256 hex + SECP256K1 slices)."""
        b = val.encode("latin1") if isinstance(val, str) else val
        if not b:
            return
        if check_secp_slices and len(b) >= 32:
            if len(b) <= 96:
                for off in range(0, len(b) - 31):
                    self.check_secp32(b[off : off + 32], f"{label}@{off}")
            else:
                self.check_secp32(b[:32], f"{label}@0")
                self.check_secp32(b[-32:], f"{label}@end")
            self.check_secp32(hashlib.sha256(b).digest(), f"{label}:sha256")
        elif len(b) == 32:
            self.check_secp32(b, label)

        if 1 <= len(b) <= 900:
            self._push(b, tier)
            if add_sha:
                self._push(sha_hex(b).encode("ascii"), tier)

    def _push(self, item: bytes, tier: int) -> None:
        if tier == 1:
            if item not in self.seen_t1:
                self.seen_t1.add(item)
                self.tier1.append(item)
        else:
            if item not in self.seen_t1 and item not in self.seen_t2:
                self.seen_t2.add(item)
                self.tier2.append(item)

    def export(self) -> list[bytes]:
        """Returns deduplicated passphrases up to `max_oracle`, keeping Tier 1 first."""
        out: list[bytes] = []
        seen: set[bytes] = set()
        for src in (self.tier1, self.tier2):
            for item in src:
                if item not in seen:
                    seen.add(item)
                    out.append(item)
                    if len(out) >= self.max_oracle:
                        return out
        return out


def decode_p32_mid_exact(p32_mid: bytes) -> str:
    """Decodes 1,539-byte `p32_mid` via latin1->cp273(IBM1141) + Beaufort `thematrixhasyou`."""
    beau_ct = p32_mid.decode("latin1").encode("cp273").decode("ascii")
    key = "thematrixhasyou"
    return "".join(
        chr(97 + ((ord(key[i % len(key)]) - 97) - (ord(ch) - 97)) % 26)
        for i, ch in enumerate(beau_ct)
    )


def shift_letters_aligned(buf: bytes, vals: Sequence[int], sign: int, compact: bool = False) -> str:
    """Applies `(letter_idx + sign * val) % 26` either position-aligned or compact-letters."""
    out: list[str] = []
    if not compact:
        for b, v in zip(buf, vals):
            if 65 <= b <= 90:
                out.append(chr(65 + (b - 65 + sign * v) % 26))
            elif 97 <= b <= 122:
                out.append(chr(97 + (b - 97 + sign * v) % 26))
            else:
                out.append(chr(b))
    else:
        letters = [b for b in buf if (65 <= b <= 90) or (97 <= b <= 122)]
        for i, b in enumerate(letters):
            v = vals[i % len(vals)]
            base = 65 if 65 <= b <= 90 else 97
            out.append(chr(base + (b - base + sign * v) % 26))
    return "".join(out)


def section0_controls(qg: dict[str, float], floor: float) -> dict[str, object]:
    """[0] Positive controls, `p32_trail` anatomy, tokenization verification & 200x MC baselines."""
    print("=" * 96)
    print("=== [0] POSITIVE & ABLATION CONTROLS (/strict-compliance) ===")
    print("=" * 96)

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p3 = load_ct("ct_phase3.txt")
    ct_p32 = load_ct("ct_phase32.txt")
    ct_salph = load_ct("ct_salphaseion.txt")
    ct_p32t = load_ct("ct_p32_trailing.txt")
    ct_cosmic = load_ct("ct_cosmic.txt")

    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, sha_hex(PHASE2_ANS).encode("ascii"), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(ct_p3, PHASE31_HASH.encode("ascii"), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, sha_hex(PHASE32_ANS).encode("ascii"), md="sha256")
    assert res_p2 is not None and res_p2["racha"] == 648
    assert res_p3 is not None and res_p3["racha"] == 4090
    assert res_p32 is not None and res_p32["racha"] == 447

    p2_bytes: bytes = res_p2["pt"]
    p3_bytes: bytes = res_p3["pt"]
    p32_full: bytes = res_p32["pt"]
    p32_447 = p32_full[:447]
    p32_mid = p32_full[447:1986]
    p32_trail = p32_full[1986:]

    arch_txt = (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8").strip()
    mid_beau_str = p32_mid.decode("latin1").encode("cp273").decode("ascii")
    assert len(p2_bytes) == 648 and len(p3_bytes) == 4090 and len(p32_full) == 2422
    assert len(p32_447) == 447 and len(p32_mid) == 1539 == len(arch_txt) and len(p32_trail) == 436
    assert decode_p32_mid_exact(p32_mid) == arch_txt
    assert decode_vic_digits(VIC149, VIC_TABLE_32, ("1", "4")).lower() == M91

    # Exact byte anatomy of p32_trail (436B)
    assert p32_trail[:4] == b"\r\n\r\n"
    assert p32_trail[4:153].decode("ascii") == VIC149
    assert p32_trail[153:157] == b"\r\n\r\n"
    assert p32_trail[157:302].startswith(b"Raising the stakes") and p32_trail[157:302].endswith(b"first one seen.")
    assert p32_trail[302:306] == b"\r\n\r\n"
    assert p32_trail[370:372] == b"\r\n"
    b64_128 = p32_trail[306:370] + p32_trail[372:436]
    ct_p32t_b64_file = b"".join((BASE_DIR / "ct_p32_trailing.txt").read_bytes().split())
    assert b64_128 == ct_p32t_b64_file and len(b64_128) == 128
    assert base64.b64decode(b64_128) == ct_p32t and ct_p32t.startswith(b"Salted__")

    print(
        f"  [CTRL 1 PASS] ct_phase2={len(p2_bytes)}B | ct_phase3={len(p3_bytes)}B | "
        f"ct_phase32={len(p32_full)}B (447 + 1539 + 436)"
    )
    print(
        f"    p32_mid (1539B): cp273+Beaufort(THEMATRIXHASYOU) == architect_full_monologue (1539B) | "
        f"unique_bytes={len(set(p32_mid))}"
    )
    print(
        "    p32_trail (436B) anatomy: "
        "[0:4]=CRLFx2(4B) + [4:153]=VIC149(149B->M91) + [153:157]=CRLFx2(4B) + "
        "[157:302]=chess_prose(145B) + [302:306]=CRLFx2(4B) + [306:370]=b64_L1(64B) + "
        "[370:372]=CRLF(2B) + [372:436]=b64_L2(64B)"
    )
    print(
        f"    p32_trail arithmetic: 436 - 14(\\r\\n) = 422 (== sum(dbbi_19)) | "
        f"436 - 7(\\r) = 429 (33x13) | H(trail)={gsmg_oracle.entropia_shannon(p32_trail):.4f}b "
        f"(uniq={len(set(p32_trail))}), H(b64_128)={gsmg_oracle.entropia_shannon(b64_128):.4f}b"
    )

    soup = load_soup()
    dbbi, faed = soup["dbbi"], soup["faed"]
    toks_f_fwd = tokenize_escapes(faed, {"g", "i"})
    toks_f_strrev = tokenize_escapes(faed[::-1], {"g", "i"})
    toks_d_fwd = tokenize_escapes(dbbi, {"b", "e"})
    toks_d_rev = tokenize_escapes(dbbi[::-1], {"b", "e"})
    assert len(faed) == 570 and len(toks_f_fwd) == 436 and len(set(toks_f_fwd)) == 25
    assert len(toks_f_strrev) == 436 and len(set(toks_f_strrev)) == 25
    assert len(dbbi) == 91 and len(toks_d_fwd) == 63 and len(set(toks_d_fwd)) == 19
    assert len(toks_d_rev) == 63 and len(set(toks_d_rev)) == 16
    print(
        f"  [CTRL 2 PASS] faed(570) with (g,i): fwd={len(toks_f_fwd)} toks ({len(set(toks_f_fwd))} uniq), "
        f"rev_str={len(toks_f_strrev)} toks ({len(set(toks_f_strrev))} uniq) | "
        f"dbbi(91) with (b,e): fwd={len(toks_d_fwd)} ({len(set(toks_d_fwd))} uniq), "
        f"rev_str={len(toks_d_rev)} ({len(set(toks_d_rev))} uniq)"
    )

    # Synthetic positive controls + ablations
    enc_fwd = build_token_encodings(toks_f_fwd)
    id_seq = np.array(enc_fwd["idx_first"], dtype=np.int32)
    syn_bytes = np.array([(int(tid) * 7 + 65) % 256 for tid in id_seq], dtype=np.int32)
    hy_syn, hyx_syn, mi_syn = cond_entropy_and_mi_np(id_seq, syn_bytes)
    assert abs(hyx_syn) < 1e-12 and abs(mi_syn - hy_syn) < 1e-12
    id_mut = id_seq.copy()
    rng_np = np.random.default_rng(42)
    rng_np.shuffle(id_mut)
    _, hyx_mut, _ = cond_entropy_and_mi_np(id_mut, syn_bytes)
    assert hyx_mut > 2.5

    # Synthetic M91 columnar transposition control (width 7 & width 13)
    k7 = rank_order("dbfaegc")
    k13 = rank_order(dbbi[:13])
    m91_enc7 = columnar_encrypt(M91, k7)
    m91_enc13 = columnar_encrypt(M91, k13)
    assert score_qg(M91, qg, floor) > -5.3
    assert score_qg(m91_enc7, qg, floor) < -6.5 and score_qg(m91_enc13, qg, floor) < -6.5
    assert columnar_decrypt(m91_enc7, k7) == M91 and columnar_decrypt(m91_enc13, k13) == M91
    assert gsmg_oracle.evaluar_candidato_aes(ct_salph, b"wrong_pass", md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(ct_p2, sha_hex(PHASE2_ANS)[::-1].encode("ascii"), md="sha256") is None
    print(
        f"  [CTRL 3 PASS] Synthetic 436B bijection H(B|T)={hyx_syn:.4f} (shuffled={hyx_mut:.4f}) | "
        f"M91 QG={score_qg(M91, qg, floor):.3f} -> w7={score_qg(m91_enc7, qg, floor):.3f}, "
        f"w13={score_qg(m91_enc13, qg, floor):.3f} -> 100% restored"
    )

    # 200x Monte Carlo shuffle baselines (fast vectorized)
    rng = random.Random(596)
    trail_arr = np.frombuffer(p32_trail, dtype=np.uint8).astype(np.int32)
    b64_arr = np.frombuffer(b64_128, dtype=np.uint8).astype(np.int32)
    b64_tok_slice_idx = np.array(list(range(306, 370)) + list(range(372, 436)), dtype=np.int32)
    c19_arr = np.array(enc_fwd["concat19"], dtype=np.int32)

    hy_trail = entropy_from_np_counts(np.bincount(trail_arr), 436)
    hy_b64 = entropy_from_np_counts(np.bincount(b64_arr), 128)

    m91_arr = np.array([ord(c) for c in M91], dtype=np.int32)
    hy_m91 = entropy_from_np_counts(np.bincount(m91_arr), 91)
    d_ords = np.array([ord(c) - 97 for c in dbbi], dtype=np.int32)
    d_list = list(dbbi)

    arch_arr = np.array([ord(c) - 97 for c in arch_txt], dtype=np.int32)
    hy_arch = entropy_from_np_counts(np.bincount(arch_arr), 1539)
    f_tiled = np.array([ord(faed[k % 570]) - 97 for k in range(1539)], dtype=np.int32)
    tok_tiled = np.array([int(id_seq[k % 436]) for k in range(1539)], dtype=np.int32)
    faed_rsum_19 = [sum(ord(c) - 96 for c in faed[r * 30 : (r + 1) * 30]) for r in range(19)]
    arch_rsum_19 = [sum(ord(c) - 96 for c in arch_txt[r * 81 : (r + 1) * 81]) for r in range(19)]

    mc_hyx_436, mc_mi_436, mc_hyx_128 = [], [], []
    mc_pr_xor, mc_qg_xor = [], []
    mc_hyx_m91_d, mc_qg_m91_w13, mc_qg_m91_sort = [], [], []
    mc_hyx_mid_f, mc_hyx_mid_t, mc_r19 = [], [], []

    for _ in range(200):
        perm_idx = rng_np.permutation(436)
        shuf_ids = id_seq[perm_idx]
        shuf_c19 = c19_arr[perm_idx]
        _, hyx, mi = cond_entropy_and_mi_np(shuf_ids, trail_arr, hy_trail)
        mc_hyx_436.append(hyx)
        mc_mi_436.append(mi)

        _, hyx_128, _ = cond_entropy_and_mi_np(shuf_ids[b64_tok_slice_idx], b64_arr, hy_b64)
        mc_hyx_128.append(hyx_128)

        xored = np.bitwise_xor(trail_arr, shuf_c19).astype(np.uint8).tobytes()
        pr, _, _, _ = ascii_metrics(xored)
        mc_pr_xor.append(pr)
        mc_qg_xor.append(score_qg(xored.decode("latin1"), qg, floor))

        d_shuf_arr = rng_np.permutation(d_ords)
        _, hyx_m, _ = cond_entropy_and_mi_np(d_shuf_arr, m91_arr, hy_m91)
        mc_hyx_m91_d.append(hyx_m)
        d_shuf_l = list(d_list)
        rng.shuffle(d_shuf_l)
        mc_qg_m91_w13.append(score_qg(columnar_decrypt(M91, rank_order(d_shuf_l[:13])), qg, floor))
        mc_qg_m91_sort.append(score_qg("".join(M91[i] for i in rank_order(d_shuf_l)), qg, floor))

        _, hyx_mid_f, _ = cond_entropy_and_mi_np(rng_np.permutation(f_tiled), arch_arr, hy_arch)
        _, hyx_mid_t, _ = cond_entropy_and_mi_np(rng_np.permutation(tok_tiled), arch_arr, hy_arch)
        mc_hyx_mid_f.append(hyx_mid_f)
        mc_hyx_mid_t.append(hyx_mid_t)

        fr_shuf = list(faed_rsum_19)
        rng.shuffle(fr_shuf)
        mc_r19.append(pearson_r(fr_shuf, arch_rsum_19))

    mc = {
        "hyx_436": mean_std(mc_hyx_436),
        "hyx_436_min": min(mc_hyx_436),
        "mi_436": mean_std(mc_mi_436),
        "mi_436_max": max(mc_mi_436),
        "hyx_128": mean_std(mc_hyx_128),
        "hyx_128_min": min(mc_hyx_128),
        "pr_xor": mean_std(mc_pr_xor),
        "pr_xor_max": max(mc_pr_xor),
        "qg_xor": mean_std(mc_qg_xor),
        "qg_xor_max": max(mc_qg_xor),
        "hyx_m91_d": mean_std(mc_hyx_m91_d),
        "hyx_m91_d_min": min(mc_hyx_m91_d),
        "qg_m91_w13": mean_std(mc_qg_m91_w13),
        "qg_m91_w13_max": max(mc_qg_m91_w13),
        "qg_m91_sort": mean_std(mc_qg_m91_sort),
        "qg_m91_sort_max": max(mc_qg_m91_sort),
        "hyx_mid_f": mean_std(mc_hyx_mid_f),
        "hyx_mid_f_min": min(mc_hyx_mid_f),
        "hyx_mid_t": mean_std(mc_hyx_mid_t),
        "hyx_mid_t_min": min(mc_hyx_mid_t),
        "r19": mean_std(mc_r19),
        "r19_max": max(abs(x) for x in mc_r19),
    }
    print(
        f"  [ABL 1 PASS] 200x MC baselines: "
        f"H(trail|tok)={mc['hyx_436'][0]:.4f}+/-{mc['hyx_436'][1]:.4f} (min={mc['hyx_436_min']:.4f}) | "
        f"MI={mc['mi_436'][0]:.4f}+/-{mc['mi_436'][1]:.4f} (max={mc['mi_436_max']:.4f}) | "
        f"H(b64_128|tok)={mc['hyx_128'][0]:.4f}+/-{mc['hyx_128'][1]:.4f} (min={mc['hyx_128_min']:.4f})"
    )
    print(
        f"    MC XOR printable={mc['pr_xor'][0]*100:.1f}%+/-{mc['pr_xor'][1]*100:.1f}% "
        f"(max={mc['pr_xor_max']*100:.1f}%), QG={mc['qg_xor'][0]:.3f}+/-{mc['qg_xor'][1]:.3f} | "
        f"M91_w13_QG={mc['qg_m91_w13'][0]:.3f} (max={mc['qg_m91_w13_max']:.3f}) | "
        f"H(arch|faed)={mc['hyx_mid_f'][0]:.4f}, H(arch|tok)={mc['hyx_mid_t'][0]:.4f} | "
        f"r19={mc['r19'][0]:+.4f}+/-{mc['r19'][1]:.4f} (max|r|={mc['r19_max']:.4f})"
    )

    return {
        "ct_salph": ct_salph,
        "ct_p32t": ct_p32t,
        "ct_cosmic": ct_cosmic,
        "p32_mid": p32_mid,
        "mid_beau": mid_beau_str,
        "arch": arch_txt,
        "p32_trail": p32_trail,
        "b64_128": b64_128,
        "dbbi": dbbi,
        "faed": faed,
        "toks_f_fwd": toks_f_fwd,
        "toks_f_strrev": toks_f_strrev,
        "mc": mc,
    }


def section1_bijective_436(
    ctx: dict[str, object],
    qg: dict[str, float],
    floor: float,
    pool: CandidatePool,
) -> dict[str, object]:
    """[1] 1-to-1 Bijective Crossing: 436 tokens of `faed` <-> 436 bytes of `p32_trail` + 128B Base64 slice."""
    print("\n" + "=" * 96)
    print("=== [1] 1-TO-1 BIJECTIVE CROSSING: 436 TOKENS OF `faed` <-> 436 BYTES OF `p32_trail` ===")
    print("=" * 96)

    p32_trail: bytes = ctx["p32_trail"]  # type: ignore[assignment]
    b64_128: bytes = ctx["b64_128"]  # type: ignore[assignment]
    ct_p32t: bytes = ctx["ct_p32t"]  # type: ignore[assignment]
    toks_fwd: list[str] = ctx["toks_f_fwd"]  # type: ignore[assignment]
    toks_strrev: list[str] = ctx["toks_f_strrev"]  # type: ignore[assignment]
    mc: dict[str, object] = ctx["mc"]  # type: ignore[assignment]

    tok_seqs: list[tuple[str, list[str]]] = [
        ("f_fwd", toks_fwd),
        ("f_tokrev", toks_fwd[::-1]),
        ("f_strrev", toks_strrev),
        ("f_strrev_rev", toks_strrev[::-1]),
    ]
    tok_encs = {tname: build_token_encodings(tseq) for tname, tseq in tok_seqs}

    # 1A. Full 436-shift cyclic scan for Conditional Entropy H(B | T) & MI (fast NumPy)
    mu_436, sd_436 = mc["hyx_436"]  # type: ignore[misc]
    mi_records: list[tuple[float, float, float, float, str]] = []
    trail_fwd_np = np.frombuffer(p32_trail, dtype=np.uint8).astype(np.int32)
    trail_rev_np = trail_fwd_np[::-1].copy()
    hy_trail = entropy_from_np_counts(np.bincount(trail_fwd_np), 436)

    for tname in ("f_fwd", "f_strrev"):
        ids_np = np.array(tok_encs[tname]["idx_first"], dtype=np.int32)
        for dir_lbl, base_np in (("fwd", trail_fwd_np), ("rev", trail_rev_np)):
            for shift in range(436):
                shifted = np.roll(base_np, -shift) if shift else base_np
                hy, hyx, mi = cond_entropy_and_mi_np(ids_np, shifted, hy_trail)
                z = (hyx - mu_436) / max(sd_436, 1e-9)
                mi_records.append((z, hyx, mi, hy, f"{tname} vs {dir_lbl}@rot{shift}"))

    mi_records.sort(key=lambda x: x[0])
    rot_offsets = (0, 2, 4, 153, 155, 157, 302, 304, 306, 370, 372)
    line_mi = [r for r in mi_records if any(r[4].endswith(f"rot{o}") for o in rot_offsets)]
    line_mi.sort(key=lambda x: x[0])

    print(
        f"  [1A] Mutual Information / Conditional Entropy Scan (1,744 cyclic alignments vs 200x MC "
        f"H(B|T)={mu_436:.4f}+/-{sd_436:.4f}, min_MC={mc['hyx_436_min']:.4f}):"
    )
    print("    Exact unrotated & line/newline-offset alignments (top 6 by lowest H(B|T)):")
    for z, hyx, mi, hy, lbl in line_mi[:6]:
        print(f"      {lbl:28s} | H(B)={hy:.4f} | H(B|T)={hyx:.4f} (z={z:+.2f}) | MI={mi:.4f}b")
    print("    Global top 4 across ALL 436 cyclic shifts:")
    for z, hyx, mi, hy, lbl in mi_records[:4]:
        print(f"      {lbl:28s} | H(B)={hy:.4f} | H(B|T)={hyx:.4f} (z={z:+.2f}) | MI={mi:.4f}b")

    # 1B. Arithmetic 436<->436 Crossings (line/newline offsets + top global MI shift rot75/rot143)
    trail_variants: list[tuple[str, bytes]] = [("trail_fwd", p32_trail), ("trail_rev", p32_trail[::-1])]
    for off in (2, 4, 75, 143, 153, 155, 157, 302, 304, 306, 370, 372):
        trail_variants.append((f"rot_{off}", p32_trail[off:] + p32_trail[:off]))

    cross_records: list[tuple[float, float, int, float, str, bytes]] = []
    salted_hits: list[tuple[str, bytes]] = []
    word_hits: list[tuple[str, bytes]] = []
    n_cross = 0

    for tname, enc_map in tok_encs.items():
        for ename, vals in enc_map.items():
            v_arr = np.array(vals, dtype=np.int32)
            v_u8 = v_arr & 0xFF
            for vname, tbuf in trail_variants:
                tb_arr = np.frombuffer(tbuf, dtype=np.uint8).astype(np.int32)
                ops = (
                    ("xor", np.bitwise_xor(tb_arr, v_u8).astype(np.uint8).tobytes()),
                    ("add256", ((tb_arr + v_arr) & 0xFF).astype(np.uint8).tobytes()),
                    ("sub256", ((tb_arr - v_arr) & 0xFF).astype(np.uint8).tobytes()),
                    ("rsub256", ((v_arr - tb_arr) & 0xFF).astype(np.uint8).tobytes()),
                )
                for oname, obuf in ops:
                    n_cross += 1
                    pr, _, az, run = ascii_metrics(obuf)
                    sc = score_qg(obuf.decode("latin1"), qg, floor) if (pr >= 0.70 and az >= 60) else floor
                    ent = entropy_from_np_counts(np.bincount(np.frombuffer(obuf, dtype=np.uint8)), 436)
                    lbl = f"{tname}:{ename}:{vname}:{oname}"
                    cross_records.append((pr, sc, run, ent, lbl, obuf))
                    if b"Salted__" in obuf or obuf.startswith(b"U2FsdGVk"):
                        salted_hits.append((lbl, obuf))
                        pool.add(obuf, lbl, tier=1, check_secp_slices=True)
                    elif pr >= 0.90 and az >= 80:
                        words = find_words(obuf.decode("latin1"))
                        if len(words) >= 3:
                            word_hits.append((f"{lbl}:{','.join(words[:3])}", obuf))
                            pool.add(obuf, lbl, tier=1, check_secp_slices=True)

                if vname in ("trail_fwd", "trail_rev", "rot_75") or ename in ("idx_first", "idx_alpha", "concat19", "sum_mod9_19"):
                    for comp in (False, True):
                        for sgn, stag in ((1, "add26"), (-1, "sub26")):
                            s_out = shift_letters_aligned(tbuf, vals, sgn, compact=comp)
                            n_cross += 1
                            sc = score_qg(s_out, qg, floor)
                            b_out = s_out.encode("latin1")
                            lbl = f"{tname}:{ename}:{vname}:{'cmp_' if comp else ''}{stag}"
                            ent = entropy_from_np_counts(np.bincount(np.frombuffer(b_out, dtype=np.uint8)), len(b_out))
                            cross_records.append((1.0, sc, len(s_out), ent, lbl, b_out))
                            if sc > -5.5:
                                pool.add(s_out, lbl, tier=1, check_secp_slices=True)

    by_pr = sorted(cross_records, key=lambda x: (x[0], x[2], x[1]), reverse=True)
    by_qg = sorted((r for r in cross_records if r[0] >= 0.70), key=lambda x: x[1], reverse=True)
    by_ent = sorted(cross_records, key=lambda x: x[3])
    for _, _, _, _, lbl, buf in by_pr[:12] + by_qg[:12] + by_ent[:8]:
        pool.add(buf, lbl, tier=1, check_secp_slices=True)
        nws = b"".join(buf.split())
        if 8 <= len(nws) <= 436:
            pool.add(nws, f"{lbl}:nws", tier=2)

    print(
        f"\n  [1B] Arithmetic Crossings ({n_cross} streams vs MC XOR printable="
        f"{mc['pr_xor'][0]*100:.1f}% max={mc['pr_xor_max']*100:.1f}%, "
        f"MC QG={mc['qg_xor'][0]:.3f} max={mc['qg_xor_max']:.3f}):"
    )
    print("    Top 4 by Printable ASCII Ratio:")
    for pr, sc, run, ent, lbl, buf in by_pr[:4]:
        print(f"      pr={pr*100:5.1f}% run={run:3d} H={ent:.3f} QG={sc:6.3f} | {lbl:38s} | {buf[:42]!r}")
    print("    Top 4 by Quadgram Score (pr>=70%, alpha>=60):")
    for pr, sc, run, ent, lbl, buf in by_qg[:4]:
        print(f"      QG={sc:6.3f} pr={pr*100:5.1f}% H={ent:.3f} | {lbl:38s} | {buf[:42]!r}")
    print("    Top 3 by Lowest Shannon Entropy:")
    for pr, sc, run, ent, lbl, buf in by_ent[:3]:
        print(f"      H={ent:.3f} pr={pr*100:5.1f}% QG={sc:6.3f} | {lbl:38s} | {buf[:42]!r}")

    # 1C. Dedicated 128-byte Base64 slice (ct_p32_trailing.txt) crossing
    mu_128, sd_128 = mc["hyx_128"]  # type: ignore[misc]
    slice_defs: list[tuple[str, Callable[[list[int]], list[int]]]] = [
        ("exact_306_372", lambda seq: seq[306:370] + seq[372:436]),
        ("tail128", lambda seq: seq[308:436]),
        ("head128", lambda seq: seq[:128]),
        ("off306_128", lambda seq: seq[306:434]),
        ("rev_exact_306_372", lambda seq: (seq[306:370] + seq[372:436])[::-1]),
    ]
    b64_mi_recs: list[tuple[float, float, float, str]] = []
    b64_cross_recs: list[tuple[float, float, str, bytes]] = []
    b64_salted_hits: list[tuple[str, bytes]] = []
    b64_valid_hits: list[tuple[str, bytes]] = []

    b64_np = np.frombuffer(b64_128, dtype=np.uint8).astype(np.int32)
    hy_b64 = entropy_from_np_counts(np.bincount(b64_np), 128)
    b64_idx_np = np.array([B64_INDEX[b] for b in b64_128], dtype=np.int32)
    ct_raw_np = np.frombuffer(ct_p32t, dtype=np.uint8).astype(np.int32)
    b64_alpha_np = np.frombuffer(B64_ALPHA.encode("ascii"), dtype=np.uint8)

    for tname in ("f_fwd", "f_tokrev", "f_strrev"):
        ids = tok_encs[tname]["idx_first"]
        for sname, sfn in slice_defs:
            sub_ids = np.array(sfn(ids), dtype=np.int32)
            _, hyx, mi = cond_entropy_and_mi_np(sub_ids, b64_np, hy_b64)
            z = (hyx - mu_128) / max(sd_128, 1e-9)
            b64_mi_recs.append((z, hyx, mi, f"{tname}:{sname}"))

            for ename, vals in tok_encs[tname].items():
                sub_v = np.array(sfn(vals), dtype=np.int32)
                sub_v96 = sub_v[:96]
                ops_b64 = (
                    ("xor", np.bitwise_xor(b64_np, sub_v & 0xFF).astype(np.uint8).tobytes()),
                    ("add256", ((b64_np + sub_v) & 0xFF).astype(np.uint8).tobytes()),
                    ("sub256", ((b64_np - sub_v) & 0xFF).astype(np.uint8).tobytes()),
                    ("b64_add64", b64_alpha_np[(b64_idx_np + sub_v) % 64].tobytes()),
                    ("b64_sub64", b64_alpha_np[(b64_idx_np - sub_v) % 64].tobytes()),
                    ("raw96_xor", np.bitwise_xor(ct_raw_np, sub_v96 & 0xFF).astype(np.uint8).tobytes()),
                    ("raw96_sub", ((ct_raw_np - sub_v96) & 0xFF).astype(np.uint8).tobytes()),
                )
                for oname, obuf in ops_b64:
                    lbl = f"b64:{tname}:{sname}:{ename}:{oname}"
                    pr, _, az, _ = ascii_metrics(obuf)
                    sc = score_qg(obuf.decode("latin1"), qg, floor) if (pr >= 0.70 and az >= 40) else floor
                    b64_cross_recs.append((pr, sc, lbl, obuf))
                    if oname.startswith("b64_"):
                        dec = base64.b64decode(obuf)
                        if dec.startswith(b"Salted__") or ascii_metrics(dec)[0] >= 0.80:
                            b64_valid_hits.append((f"{lbl}->b64dec", dec))
                            pool.add(dec, f"{lbl}->b64dec", tier=1, check_secp_slices=True)
                        pool.add(obuf, lbl, tier=2)
                    elif len(obuf) == 128 and all(b in B64_SET for b in obuf):
                        try:
                            dec = base64.b64decode(obuf, validate=True)
                            b64_valid_hits.append((f"{lbl}->valid_b64", dec))
                            pool.add(dec, f"{lbl}->valid_b64", tier=1, check_secp_slices=True)
                        except Exception:
                            pass
                    if b"Salted__" in obuf or obuf.startswith(b"U2FsdGVk"):
                        b64_salted_hits.append((lbl, obuf))
                        pool.add(obuf, lbl, tier=1, check_secp_slices=True)

    b64_mi_recs.sort(key=lambda x: x[0])
    b64_cross_recs.sort(key=lambda x: (x[1], x[0]), reverse=True)
    for _, _, lbl, buf in b64_cross_recs[:12]:
        pool.add(buf, lbl, tier=1, check_secp_slices=True)

    print(
        f"\n  [1C] 128-Byte Base64 Slice (`ct_p32_trailing.txt`) vs `faed` Tokens "
        f"(MC H(B64|tok)={mu_128:.4f}+/-{sd_128:.4f}, min={mc['hyx_128_min']:.4f}):"
    )
    for z, hyx, mi, lbl in b64_mi_recs[:4]:
        print(f"      {lbl:34s} | H(B64|T)={hyx:.4f} (z={z:+.2f}) | MI={mi:.4f}b")
    for pr, sc, lbl, buf in b64_cross_recs[:4]:
        print(f"      Top b64 crossing: QG={sc:6.3f} pr={pr*100:5.1f}% | {lbl} -> {buf[:40]!r}")
    print(
        f"    Salted__ hits={len(salted_hits) + len(b64_salted_hits)} | "
        f"Valid-Base64-decodes={len(b64_valid_hits)} | >=3-word ASCII hits={len(word_hits)}"
    )

    return {
        "best_mi_line": line_mi[0],
        "best_mi_global": mi_records[0],
        "best_pr": by_pr[0],
        "best_qg": by_qg[0] if by_qg else by_pr[0],
        "best_b64_mi": b64_mi_recs[0],
        "n_cross": n_cross,
        "special_hits": len(salted_hits) + len(b64_salted_hits) + len(b64_valid_hits) + len(word_hits),
    }


def section2_mid1539_and_dbbi_m91(
    ctx: dict[str, object],
    qg: dict[str, float],
    floor: float,
    pool: CandidatePool,
) -> dict[str, object]:
    """[2] Structural Coupling: `p32_mid` (1,539 = 19x81 = 57x27) <-> `faed` (570) & `dbbi` (91) <-> `M91` (91)."""
    print("\n" + "=" * 96)
    print("=== [2] STRUCTURAL COUPLING: `p32_mid` (1,539) <-> `faed` (570) & `dbbi` (91) <-> `M91` (91) ===")
    print("=" * 96)

    p32_mid: bytes = ctx["p32_mid"]  # type: ignore[assignment]
    mid_beau: str = ctx["mid_beau"]  # type: ignore[assignment]
    arch: str = ctx["arch"]  # type: ignore[assignment]
    faed: str = ctx["faed"]  # type: ignore[assignment]
    dbbi: str = ctx["dbbi"]  # type: ignore[assignment]
    toks_fwd: list[str] = ctx["toks_f_fwd"]  # type: ignore[assignment]
    mc: dict[str, object] = ctx["mc"]  # type: ignore[assignment]

    f1 = [ord(c) - 96 for c in faed]
    f0 = [ord(c) - 97 for c in faed]
    f1_rev = f1[::-1]
    d1 = [ord(c) - 96 for c in dbbi]
    d0 = [ord(c) - 97 for c in dbbi]

    # [2A] p32_mid (1,539 = 19x81 = 27x57) <-> faed (570 = 19x30 = 57x10)
    mid_views: list[tuple[str, Sequence[int]]] = [
        ("mid_raw", list(p32_mid)),
        ("mid_beau", [ord(c) for c in mid_beau]),
        ("arch", [ord(c) for c in arch]),
    ]
    mid_strs: dict[str, str] = {"mid_beau": mid_beau, "arch": arch}

    faed_rsum_19 = [sum(f1[r * 30 : (r + 1) * 30]) for r in range(19)]
    faed_rsum_57 = [sum(f1[r * 10 : (r + 1) * 10]) for r in range(57)]
    mid_rsum_19 = [sum(p32_mid[r * 81 : (r + 1) * 81]) for r in range(19)]
    arch_rsum_19 = [sum(ord(c) - 96 for c in arch[r * 81 : (r + 1) * 81]) for r in range(19)]
    mid_rsum_57 = [sum(p32_mid[r * 27 : (r + 1) * 27]) for r in range(57)]
    arch_rsum_57 = [sum(ord(c) - 96 for c in arch[r * 27 : (r + 1) * 27]) for r in range(57)]

    r_19_raw = pearson_r(faed_rsum_19, mid_rsum_19)
    r_19_arch = pearson_r(faed_rsum_19, arch_rsum_19)
    r_57_raw = pearson_r(faed_rsum_57, mid_rsum_57)
    r_57_arch = pearson_r(faed_rsum_57, arch_rsum_57)
    mu_r19, sd_r19 = mc["r19"]  # type: ignore[misc]
    z_r19_arch = (r_19_arch - mu_r19) / max(sd_r19, 1e-9)

    mu_mid_f, sd_mid_f = mc["hyx_mid_f"]  # type: ignore[misc]
    mu_mid_t, sd_mid_t = mc["hyx_mid_t"]  # type: ignore[misc]
    arch_np = np.array([ord(c) - 97 for c in arch], dtype=np.int32)
    hy_arch = entropy_from_np_counts(np.bincount(arch_np), 1539)
    _, hyx_mod570, mi_mod570 = cond_entropy_and_mi_np(
        np.array([ord(faed[k % 570]) - 97 for k in range(1539)], dtype=np.int32), arch_np, hy_arch
    )
    tok_ids_f = build_token_encodings(toks_fwd)["idx_first"]
    _, hyx_mod436, mi_mod436 = cond_entropy_and_mi_np(
        np.array([tok_ids_f[k % 436] for k in range(1539)], dtype=np.int32), arch_np, hy_arch
    )

    mid_exts: list[tuple[float, float, str, bytes]] = []
    n_mid_tests = 0

    def eval_mid_str_or_bytes(buf: bytes | str, lbl: str) -> None:
        nonlocal n_mid_tests
        n_mid_tests += 1
        b = buf.encode("latin1") if isinstance(buf, str) else buf
        s = buf if isinstance(buf, str) else buf.decode("latin1")
        pr, _, az, _ = ascii_metrics(b)
        sc = score_qg(s, qg, floor) if (pr >= 0.70 and az >= 16) else floor
        mid_exts.append((sc, pr, lbl, b))

    for vname, mstr in mid_strs.items():
        for fname, fseq in (("f1", f1), ("f0", f0), ("f1_rev", f1_rev)):
            cum_19, pair_19, mod_19, vig_19 = [], [], [], []
            for r in range(19):
                mrow = mstr[r * 81 : (r + 1) * 81]
                frow = fseq[r * 30 : (r + 1) * 30]
                pos = 0
                for d in frow:
                    pos = (pos + d) % 81
                    cum_19.append(mrow[pos])
                for j in range(0, 30, 2):
                    pair_19.append(mrow[(10 * frow[j] + frow[j + 1]) % 81])
                mod_19.append(mrow[sum(frow) % 81])
                for c in range(81):
                    vig_19.append(chr(97 + ((ord(mrow[c]) - 97) - frow[c % 30]) % 26))
            eval_mid_str_or_bytes("".join(cum_19), f"19x81:{vname}:{fname}:cum")
            eval_mid_str_or_bytes("".join(pair_19), f"19x81:{vname}:{fname}:pair")
            eval_mid_str_or_bytes("".join(mod_19), f"19x81:{vname}:{fname}:rsum_sel19")
            eval_mid_str_or_bytes("".join(vig_19), f"19x81:{vname}:{fname}:row_sub26")

            faed_csum_19 = [sum(fseq[r * 19 + c] for r in range(30)) for c in range(19)]
            faed_rsum_19_cur = [sum(fseq[r * 30 : (r + 1) * 30]) for r in range(19)]
            col_sub_19 = [
                chr(97 + ((ord(mstr[i]) - 97) - fseq[((i // 19) % 30) * 19 + (i % 19)]) % 26)
                for i in range(1539)
            ]
            eval_mid_str_or_bytes("".join(col_sub_19), f"81x19:{vname}:{fname}:col_sub26")
            for kname, key19 in (
                ("csum19", faed_csum_19),
                ("rsum19", faed_rsum_19_cur),
                ("head19", fseq[:19]),
                ("tail19", fseq[-19:]),
            ):
                for desc in (False, True):
                    ord19 = rank_order(key19, descending=desc)
                    tag_d = "d" if desc else "a"
                    eval_mid_str_or_bytes(columnar_decrypt(mstr, ord19), f"col19_dec:{vname}:{fname}:{kname}_{tag_d}")
                    eval_mid_str_or_bytes(columnar_encrypt(mstr, ord19), f"col19_enc:{vname}:{fname}:{kname}_{tag_d}")

            cum_57, dir_57, tern_57, rsel_57 = [], [], [], []
            for r in range(57):
                mrow = mstr[r * 27 : (r + 1) * 27]
                frow = fseq[r * 10 : (r + 1) * 10]
                pos = 0
                for d in frow:
                    pos = (pos + d) % 27
                    cum_57.append(mrow[pos])
                    dir_57.append(mrow[d])
                for j in range(0, 9, 3):
                    idx27 = (frow[j] % 3) * 9 + (frow[j + 1] % 3) * 3 + (frow[j + 2] % 3)
                    tern_57.append(mrow[idx27])
                rsel_57.append(mrow[sum(frow) % 27])
            eval_mid_str_or_bytes("".join(cum_57), f"57x27:{vname}:{fname}:cum")
            eval_mid_str_or_bytes("".join(dir_57), f"57x27:{vname}:{fname}:dir")
            eval_mid_str_or_bytes("".join(tern_57), f"57x27:{vname}:{fname}:tern27")
            eval_mid_str_or_bytes("".join(rsel_57), f"57x27:{vname}:{fname}:rsum_sel57")

            faed_csum_57 = [sum(fseq[r * 57 + c] for r in range(10)) for c in range(57)]
            faed_rsum_57_cur = [sum(fseq[r * 10 : (r + 1) * 10]) for r in range(57)]
            for kname, key57 in (("rsum57", faed_rsum_57_cur), ("csum57", faed_csum_57)):
                ord57 = rank_order(key57)
                eval_mid_str_or_bytes(columnar_decrypt(mstr, ord57), f"col57_dec:{vname}:{fname}:{kname}")
                eval_mid_str_or_bytes(columnar_encrypt(mstr, ord57), f"col57_enc:{vname}:{fname}:{kname}")

    f_raw_rep = [ord(faed[k % 570]) for k in range(1539)]
    f_d1_rep = [f1[k % 570] for k in range(1539)]
    tok_c19 = build_token_encodings(toks_fwd)["concat19"]
    tok_rep = [tok_c19[k % 436] for k in range(1539)]
    for vname, mbytes in mid_views:
        for kname, kseq in (("faed_ascii", f_raw_rep), ("faed_19", f_d1_rep), ("tok_c19", tok_rep)):
            eval_mid_str_or_bytes(bytes(mbytes[k] ^ kseq[k] for k in range(1539)), f"tile:{vname}:{kname}:xor")
            eval_mid_str_or_bytes(bytes((mbytes[k] - kseq[k]) & 0xFF for k in range(1539)), f"tile:{vname}:{kname}:sub")

    mid_exts.sort(key=lambda x: x[0], reverse=True)
    for _, _, lbl, buf in mid_exts[:15]:
        pool.add(buf, lbl, tier=1, check_secp_slices=True)

    print(f"  [2A] p32_mid (1,539 = 19x81 = 57x27) <-> faed (570 = 19x30 = 57x10):")
    print(
        f"    Row-sum Pearson r: 19-row raw={r_19_raw:+.4f}, arch={r_19_arch:+.4f} "
        f"(z={z_r19_arch:+.2f} vs MC max|r|={mc['r19_max']:.4f}) | "
        f"57-row raw={r_57_raw:+.4f}, arch={r_57_arch:+.4f}"
    )
    print(
        f"    Tiled H(arch|faed_mod570)={hyx_mod570:.4f} (z={(hyx_mod570-mu_mid_f)/max(sd_mid_f,1e-9):+.2f} vs MC={mu_mid_f:.4f}) | "
        f"H(arch|tok_mod436)={hyx_mod436:.4f} (z={(hyx_mod436-mu_mid_t)/max(sd_mid_t,1e-9):+.2f} vs MC={mu_mid_t:.4f})"
    )
    print(f"    Evaluated {n_mid_tests} aligned row/col/columnar/tiled extractions. Top 5 by QG:")
    for sc, pr, lbl, buf in mid_exts[:5]:
        print(f"      QG={sc:6.3f} pr={pr*100:5.1f}% | {lbl:36s} | {buf[:48]!r}")

    # [2B] dbbi (91 = 7x13) <-> M91 (91) — Columnar, Rank-Sort & Indexing
    dm_recs: list[tuple[float, float, str, str]] = []
    n_dm = 0

    def reg_m91(txt: str, lbl: str, tier: int = 1) -> None:
        nonlocal n_dm
        n_dm += 1
        sc = score_qg(txt, qg, floor)
        ic = index_of_coincidence(txt)
        dm_recs.append((sc, ic, lbl, txt))
        pool.add(txt, lbl, tier=tier, check_secp_slices=False)

    col_sums_13_1 = [sum(d1[r * 13 + c] for r in range(7)) for c in range(13)]
    col_sums_13_0 = [sum(d0[r * 13 + c] for r in range(7)) for c in range(13)]
    row_sums_7_1 = [sum(d1[r * 13 : (r + 1) * 13]) for r in range(7)]
    col_sums_7_1 = [sum(d1[r * 7 + c] for r in range(13)) for c in range(7)]

    keys_w13: list[tuple[str, Sequence[int | str]]] = [
        ("col_sums13_19", col_sums_13_1),
        ("col_sums13_08", col_sums_13_0),
        ("dbbi_head13", dbbi[:13]),
        ("dbbi_tail13", dbbi[-13:]),
        ("dbbi_rev13", dbbi[::-1][:13]),
        ("msl_head13", MSL_DEC[:13]),
        ("msl_tail13", MSL_DEC[-13:]),
    ] + [(f"dbbi_r{r}", dbbi[r * 13 : (r + 1) * 13]) for r in range(7)]

    keys_w7: list[tuple[str, Sequence[int | str]]] = [
        ("row_sums7_19", row_sums_7_1),
        ("col_sums7_13x7", col_sums_7_1),
        ("dbbi_head7", dbbi[:7]),
        ("dbbi_tail7", dbbi[-7:]),
        ("dbbi_col0", dbbi[0::13]),
        ("dbbi_col4", dbbi[4::13]),
        ("dbbi_col6", dbbi[6::13]),
        ("dbbi_col10", dbbi[10::13]),
    ]

    for mname, mseq in (("M91", M91), ("M91_rev", M91[::-1])):
        for width_tag, klist in (("w13", keys_w13), ("w7", keys_w7)):
            for kname, key in klist:
                for desc in (False, True):
                    order = rank_order(key, descending=desc)
                    td = "d" if desc else "a"
                    reg_m91(columnar_decrypt(mseq, order), f"{width_tag}_coldec:{mname}:{kname}:{td}", tier=1)
                    reg_m91(columnar_encrypt(mseq, order), f"{width_tag}_colenc:{mname}:{kname}:{td}", tier=1)
                    if mname == "M91" and not desc:
                        reg_m91(disrupted_decrypt(mseq, order, "left"), f"{width_tag}_disLdec:{kname}", tier=2)
                        reg_m91(disrupted_encrypt(mseq, order, "left"), f"{width_tag}_disLenc:{kname}", tier=2)

    # Exhaustive 7! = 5,040 width-7 columnar check on M91
    best_7fac_dec = (-99.0, (), "")
    best_7fac_enc = (-99.0, (), "")
    for perm in itertools.permutations(range(7)):
        p_list = list(perm)
        t_dec = columnar_decrypt(M91, p_list)
        s_dec = score_qg(t_dec, qg, floor)
        if s_dec > best_7fac_dec[0]:
            best_7fac_dec = (s_dec, perm, t_dec)
        t_enc = columnar_encrypt(M91, p_list)
        s_enc = score_qg(t_enc, qg, floor)
        if s_enc > best_7fac_enc[0]:
            best_7fac_enc = (s_enc, perm, t_enc)
    reg_m91(best_7fac_dec[2], f"exhaustive_7fac_dec:{best_7fac_dec[1]}", tier=1)
    reg_m91(best_7fac_enc[2], f"exhaustive_7fac_enc:{best_7fac_enc[1]}", tier=1)

    for desc in (False, True):
        td = "d" if desc else "a"
        wrow_13, wrow_13_inv = [], []
        for r in range(7):
            ord13 = rank_order(dbbi[r * 13 : (r + 1) * 13], descending=desc)
            inv13 = [0] * 13
            for i, p in enumerate(ord13):
                inv13[p] = i
            mrow = M91[r * 13 : (r + 1) * 13]
            wrow_13.append("".join(mrow[p] for p in ord13))
            wrow_13_inv.append("".join(mrow[p] for p in inv13))
        reg_m91("".join(wrow_13), f"row13_perm:{td}", tier=1)
        reg_m91("".join(wrow_13_inv), f"row13_invperm:{td}", tier=1)

        for dtag, dsrc in (("dbbi", dbbi), ("dbbi_rev", dbbi[::-1])):
            g_ord = rank_order(dsrc, descending=desc)
            g_inv = [0] * 91
            for i, p in enumerate(g_ord):
                g_inv[p] = i
            reg_m91("".join(M91[p] for p in g_ord), f"sort_M91_by_{dtag}:{td}", tier=1)
            reg_m91("".join(M91[p] for p in g_inv), f"invsort_M91_by_{dtag}:{td}", tier=1)
        m_ord = rank_order(M91, descending=desc)
        m_inv = [0] * 91
        for i, p in enumerate(m_ord):
            m_inv[p] = i
        reg_m91("".join(dbbi[p] for p in m_ord), f"sort_dbbi_by_M91:{td}", tier=1)
        reg_m91("".join(dbbi[p] for p in m_inv), f"invsort_dbbi_by_M91:{td}", tier=1)

    toks_d = tokenize_escapes(dbbi, {"b", "e"})
    toks_d_19 = [int(t.translate(TRANS_19)) for t in toks_d]
    for sname, sseq in (("d1", d1), ("d0", d0), ("d1_rev", d1[::-1]), ("tokBE_19", toks_d_19)):
        pos = 0
        cum_m = []
        for st in sseq:
            pos = (pos + st) % 91
            cum_m.append(M91[pos])
        reg_m91("".join(cum_m), f"cum_M91:{sname}", tier=1)
        if len(sseq) == 91:
            reg_m91("".join(M91[(i + sseq[i]) % 91] for i in range(91)), f"idx_plus:{sname}", tier=1)
            reg_m91("".join(M91[(i - sseq[i]) % 91] for i in range(91)), f"idx_minus:{sname}", tier=1)
        else:
            reg_m91("".join(M91[v % 91] for v in sseq), f"tok_direct:{sname}", tier=1)

    for bname, pred in (
        ("primes_bceg", lambda ch: ch in "bceg"),
        ("comp_adfhi", lambda ch: ch not in "bceg"),
        ("even_bdfh", lambda ch: ch in "bdfh"),
        ("odd_acegi", lambda ch: ch in "acegi"),
        ("esc_be", lambda ch: ch in "be"),
        ("nonesc_acdfghi", lambda ch: ch not in "be"),
    ):
        sub_m = "".join(M91[i] for i in range(91) if pred(dbbi[i]))
        reg_m91(sub_m, f"mask_M91:{bname}", tier=1)
        split_m = sub_m + "".join(M91[i] for i in range(91) if not pred(dbbi[i]))
        reg_m91(split_m, f"split_M91:{bname}", tier=2)

    clean70, _ = extract_clean70([dbbi[r * 13 : (r + 1) * 13] for r in range(7)], [(4, 6, 10)] * 5 + [(4, 6, 11)] * 2)
    c70_1 = [ord(c) - 96 for c in clean70]
    c70_csum10 = [sum(c70_1[r * 10 + c] for r in range(7)) for c in range(10)]
    reg_m91(columnar_decrypt(M91, rank_order(c70_csum10)), "w10_coldec:c70_csum10", tier=1)
    reg_m91(columnar_encrypt(M91, rank_order(c70_csum10)), "w10_colenc:c70_csum10", tier=1)

    d_np = np.array(d0, dtype=np.int32)
    m91_np = np.array([ord(c) for c in M91], dtype=np.int32)
    hy_m91, hyx_m91, mi_m91 = cond_entropy_and_mi_np(d_np, m91_np)
    mu_m91, sd_m91 = mc["hyx_m91_d"]  # type: ignore[misc]
    z_m91_mi = (hyx_m91 - mu_m91) / max(sd_m91, 1e-9)
    for tag, xseq in (("d1", d1), ("d0", d0)):
        pool.add(bytes(ord(M91[i]) ^ xseq[i] for i in range(91)), f"M91_xor_{tag}", tier=1, check_secp_slices=True)
        pool.add(bytes((ord(M91[i]) - xseq[i]) & 0xFF for i in range(91)), f"M91_sub_{tag}", tier=2)

    dm_recs.sort(key=lambda x: x[0], reverse=True)
    full91_only = [r for r in dm_recs if not r[2].startswith("exhaustive_") and not r[2].startswith("mask_M91:")]
    mask_only = [r for r in dm_recs if r[2].startswith("mask_M91:")]
    for _, _, lbl, txt in full91_only[:12] + mask_only[:4]:
        pool.add(txt, lbl, tier=1, check_secp_slices=True)

    print(
        f"\n  [2B] dbbi (91) <-> M91 (91) Columnar/Rank/Index ({n_dm} permutations + exhaustive 7!=5,040):"
    )
    print(
        f"    H(M91)={hy_m91:.4f}b | H(M91|dbbi)={hyx_m91:.4f}b (z={z_m91_mi:+.2f} vs MC {mu_m91:.4f}+/-{sd_m91:.4f}, "
        f"min={mc['hyx_m91_d_min']:.4f}) | MI={mi_m91:.4f}b"
    )
    print(
        f"    Exhaustive 7! (5,040) width-7 on M91: best_dec={best_7fac_dec[0]:.3f} perm={best_7fac_dec[1]} -> {best_7fac_dec[2][:42]!r}"
    )
    print(
        f"    MC nulls: w13={mc['qg_m91_w13'][0]:.3f} (max={mc['qg_m91_w13_max']:.3f}) | "
        f"sort={mc['qg_m91_sort'][0]:.3f} (max={mc['qg_m91_sort_max']:.3f})"
    )
    print("    Top 5 FULL-91 dbbi-keyed M91 permutations by QG:")
    for sc, ic, lbl, txt in full91_only[:5]:
        print(f"      QG={sc:6.3f} IC={ic:.5f} | {lbl:32s} | {txt[:46]!r}")
    print("    Top 3 subset-mask extractions of M91 (shorter English subsequences):")
    for sc, ic, lbl, txt in mask_only[:3]:
        print(f"      QG={sc:6.3f} len={len(txt):2d} | {lbl:32s} | {txt[:46]!r}")

    return {
        "r_19_raw": r_19_raw,
        "r_19_arch": r_19_arch,
        "z_r19_arch": z_r19_arch,
        "r_57_raw": r_57_raw,
        "r_57_arch": r_57_arch,
        "hyx_mod570": hyx_mod570,
        "hyx_mod436": hyx_mod436,
        "best_mid": mid_exts[0],
        "hyx_m91": hyx_m91,
        "z_m91_mi": z_m91_mi,
        "best_7fac_dec": best_7fac_dec,
        "best_dbbi_m91": full91_only[0],
        "n_mid_tests": n_mid_tests,
        "n_dm": n_dm,
    }


def section3_oracle(ctx: dict[str, object], pool: CandidatePool) -> tuple[int, int, int, float]:
    """[3] Fast Cryptographic Oracle (<20s, <=2,000 passphrases) on 3 targets + SECP256K1."""
    print("\n" + "=" * 96)
    print("=== [3] FAST CRYPTOGRAPHIC ORACLE (`gsmg_oracle.py`) & SECP256K1 ===")
    print("=" * 96)

    pw_list = pool.export()
    cts = [
        ("ct_salphaseion.txt", ctx["ct_salph"]),
        ("ct_p32_trailing.txt", ctx["ct_p32t"]),
        ("ct_cosmic.txt", ctx["ct_cosmic"]),
    ]
    n_evals = len(pw_list) * len(cts) * 2
    print(
        f"  Curated unique passphrases: {len(pw_list)} (Tier1={len(pool.tier1)}, Tier2={len(pool.tier2)}) | "
        f"Targets=3 x (sha256, md5) -> {n_evals} AES evals | SECP256K1 checks={len(pool.secp_seen)}"
    )

    t0 = time.time()
    aes_hits = 0
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)  # type: ignore[arg-type]
                if res is not None:
                    aes_hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0
    print(f"  Oracle completed in {dt:.2f}s | AES Hits={aes_hits} | SECP256K1 Hits={len(pool.secp_hits)}")
    for sh in pool.secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, aes_hits, dt


def main() -> None:
    tee = TeeLogger(BASE_DIR / "out_exp596.txt")
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        qg, floor = load_quadgrams()
        ctx = section0_controls(qg, floor)
        pool = CandidatePool(max_oracle=520)
        section1_bijective_436(ctx, qg, floor, pool)
        section2_mid1539_and_dbbi_m91(ctx, qg, floor, pool)
        n_pws, n_evals, aes_hits, dt_eval = section3_oracle(ctx, pool)

        print("\n" + "=" * 96)
        print(
            f"EXP 596 FINISHED in {time.time() - t0:.2f}s | Passphrases={n_pws} | "
            f"Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={aes_hits} | SECP_Hits={len(pool.secp_hits)}"
        )
        print("=" * 96)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
