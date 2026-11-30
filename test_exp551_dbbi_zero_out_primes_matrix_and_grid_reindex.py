"""
EXP 551: Combine official Telegram hints ("Prime numbers required; some characters
must be zeroed out", "if you know how the ARRAY IS INDEXED ofc") on dbbi (91):
- 28 grid readings (7x13 and 13x7: row, col, bous, spiral CW/CCW, diag, + rev)
- Zero-out masks: prime indices (0-based/1-based), composite indices, Genesis 14x14
  matrix bits (first 91, spiral 91), prime-digit letters {b,c,e,g}, non-prime {a,d,f,h,i},
  single letters {a..i}, and (prime_index & letter=='b').
- Digit mappings: a..i -> 1..9, 0..8, 9..1, 8..0.
- Positive control: 37-byte ASCII -> Base-10 -> mask '0's with 'b' at prime indices
  -> zero-out prime indices -> must recover 100% of control ASCII!
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle


GENESIS_14X14 = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1],
]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True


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
    out = {}
    for k, v in readings.items():
        out[k] = v
        out[k + "_rev"] = v[::-1]
    return out


def main():
    raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    dbbi = raw[:91]

    # Positive control: 37-byte ASCII -> Base-10 -> zero out prime positions
    ctrl_pt = b"zero_out_prime_positions_ctrl_551_ok!"
    ctrl_dec = str(int.from_bytes(ctrl_pt, "big"))
    ctrl_list = [ch if ch != "0" else "1" for ch in ctrl_dec]
    for i in range(len(ctrl_list)):
        if is_prime(i + 1):
            ctrl_list[i] = "0"
    ctrl_val = int("".join(ctrl_list), 10)
    ctrl_pt_masked = ctrl_val.to_bytes((ctrl_val.bit_length() + 7) // 8, "big")
    masked_in = "".join("b" if ch == "0" else chr(ord("a") + int(ch) - 1) for ch in ctrl_list)
    rec_digits = "".join("0" if is_prime(i + 1) else str(ord(ch) - ord("a") + 1) for i, ch in enumerate(masked_in))
    rec_val = int(rec_digits, 10)
    rec_bytes = rec_val.to_bytes((rec_val.bit_length() + 7) // 8, "big")
    assert rec_bytes == ctrl_pt_masked
    print(f"[CTRL PASS] Zero-out prime-index recovery verified ({len(rec_bytes)} bytes)")

    primes_0 = {i for i in range(91) if is_prime(i)}
    primes_1 = {i for i in range(91) if is_prime(i + 1)}
    gen_row_bits = [bit for row in GENESIS_14X14 for bit in row][:91]
    gen_ccw_bits = [GENESIS_14X14[r][c] for r, c in spiral_indices(14, 14, False)][:91]

    zero_masks = {
        "prime_0": lambda i, c: i in primes_0,
        "prime_1": lambda i, c: i in primes_1,
        "comp_1": lambda i, c: (i + 1) > 1 and i not in primes_1,
        "gen_row_1": lambda i, c: gen_row_bits[i] == 1,
        "gen_row_0": lambda i, c: gen_row_bits[i] == 0,
        "gen_ccw_1": lambda i, c: gen_ccw_bits[i] == 1,
        "gen_ccw_0": lambda i, c: gen_ccw_bits[i] == 0,
        "prime_1_and_b": lambda i, c: (i in primes_1) and (c == "b"),
        "prime_digits_bceg": lambda i, c: c in "bceg",
        "nonprime_digits": lambda i, c: c in "adfhi",
    }
    for ch in "abcdefghi":
        zero_masks[f"char_{ch}"] = (lambda target: (lambda i, c: c == target))(ch)

    digit_maps = {
        "1_to_9": {chr(ord("a") + k): str(k + 1) for k in range(9)},
        "9_to_1": {chr(ord("a") + k): str(9 - k) for k in range(9)},
        "0_to_8": {chr(ord("a") + k): str(k) for k in range(9)},
        "8_to_0": {chr(ord("a") + k): str(8 - k) for k in range(9)},
    }

    readings = {}
    readings.update(gen_grid_readings(dbbi, 7, 13))
    readings.update(gen_grid_readings(dbbi, 13, 7))

    tested = 0
    hits = []
    for rname, s in readings.items():
        for mname, mfn in zero_masks.items():
            for dname, dmap in digit_maps.items():
                digits = "".join("0" if mfn(i, ch) else dmap[ch] for i, ch in enumerate(s))
                val = int(digits, 10)
                if val == 0:
                    continue
                b = val.to_bytes((val.bit_length() + 7) // 8, "big")
                for label, data in [(f"{rname}|{mname}|{dname}", b), (f"{rname}|{mname}|{dname}|rev", b[::-1])]:
                    tested += 1
                    r = gsmg_oracle.racha_imprimible(data)
                    if r >= 16:
                        hits.append((r, label, data))
                    if len(data) >= 32:
                        for off in range(len(data) - 31):
                            ok, w = gsmg_oracle.check_secp256k1_privkey(data[off : off + 32])
                            if ok:
                                hits.append((999, f"SECP256K1_{w}|{label}", data))

    print(f"Total zero-out + grid + digit-map evaluations: {tested} | Hits (racha>=16 or SECP256K1): {len(hits)}")
    for h in hits[:10]:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
