"""
EXP 550:
1. Test 7x13 and 13x7 geometric readings of dbbi (row, col, boustrophedon, spiral,
   diagonal, matrixsumlist col-perm, reverses) with a..i=1..9 (Base-10) and a..i=0..8 (Base-9).
2. Check decoded bytes for:
   - Printable ASCII (>= 75% or racha >= 16)
   - XOR with known GSMG keys and their SHA-256 digests
   - secp256k1 prize wallet match on any 32-byte window
3. Positive control: 36-byte ASCII phrase XORed with SHA256('matrixsumlist') encoded in Base-9
   must be recovered with 100% match.
"""

import os
import sys
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle


def spiral_indices(R: int, C: int, cw: bool = True) -> list:
    grid = [[False] * C for _ in range(R)]
    res = []
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)] if cw else [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    for _ in range(R * C):
        res.append((r, c))
        grid[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if 0 <= nr < R and 0 <= nc < C and not grid[nr][nc]:
            r, c = nr, nc
        else:
            d = (d + 1) % 4
            r, c = r + dirs[d][0], c + dirs[d][1]
    return res


def gen_grid_readings(s: str, R: int, C: int) -> dict:
    g = [s[r * C : (r + 1) * C] for r in range(R)]
    readings = {}
    readings[f"{R}x{C}_row"] = s
    readings[f"{R}x{C}_col"] = "".join(g[r][c] for c in range(C) for r in range(R))
    readings[f"{R}x{C}_row_bous"] = "".join(g[r] if r % 2 == 0 else g[r][::-1] for r in range(R))
    readings[f"{R}x{C}_col_bous"] = "".join(
        "".join(g[r][c] for r in (range(R) if c % 2 == 0 else range(R - 1, -1, -1)))
        for c in range(C)
    )
    readings[f"{R}x{C}_spiral_cw"] = "".join(g[r][c] for r, c in spiral_indices(R, C, True))
    readings[f"{R}x{C}_spiral_ccw"] = "".join(g[r][c] for r, c in spiral_indices(R, C, False))
    diag = []
    for k in range(R + C - 1):
        for r in range(R):
            c = k - r
            if 0 <= c < C:
                diag.append(g[r][c])
    readings[f"{R}x{C}_diag"] = "".join(diag)

    # Add reverses
    out = {}
    for k, v in readings.items():
        out[k] = v
        out[k + "_rev"] = v[::-1]
    return out


def int_to_bytes_be(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    return n.to_bytes((n.bit_length() + 7) // 8, "big")


def check_bytes(label: str, data: bytes, xor_pads: dict, hits: list):
    r = gsmg_oracle.racha_imprimible(data)
    if r >= 16:
        hits.append((label, "RAW_ASCII", r, data))
    if len(data) >= 32:
        for off in range(len(data) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(data[off : off + 32])
            if ok:
                hits.append((label, f"SECP256K1_{w}", off, data))
    for kname, pad in xor_pads.items():
        x = bytes(b ^ pad[i % len(pad)] for i, b in enumerate(data))
        rx = gsmg_oracle.racha_imprimible(x)
        if rx >= 16:
            hits.append((label, f"XOR_{kname}", rx, x))
        if len(x) >= 32:
            for off in range(len(x) - 31):
                ok, w = gsmg_oracle.check_secp256k1_privkey(x[off : off + 32])
                if ok:
                    hits.append((label, f"XOR_{kname}_SECP256K1_{w}", off, x))


def main():
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]

    key_strings = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "enter",
        "anstoo",
        "yellowblueprimes",
        "thematrixhasyou",
        "causality",
        "hashthetext",
        "ciaobellao",
        "479484",
        "ourfirsthintisyourlastcommand",
    ]
    xor_pads = {}
    for ks in key_strings:
        kb = ks.encode("ascii")
        xor_pads[ks] = kb
        xor_pads[f"sha256({ks})"] = hashlib.sha256(kb).digest()

    # Positive control: 32-byte phrase XORed with sha256('matrixsumlist') -> Base-9 (a..i)
    ctrl_pt = b"positive_control_dbbi_xor_sha256"
    pad = xor_pads["sha256(matrixsumlist)"]
    ctrl_xor = bytes(b ^ pad[i % len(pad)] for i, b in enumerate(ctrl_pt))
    n_ctrl = int.from_bytes(ctrl_xor, "big")
    digits = []
    tmp = n_ctrl
    while tmp:
        digits.append(chr(ord("a") + (tmp % 9)))
        tmp //= 9
    ctrl_b9_str = "".join(reversed(digits))
    ctrl_val = int("".join(str(ord(c) - ord("a")) for c in ctrl_b9_str), 9)
    ctrl_hits = []
    check_bytes("CTRL", int_to_bytes_be(ctrl_val), xor_pads, ctrl_hits)
    assert any(h[1] == "XOR_sha256(matrixsumlist)" and h[3] == ctrl_pt for h in ctrl_hits), f"Control failed: {ctrl_hits}"
    print(f"[CTRL PASS] Recovered 32-byte XOR+Base9 positive control: {ctrl_pt}")

    readings = {}
    readings.update(gen_grid_readings(dbbi, 7, 13))
    readings.update(gen_grid_readings(dbbi, 13, 7))

    hits = []
    tested = 0
    for rname, s in readings.items():
        # Base-9 (a=0..8) and Base-10 (a=1..9, a=0..8)
        v_b9 = int("".join(str(ord(c) - ord("a")) for c in s), 9)
        v_b10_1 = int("".join(str(ord(c) - ord("a") + 1) for c in s), 10)
        v_b10_0 = int("".join(str(ord(c) - ord("a")) for c in s), 10)
        for bname, val in [("b9", v_b9), ("b10_1", v_b10_1), ("b10_0", v_b10_0)]:
            data = int_to_bytes_be(val)
            check_bytes(f"{rname}_{bname}", data, xor_pads, hits)
            check_bytes(f"{rname}_{bname}_revbytes", data[::-1], xor_pads, hits)
            tested += 2

    print(f"Grid readings tested: {len(readings)} | Byte streams evaluated against {len(xor_pads)} XOR pads + SECP256K1: {tested}")
    print(f"Hits (racha>=16 or SECP256K1): {len(hits)}")
    for h in hits[:10]:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
