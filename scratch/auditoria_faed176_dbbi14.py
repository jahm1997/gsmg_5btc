# -*- coding: utf-8 -*-
"""
Auditoria matematica y criptografica completa:
1) Flujo binario dual 176 = 22 x 8 bits en faed (lineal, rejillas exactas, H8, cp1141),
   pares mod 7/8 en faed y dbbi, posiciones binarias 1/0, y portadora restante de 394 chars.
2) Gramatica prefijo/sufijo de 14 simbolos unicos en dbbi (67 tokens der.->izq. y dual),
   biyecciones VIC FUBCDORA.LETHI, Base-14 BigInt, Huffman / Shannon-Fano, cruce con faed[538:570].
3) Evaluacion en gsmg_oracle.py (con controles positivos activos) + 500 barajados nulos.
"""

import base64
import hashlib
import heapq
import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle


# ---------------------------------------------------------------------------
# Utilidades de transformacion binaria, EBCDIC cp1141 y H8
# ---------------------------------------------------------------------------

def decode_cp1141(data: bytes) -> str:
    """Decodifica bytes en EBCDIC cp1141 (cp273 con 0x9F -> Euro U+20AC)."""
    s = data.decode("cp273", errors="replace")
    if 0x9F in data:
        out = []
        for b, ch in zip(data, s):
            out.append("\u20ac" if b == 0x9F else ch)
        return "".join(out)
    return s


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8_involution(data: bytes) -> bytes:
    """Involucion H8: inversion de bits por byte + inversion del orden de bytes."""
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def bits_to_bytes_8(bits: list[int], lsb_first: bool = False) -> bytes:
    n_bytes = len(bits) // 8
    out = bytearray()
    for i in range(n_bytes):
        chunk = bits[i * 8 : (i + 1) * 8]
        if lsb_first:
            chunk = chunk[::-1]
        val = 0
        for bit in chunk:
            val = (val << 1) | bit
        out.append(val)
    return bytes(out)


def bits_to_bytes_7(bits: list[int], offset: int = 0, lsb_first: bool = False) -> bytes:
    b_slice = bits[offset:]
    n_chars = len(b_slice) // 7
    out = bytearray()
    for i in range(n_chars):
        chunk = b_slice[i * 7 : (i + 1) * 7]
        if lsb_first:
            chunk = chunk[::-1]
        val = 0
        for bit in chunk:
            val = (val << 1) | bit
        out.append(val)
    return bytes(out)


# ---------------------------------------------------------------------------
# Reorganizaciones exactas de rejillas R x C
# ---------------------------------------------------------------------------

def grid_reorganizations(s: str, R: int, C: int) -> list[tuple[str, str]]:
    assert len(s) == R * C
    grid = [s[r * C : (r + 1) * C] for r in range(R)]
    cols = [[grid[r][c] for r in range(R)] for c in range(C)]
    out = []

    out.append((f"{R}x{C}_col", "".join(grid[r][c] for c in range(C) for r in range(R))))
    out.append((
        f"{R}x{C}_boust_row",
        "".join(grid[r][c] for r in range(R) for c in (range(C) if r % 2 == 0 else range(C - 1, -1, -1)))
    ))
    out.append((
        f"{R}x{C}_boust_col",
        "".join(grid[r][c] for c in range(C) for r in (range(R) if c % 2 == 0 else range(R - 1, -1, -1)))
    ))

    def spiral(clockwise: bool = True) -> str:
        top, bot, left, right = 0, R - 1, 0, C - 1
        res = []
        if clockwise:
            while top <= bot and left <= right:
                for c in range(left, right + 1):
                    res.append(grid[top][c])
                top += 1
                for r in range(top, bot + 1):
                    res.append(grid[r][right])
                right -= 1
                if top <= bot:
                    for c in range(right, left - 1, -1):
                        res.append(grid[bot][c])
                    bot -= 1
                if left <= right:
                    for r in range(bot, top - 1, -1):
                        res.append(grid[r][left])
                    left += 1
        else:
            while top <= bot and left <= right:
                for r in range(top, bot + 1):
                    res.append(grid[r][left])
                left += 1
                for c in range(left, right + 1):
                    res.append(grid[bot][c])
                bot -= 1
                if left <= right:
                    for r in range(bot, top - 1, -1):
                        res.append(grid[r][right])
                    right -= 1
                if top <= bot:
                    for c in range(right, left - 1, -1):
                        res.append(grid[top][c])
                    top += 1
        return "".join(res)

    out.append((f"{R}x{C}_spiral_cw", spiral(True)))
    out.append((f"{R}x{C}_spiral_ccw", spiral(False)))

    cols_lex = sorted(range(C), key=lambda c: tuple(cols[c]))
    out.append((f"{R}x{C}_sortcol_lex_row", "".join(grid[r][c] for r in range(R) for c in cols_lex)))
    out.append((f"{R}x{C}_sortcol_lex_col", "".join(cols[c][r] for c in cols_lex for r in range(R))))

    cols_hdr = sorted(range(C), key=lambda c: (grid[0][c], c))
    out.append((f"{R}x{C}_sortcol_hdr_row", "".join(grid[r][c] for r in range(R) for c in cols_hdr)))
    out.append((f"{R}x{C}_sortcol_hdr_col", "".join(cols[c][r] for c in cols_hdr for r in range(R))))

    cols_ge = sorted(range(C), key=lambda c: (sum(1 for ch in cols[c] if ch in ("g", "e")), c))
    out.append((f"{R}x{C}_sortcol_ge_row", "".join(grid[r][c] for r in range(R) for c in cols_ge)))
    out.append((f"{R}x{C}_sortcol_ge_col", "".join(cols[c][r] for c in cols_ge for r in range(R))))

    return out


# ---------------------------------------------------------------------------
# Estadistica de la portadora de 394 chars y frontera 538
# ---------------------------------------------------------------------------

def analyze_carrier_394(faed: str):
    carrier = "".join(ch for ch in faed if ch not in ("g", "e"))
    prefix_362 = "".join(ch for ch in faed[:538] if ch not in ("g", "e"))
    tail_32 = faed[538:]
    assert len(carrier) == 394
    assert len(prefix_362) == 362
    assert len(tail_32) == 32
    assert all(ch not in ("g", "e") for ch in tail_32)

    alpha7 = sorted("abcdfhi")
    cnt_all = Counter(carrier)
    cnt_pre = Counter(prefix_362)
    cnt_tail = Counter(tail_32)

    def ic(s):
        n = len(s)
        c = Counter(s)
        return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

    def ent(s):
        n = len(s)
        c = Counter(s)
        return -sum((v / n) * math.log2(v / n) for v in c.values())

    def chi2_unif(s, k=7):
        n = len(s)
        exp = n / k
        c = Counter(s)
        return sum(((c[ch] - exp) ** 2) / exp for ch in alpha7)

    chi2_hom = 0.0
    for ch in alpha7:
        tot_c = cnt_all[ch]
        e1 = tot_c * (len(prefix_362) / len(carrier))
        e2 = tot_c * (len(tail_32) / len(carrier))
        chi2_hom += ((cnt_pre[ch] - e1) ** 2) / e1 + ((cnt_tail[ch] - e2) ** 2) / e2

    bg = [carrier[i : i + 2] for i in range(len(carrier) - 1)]
    ic_bg = ic(bg)
    p_tail32_exact = math.comb(538, 176) / math.comb(570, 176)
    p_binom_32 = (394 / 570) ** 32

    runs = []
    cur = 0
    for ch in faed:
        if ch not in ("g", "e"):
            cur += 1
        else:
            if cur > 0:
                runs.append(cur)
                cur = 0
    if cur > 0:
        runs.append(cur)

    return {
        "cnt_all": dict(sorted(cnt_all.items())),
        "cnt_pre": dict(sorted(cnt_pre.items())),
        "cnt_tail": dict(sorted(cnt_tail.items())),
        "ic_all": ic(carrier),
        "ic_pre": ic(prefix_362),
        "ic_tail": ic(tail_32),
        "ent_all": ent(carrier),
        "ent_tail": ent(tail_32),
        "chi2_unif_all": chi2_unif(carrier),
        "chi2_unif_tail": chi2_unif(tail_32),
        "chi2_hom_pre_vs_tail": chi2_hom,
        "ic_bigrams_all": ic_bg,
        "p_tail32_hypergeom": p_tail32_exact,
        "p_tail32_binom": p_binom_32,
        "non_ge_runs_top5": sorted(runs, reverse=True)[:5],
    }


# ---------------------------------------------------------------------------
# Punto 2: Tokenizacion dbbi, VIC 14 chars, Base-14, Huffman / Shannon-Fano
# ---------------------------------------------------------------------------

def tokenize_dbbi_rtl(s: str) -> list[str]:
    tokens = []
    i = len(s) - 1
    while i >= 0:
        if s[i] in ("e", "f") and i - 1 >= 0 and s[i - 1] in ("b", "e", "f", "g", "h"):
            tokens.append(s[i - 1 : i + 1])
            i -= 2
        else:
            tokens.append(s[i])
            i -= 1
    tokens.reverse()
    return tokens


def tokenize_dbbi_ltr_prefix(s: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in ("e", "f") and i + 1 < len(s) and s[i + 1] in ("b", "e", "f", "g", "h"):
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(s[i])
            i += 1
    return tokens


def tokenize_dbbi_ltr_suffix(s: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(s):
        if i + 1 < len(s) and s[i] in ("b", "e", "f", "g", "h") and s[i + 1] in ("e", "f"):
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(s[i])
            i += 1
    return tokens


def huffman_codes(freqs: dict[str, int], swap_lr: bool = False) -> dict[str, str]:
    heap = []
    uid = 0
    for sym, w in sorted(freqs.items()):
        heapq.heappush(heap, (w, uid, sym))
        uid += 1
    if len(heap) == 1:
        return {heap[0][2]: "0"}
    while len(heap) > 1:
        w1, _, n1 = heapq.heappop(heap)
        w2, _, n2 = heapq.heappop(heap)
        heapq.heappush(heap, (w1 + w2, uid, (n1, n2)))
        uid += 1
    codes = {}

    def walk(node, prefix):
        if isinstance(node, str):
            codes[node] = prefix
        else:
            l_bit, r_bit = ("1", "0") if swap_lr else ("0", "1")
            walk(node[0], prefix + l_bit)
            walk(node[1], prefix + r_bit)

    walk(heap[0][2], "")
    return codes


def shannon_fano_codes(freqs: dict[str, int], swap_lr: bool = False) -> dict[str, str]:
    items = sorted(freqs.items(), key=lambda x: (-x[1], x[0]))
    codes = {}

    def split(sub, prefix):
        if len(sub) == 1:
            codes[sub[0][0]] = prefix or "0"
            return
        total = sum(w for _, w in sub)
        best_idx = 1
        best_diff = total
        acc = 0
        for i in range(1, len(sub)):
            acc += sub[i - 1][1]
            diff = abs((total - acc) - acc)
            if diff < best_diff:
                best_diff = diff
                best_idx = i
        l_bit, r_bit = ("1", "0") if swap_lr else ("0", "1")
        split(sub[:best_idx], prefix + l_bit)
        split(sub[best_idx:], prefix + r_bit)

    split(items, "")
    return codes


def decode_prefix_free(bitstr: str, codes: dict[str, str]) -> tuple[list[str], str]:
    inv = {v: k for k, v in codes.items()}
    out = []
    cur = ""
    for ch in bitstr:
        cur += ch
        if cur in inv:
            out.append(inv[cur])
            cur = ""
    return out, cur


def bigint_to_bytes(val: int) -> list[tuple[str, bytes]]:
    if val == 0:
        return [("big", b"\x00"), ("little", b"\x00")]
    nbytes = (val.bit_length() + 7) // 8
    b_big = val.to_bytes(nbytes, "big")
    b_lit = val.to_bytes(nbytes, "little")
    return [("big", b_big), ("little", b_lit), ("hex", b_big.hex().encode("ascii"))]


# ---------------------------------------------------------------------------
# Evaluador paralelo de AES (equivalente exacto a gsmg_oracle.evaluate_plaintext)
# ---------------------------------------------------------------------------

_WORKER_TARGETS = None


def _init_worker(targets_dict):
    global _WORKER_TARGETS
    _WORKER_TARGETS = targets_dict


def _eval_chunk(chunk: list[tuple[bytes, str]]):
    hits = []
    max_r = 0
    max_info = ""
    evals = 0
    for pw_b, lbl in chunk:
        for cname, (salt, ct_enc) in _WORKER_TARGETS.items():
            for md in ("sha256", "md5"):
                evals += 1
                key, iv = gsmg_oracle.openssl_kdf(pw_b, salt, md=md)
                pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
                res = gsmg_oracle.evaluate_plaintext(pt_nopad)
                if res is not None:
                    hits.append((cname, md, lbl, res["tipo"], res.get("racha")))
                r = gsmg_oracle.racha_imprimible(pt_nopad)
                if r > max_r:
                    max_r = r
                    max_info = f"{cname}/{md}/{lbl}"
    return hits, max_r, max_info, evals


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    t0 = time.time()
    print("=== [0] CONTROLES POSITIVOS DEL ORACULO ===", flush=True)
    for fname, pw in (
        ("ct_phase2.txt", "causality"),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ):
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            ct = base64.b64decode(b"".join(f.read().split()))
        h_pw = hashlib.sha256(pw.encode()).hexdigest().encode()
        res = gsmg_oracle.evaluar_candidato_aes(ct, h_pw, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["valido"], f"Fallo control {fname}"
        print(f"  [PASS] {fname}: {res['tipo']}, racha={res['racha']}", flush=True)

    targets = {}
    for fname in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            raw = base64.b64decode(b"".join(f.read().split()))
        targets[fname] = (raw[8:16], raw[16:])

    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        blk = json.load(f)
    faed = blk["faed"]
    dbbi = blk["dbbi"]

    candidates = {}

    def add_cand(data: bytes, label: str):
        if data and data not in candidates:
            candidates[data] = label

    def add_byte_variants(raw_b: bytes, label: str):
        add_cand(raw_b, label)
        add_cand(raw_b.hex().encode("ascii"), label + "_hex")
        h8_b = h8_involution(raw_b)
        add_cand(h8_b, label + "_H8")
        add_cand(h8_b.hex().encode("ascii"), label + "_H8_hex")
        bitrev_b = bytes(rev_bits_byte(b) for b in raw_b)
        add_cand(bitrev_b, label + "_bitrev")
        dec_eb = decode_cp1141(raw_b)
        add_cand(dec_eb.encode("utf-8"), label + "_cp1141")
        dec_eb_h8 = decode_cp1141(h8_b)
        add_cand(dec_eb_h8.encode("utf-8"), label + "_H8_cp1141")

    # =========================================================================
    # TAREA 1: FLUJO BINARIO DUAL 176 = 22x8 Y PARES MOD 7/8
    # =========================================================================
    print("\n=== [1] FLUJO BINARIO {g, e} Y PARES MOD 7/8 ===", flush=True)
    ge_lin_streams = []
    ge_grid_streams = []

    def extract_pair_bits(seq: str, x: str, y: str, tag: str, track_mode: str = ""):
        sub = [ch for ch in seq if ch in (x, y)]
        for x_val, suffix in ((1, f"{x}1_{y}0"), (0, f"{x}0_{y}1")):
            bits = [x_val if ch == x else (1 - x_val) for ch in sub]
            lbl = f"{tag}_{suffix}"
            if track_mode == "lin" and len(bits) == 176:
                ge_lin_streams.append((lbl, bits))
            elif track_mode == "grid" and len(bits) == 176:
                ge_grid_streams.append((lbl, bits))
            if len(bits) >= 8:
                b8_msb = bits_to_bytes_8(bits, lsb_first=False)
                b8_lsb = bits_to_bytes_8(bits, lsb_first=True)
                add_byte_variants(b8_msb, lbl + "_8msb")
                add_byte_variants(b8_lsb, lbl + "_8lsb")
                add_byte_variants(bits_to_bytes_8(bits[::-1], lsb_first=False), lbl + "_rev8msb")
            if len(bits) >= 7:
                offsets = range(min(7, (len(bits) % 7) + 1)) if len(bits) % 7 != 0 else [0]
                for off in offsets:
                    b7_msb = bits_to_bytes_7(bits, offset=off, lsb_first=False)
                    b7_lsb = bits_to_bytes_7(bits, offset=off, lsb_first=True)
                    add_byte_variants(b7_msb, f"{lbl}_7msb_o{off}")
                    add_byte_variants(b7_lsb, f"{lbl}_7lsb_o{off}")

    extract_pair_bits(faed, "g", "e", "faed_lin", track_mode="lin")
    faed_grids = [(6, 95), (95, 6), (10, 57), (57, 10), (15, 38), (38, 15), (19, 30), (30, 19)]
    for R, C in faed_grids:
        for rname, rseq in grid_reorganizations(faed, R, C):
            extract_pair_bits(rseq, "g", "e", rname, track_mode="grid")

    def best_ge_stats(streams):
        b22, b25, bcp = (0, "", b""), (0, "", b""), (0, "", "")
        for lbl, bits in streams:
            for lsb, tag_b in ((False, "msb"), (True, "lsb")):
                vb22 = bits_to_bytes_8(bits, lsb_first=lsb)
                for vname, vb in ((tag_b, vb22), (tag_b + "_H8", h8_involution(vb22))):
                    r = gsmg_oracle.racha_imprimible(vb)
                    if r > b22[0]:
                        b22 = (r, f"{lbl}_{vname}", vb)
                    eb = decode_cp1141(vb).encode("latin1", errors="replace")
                    re_b = gsmg_oracle.racha_imprimible(eb)
                    if re_b > bcp[0]:
                        bcp = (re_b, f"{lbl}_{vname}_cp1141", eb.decode("latin1"))
                vb25 = bits_to_bytes_7(bits, offset=0, lsb_first=lsb)
                for vname, vb in ((tag_b, vb25), (tag_b + "_H8", h8_involution(vb25))):
                    r7 = gsmg_oracle.racha_imprimible(vb)
                    if r7 > b25[0]:
                        b25 = (r7, f"{lbl}_{vname}_7b", vb)
        return b22, b25, bcp

    lin_22, lin_25, lin_cp = best_ge_stats(ge_lin_streams)
    grd_22, grd_25, grd_cp = best_ge_stats(ge_grid_streams)
    best_ge_22 = lin_22 if lin_22[0] >= grd_22[0] else grd_22
    best_ge_25 = lin_25 if lin_25[0] >= grd_25[0] else grd_25
    best_ge_cp = lin_cp if lin_cp[0] >= grd_cp[0] else grd_cp

    print(f"  {len(ge_lin_streams)} flujos lineales, {len(ge_grid_streams)} flujos en rejillas", flush=True)
    print(f"  Lineal 22B max racha={lin_22[0]} ({lin_22[1]}) {lin_22[2]!r}", flush=True)
    print(f"  Lineal cp1141 max racha={lin_cp[0]} ({lin_cp[1]}) {lin_cp[2]!r}", flush=True)
    print(f"  Rejillas 22B max racha={grd_22[0]} ({grd_22[1]}) {grd_22[2]!r}", flush=True)
    print(f"  Rejillas cp1141 max racha={grd_cp[0]} ({grd_cp[1]}) {grd_cp[2]!r}", flush=True)
    print(f"  25B (7-bit) max racha={best_ge_25[0]} ({best_ge_25[1]})", flush=True)

    # Otros pares mod 7/8 en faed y dbbi
    cnt_faed = Counter(faed)
    faed_pairs = []
    chars_f = sorted(cnt_faed.keys())
    for i in range(len(chars_f)):
        for j in range(i + 1, len(chars_f)):
            tot = cnt_faed[chars_f[i]] + cnt_faed[chars_f[j]]
            if (tot % 7 == 0 or tot % 8 == 0) and (chars_f[i], chars_f[j]) != ("e", "g"):
                faed_pairs.append((chars_f[i], chars_f[j], tot))
    for x, y, tot in faed_pairs:
        extract_pair_bits(faed, x, y, f"faed_{x}{y}_{tot}")
        for R, C in faed_grids:
            grid_col = "".join(faed[r * C + c] for c in range(C) for r in range(R))
            extract_pair_bits(grid_col, x, y, f"faed_{R}x{C}_{x}{y}_{tot}")

    cnt_dbbi = Counter(dbbi)
    dbbi_pairs = []
    chars_d = sorted(cnt_dbbi.keys())
    for i in range(len(chars_d)):
        for j in range(i + 1, len(chars_d)):
            tot = cnt_dbbi[chars_d[i]] + cnt_dbbi[chars_d[j]]
            if tot % 7 == 0 or tot % 8 == 0:
                dbbi_pairs.append((chars_d[i], chars_d[j], tot))
    reorg_dbbi = [("dbbi_lin", dbbi)] + grid_reorganizations(dbbi, 7, 13) + grid_reorganizations(dbbi, 13, 7)
    for x, y, tot in dbbi_pairs:
        for rname, rseq in reorg_dbbi:
            extract_pair_bits(rseq, x, y, f"{rname}_{x}{y}_{tot}")

    # Posiciones binarias 1/0 donde aparecen {g,e} en faed[:538] y faed
    for tag_pos, seq_pos in (("faed538_pos_ge", faed[:538]), ("faed570_pos_ge", faed)):
        for one_val in (1, 0):
            bits = [one_val if ch in ("g", "e") else (1 - one_val) for ch in seq_pos]
            for off in range(8):
                add_byte_variants(bits_to_bytes_8(bits[off:], False), f"{tag_pos}_v{one_val}_8m_o{off}")
                add_byte_variants(bits_to_bytes_8(bits[off:], True), f"{tag_pos}_v{one_val}_8l_o{off}")
            for off in range(7):
                add_byte_variants(bits_to_bytes_7(bits, off, False), f"{tag_pos}_v{one_val}_7m_o{off}")
                add_byte_variants(bits_to_bytes_7(bits, off, True), f"{tag_pos}_v{one_val}_7l_o{off}")
            add_cand("".join(str(b) for b in bits).encode("ascii"), f"{tag_pos}_v{one_val}_bitstr")

    carrier_stats = analyze_carrier_394(faed)
    print("\n=== [1d] PORTADORA 394 CHARS ===", flush=True)
    print(f"  IC={carrier_stats['ic_all']:.5f} (unif=0.14286), H={carrier_stats['ent_all']:.4f} bits, "
          f"Chi2_unif={carrier_stats['chi2_unif_all']:.2f}, Chi2_hom={carrier_stats['chi2_hom_pre_vs_tail']:.2f}, "
          f"P_hipergeom={carrier_stats['p_tail32_hypergeom']:.3e}", flush=True)

    carrier_str = "".join(ch for ch in faed if ch not in ("g", "e"))
    map7_alpha = {ch: i for i, ch in enumerate("abcdfhi")}
    val_c = 0
    for ch in carrier_str:
        val_c = val_c * 7 + map7_alpha[ch]
    for etype, eb in bigint_to_bytes(val_c):
        add_byte_variants(eb, f"carrier394_base7_{etype}")
    add_cand(carrier_str.encode("ascii"), "carrier394_ascii")
    add_cand(faed[538:].encode("ascii"), "faed_tail32_ascii")

    # =========================================================================
    # TAREA 2: GRAMATICA PREFIJO/SUFIJO DE 14 SIMBOLOS EN DBBI
    # =========================================================================
    print("\n=== [2] GRAMATICA DE 14 SIMBOLOS EN DBBI ===", flush=True)
    t_rtl = tokenize_dbbi_rtl(dbbi)
    t_ltr_p = tokenize_dbbi_ltr_prefix(dbbi)
    t_ltr_s = tokenize_dbbi_ltr_suffix(dbbi)
    assert len(t_rtl) == 67 and len(set(t_rtl)) == 14

    vic14 = "FUBCDORA.LETHI"
    uniq14 = sorted(set(t_rtl))
    cnt14 = Counter(t_rtl)
    first_app = []
    for tok in t_rtl:
        if tok not in first_app:
            first_app.append(tok)

    def tok_num_10(t):
        return (ord(t) - ord("a") + 1) if len(t) == 1 else (ord(t[0]) - ord("a") + 1) * 10 + (ord(t[1]) - ord("a") + 1)

    def tok_num_sum(t):
        return sum(ord(c) - ord("a") + 1 for c in t)

    orderings = {
        "alpha": uniq14,
        "alpha_rev": uniq14[::-1],
        "appear": first_app,
        "appear_rev": first_app[::-1],
        "freq_desc": [k for k, _ in sorted(cnt14.items(), key=lambda x: (-x[1], uniq14.index(x[0])))],
        "freq_asc": [k for k, _ in sorted(cnt14.items(), key=lambda x: (x[1], uniq14.index(x[0])))],
        "num10_asc": sorted(uniq14, key=lambda t: (tok_num_10(t), t)),
        "num10_desc": sorted(uniq14, key=lambda t: (-tok_num_10(t), t)),
        "numsum_asc": sorted(uniq14, key=lambda t: (tok_num_sum(t), len(t), t)),
    }

    vic_samples = {}
    base14_samples = {}
    for oname, ord_list in orderings.items():
        for vtag, vrow in (("vic14", vic14), ("vic14_rev", vic14[::-1]), ("vic14_low", vic14.lower())):
            mp = {sym: vrow[i] for i, sym in enumerate(ord_list)}
            s_out = "".join(mp[t] for t in t_rtl)
            add_cand(s_out.encode("ascii"), f"dbbi14_{oname}_{vtag}")
            add_cand(s_out.replace(".", "").encode("ascii"), f"dbbi14_{oname}_{vtag}_nodot")
            add_cand(s_out.replace(".", " ").encode("ascii"), f"dbbi14_{oname}_{vtag}_sp")
            if vtag == "vic14" and oname in ("alpha", "appear", "freq_desc", "num10_asc"):
                vic_samples[oname] = s_out

        mp_d = {sym: i for i, sym in enumerate(ord_list)}
        val14 = 0
        for t in t_rtl:
            val14 = val14 * 14 + mp_d[t]
        for etype, eb in bigint_to_bytes(val14):
            add_byte_variants(eb, f"dbbi14_base14_{oname}_{etype}")
            if etype == "big" and oname in ("alpha", "appear", "freq_desc", "num10_asc"):
                base14_samples[oname] = (len(eb), gsmg_oracle.racha_imprimible(eb), eb.hex()[:32])

    for dname, tlist in (("ltr_p", t_ltr_p), ("ltr_s", t_ltr_s)):
        add_cand("".join(tlist).encode("ascii"), f"dbbi_{dname}_join")
        add_cand(" ".join(tlist).encode("ascii"), f"dbbi_{dname}_space")
        u_d = sorted(set(tlist))
        mp_u = {sym: i for i, sym in enumerate(u_d)}
        v_d = 0
        for t in tlist:
            v_d = v_d * len(u_d) + mp_u[t]
        for etype, eb in bigint_to_bytes(v_d):
            add_byte_variants(eb, f"dbbi_{dname}_base{len(u_d)}_{etype}")

    huff_14_a = huffman_codes(cnt14, swap_lr=False)
    huff_14_b = huffman_codes(cnt14, swap_lr=True)
    sf_14_a = shannon_fano_codes(cnt14, swap_lr=False)
    sf_14_b = shannon_fano_codes(cnt14, swap_lr=True)

    for cname, cmap in (
        ("huff14_01", huff_14_a),
        ("huff14_10", huff_14_b),
        ("sf14_01", sf_14_a),
        ("sf14_10", sf_14_b),
    ):
        bstr = "".join(cmap[t] for t in t_rtl)
        bits = [int(c) for c in bstr]
        add_cand(bstr.encode("ascii"), f"dbbi_{cname}_bitstr")
        for off in range(min(8, len(bits))):
            add_byte_variants(bits_to_bytes_8(bits[off:], False), f"dbbi_{cname}_8m_o{off}")
            add_byte_variants(bits_to_bytes_8(bits[off:], True), f"dbbi_{cname}_8l_o{off}")
        for off in range(min(7, len(bits))):
            add_byte_variants(bits_to_bytes_7(bits, off, False), f"dbbi_{cname}_7m_o{off}")
            add_byte_variants(bits_to_bytes_7(bits, off, True), f"dbbi_{cname}_7l_o{off}")

    cnt_dbbi9 = Counter(dbbi)
    cnt_faed9 = Counter(faed)
    trees_decode = {
        "huff_dbbi9_01": huffman_codes(cnt_dbbi9, False),
        "huff_dbbi9_10": huffman_codes(cnt_dbbi9, True),
        "sf_dbbi9_01": shannon_fano_codes(cnt_dbbi9, False),
        "sf_dbbi9_10": shannon_fano_codes(cnt_dbbi9, True),
        "huff_faed9_01": huffman_codes(cnt_faed9, False),
        "sf_faed9_01": shannon_fano_codes(cnt_faed9, False),
        "huff14_01": huff_14_a,
        "huff14_10": huff_14_b,
        "sf14_01": sf_14_a,
        "sf14_10": sf_14_b,
    }
    ge_lin_str0 = "".join("1" if ch == "g" else "0" for ch in faed if ch in ("g", "e"))
    ge_lin_str1 = "".join("0" if ch == "g" else "1" for ch in faed if ch in ("g", "e"))
    abba1_bits0 = "".join("1" if ch == "b" else "0" for ch in blk.get("abba1", ""))
    abba1_bits1 = "".join("0" if ch == "b" else "1" for ch in blk.get("abba1", ""))
    for tname, tcode in trees_decode.items():
        for bname, bs in (("ge_g1", ge_lin_str0), ("ge_e1", ge_lin_str1), ("abba1_b1", abba1_bits0), ("abba1_a1", abba1_bits1)):
            if not bs:
                continue
            syms, _ = decode_prefix_free(bs, tcode)
            add_cand("".join(syms).encode("ascii"), f"dec_{tname}_{bname}")

    tail32 = faed[538:570]
    tail_tok_rtl = tokenize_dbbi_rtl(tail32)
    tail_nums = [ord(c) - ord("a") + 1 for c in tail32]
    dbbi_nums = [ord(c) - ord("a") + 1 for c in dbbi]
    add_cand("".join(chr(ord("a") + ((dbbi_nums[i] + tail_nums[i % 32] - 2) % 9)) for i in range(91)).encode("ascii"), "cruce_plus_mod9")
    add_cand("".join(chr(ord("a") + ((dbbi_nums[i] - tail_nums[i % 32]) % 9)) for i in range(91)).encode("ascii"), "cruce_minus_mod9")
    add_cand((dbbi + tail32).encode("ascii"), "cruce_dbbi_tail32")
    add_cand((tail32 + dbbi).encode("ascii"), "cruce_tail32_dbbi")
    for oname, ord_list in orderings.items():
        mp = {sym: vic14[i] for i, sym in enumerate(ord_list)}
        add_cand("".join(mp[t] for t in tail_tok_rtl if t in mp).encode("ascii"), f"tail32_vic14_{oname}")

    print("  Base-14 BigInt muestras:", base14_samples, flush=True)
    print("  VIC14 muestras:", {k: v[:28] for k, v in vic_samples.items()}, flush=True)
    print(f"  Cruce tail32 RTL: {len(tail_tok_rtl)} tokens, {len(set(tail_tok_rtl))} unicos {sorted(set(tail_tok_rtl))}, subconjunto14={set(tail_tok_rtl).issubset(set(t_rtl))}", flush=True)

    # =========================================================================
    # TAREA 3: EVALUACION EN GSMG_ORACLE (PARALELO) + 500 BARAJADOS NULOS
    # =========================================================================
    passphrases = []
    seen_pw = set()
    for raw_b, lbl in candidates.items():
        if raw_b not in seen_pw:
            seen_pw.add(raw_b)
            passphrases.append((raw_b, lbl + "[raw]"))
        h_pw = hashlib.sha256(raw_b).hexdigest().encode("ascii")
        if h_pw not in seen_pw:
            seen_pw.add(h_pw)
            passphrases.append((h_pw, lbl + "[hex_sha256]"))

    print(f"\n=== [3] EVALUANDO {len(candidates)} CANDIDATOS ({len(passphrases)} PASSPHRASES) ===", flush=True)

    secp_hits = []
    seen_k32 = set()
    for raw_b, lbl in candidates.items():
        if len(raw_b) == 32:
            if raw_b not in seen_k32:
                seen_k32.add(raw_b)
                ok, w = gsmg_oracle.check_secp256k1_privkey(raw_b)
                if ok:
                    secp_hits.append((lbl, w))
        elif len(raw_b) > 32:
            for off in (0, len(raw_b) - 32):
                chunk = raw_b[off : off + 32]
                if chunk not in seen_k32:
                    seen_k32.add(chunk)
                    ok, w = gsmg_oracle.check_secp256k1_privkey(chunk)
                    if ok:
                        secp_hits.append((f"{lbl}_off{off}", w))
        else:
            pad_b = raw_b.rjust(32, b"\x00")
            if pad_b not in seen_k32:
                seen_k32.add(pad_b)
                ok, w = gsmg_oracle.check_secp256k1_privkey(pad_b)
                if ok:
                    secp_hits.append((lbl + "_pad32", w))
        dig = hashlib.sha256(raw_b).digest()
        if dig not in seen_k32:
            seen_k32.add(dig)
            ok_d, w_d = gsmg_oracle.check_secp256k1_privkey(dig)
            if ok_d:
                secp_hits.append((lbl + "_sha256_raw", w_d))
    print(f"  secp256k1 directo ({len(seen_k32)} llaves): {len(secp_hits)} hits ({time.time() - t0:.1f}s)", flush=True)

    n_workers = min(8, os.cpu_count() or 4)
    chunk_size = max(1, (len(passphrases) + n_workers * 4 - 1) // (n_workers * 4))
    chunks = [passphrases[i : i + chunk_size] for i in range(0, len(passphrases), chunk_size)]

    oracle_hits = []
    max_racha_aes_real = 0
    max_racha_aes_info = ""
    total_aes_evals = 0

    t_aes = time.time()
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker, initargs=(targets,)) as ex:
        for h_list, mr, mi, ev in ex.map(_eval_chunk, chunks):
            oracle_hits.extend(h_list)
            total_aes_evals += ev
            if mr > max_racha_aes_real:
                max_racha_aes_real = mr
                max_racha_aes_info = mi

    print(f"  AES evals: {total_aes_evals} en {time.time() - t_aes:.1f}s ({n_workers} workers)", flush=True)
    print(f"  Hits oraculo AES: {len(oracle_hits)} | Hits secp256k1: {len(secp_hits)}", flush=True)
    print(f"  Max racha ASCII en AES real: {max_racha_aes_real} ({max_racha_aes_info})", flush=True)
    for h in oracle_hits[:10]:
        print("   HIT:", h, flush=True)

    # 500 barajados nulos
    rng = random.Random(20261125)
    ge_base_bits = [1 if ch == "g" else 0 for ch in faed if ch in ("g", "e")]
    null_racha_22 = []
    null_racha_25 = []
    null_passphrases = []

    for i in range(500):
        shuf_bits = ge_base_bits[:]
        rng.shuffle(shuf_bits)
        b22_m = bits_to_bytes_8(shuf_bits, False)
        b22_l = bits_to_bytes_8(shuf_bits, True)
        r22 = max(
            gsmg_oracle.racha_imprimible(b22_m),
            gsmg_oracle.racha_imprimible(b22_l),
            gsmg_oracle.racha_imprimible(h8_involution(b22_m)),
            gsmg_oracle.racha_imprimible(h8_involution(b22_l)),
        )
        null_racha_22.append(r22)
        b25_m = bits_to_bytes_7(shuf_bits, 0, False)
        b25_l = bits_to_bytes_7(shuf_bits, 0, True)
        null_racha_25.append(max(gsmg_oracle.racha_imprimible(b25_m), gsmg_oracle.racha_imprimible(b25_l)))
        null_passphrases.append((b22_m, f"null_{i}_raw"))
        null_passphrases.append((hashlib.sha256(b22_m).hexdigest().encode("ascii"), f"null_{i}_hex"))

    null_chunks = [null_passphrases[i : i + 2] for i in range(0, len(null_passphrases), 2)]
    null_racha_aes = []
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker, initargs=(targets,)) as ex:
        for _, mr, _, _ in ex.map(_eval_chunk, null_chunks):
            null_racha_aes.append(mr)

    def summarize_null(obs, dist):
        mean_v = sum(dist) / len(dist)
        sd_v = math.sqrt(sum((x - mean_v) ** 2 for x in dist) / len(dist))
        p_ge = sum(1 for x in dist if x >= obs) / len(dist)
        return mean_v, sd_v, max(dist), p_ge

    m22, sd22, mx22, p22 = summarize_null(best_ge_22[0], null_racha_22)
    m25, sd25, mx25, p25 = summarize_null(best_ge_25[0], null_racha_25)
    maes, sdaes, mxaes, paes = summarize_null(max_racha_aes_real, null_racha_aes)

    print("\n=== [4] 500 BARAJADOS NULOS ===", flush=True)
    print(f"  22B {{g,e}} (8-bit): obs={best_ge_22[0]} vs null={m22:.2f}+-{sd22:.2f} max={mx22} p={p22:.3f}", flush=True)
    print(f"  25B {{g,e}} (7-bit): obs={best_ge_25[0]} vs null={m25:.2f}+-{sd25:.2f} max={mx25} p={p25:.3f}", flush=True)
    print(f"  AES racha ASCII   : obs={max_racha_aes_real} vs null={maes:.2f}+-{sdaes:.2f} max={mxaes} p={paes:.3f}", flush=True)
    print(f"Tiempo total: {time.time() - t0:.2f}s", flush=True)


if __name__ == "__main__":
    main()
