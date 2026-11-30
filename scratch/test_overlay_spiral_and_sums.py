import base64
import hashlib
import json
import sys
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle

B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
abba1 = B["abba1"]

GENESIS = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1],
]

def get_ccw_spiral(n=14):
    res = []
    top, bot, left, right = 0, n-1, 0, n-1
    while left <= right and top <= bot:
        for r in range(top, bot+1): res.append((r, left))
        left += 1
        for c in range(left, right+1): res.append((bot, c))
        bot -= 1
        if left <= right:
            for r in range(bot, top-1, -1): res.append((r, right))
            right -= 1
        if top <= bot:
            for c in range(right, left-1, -1): res.append((top, c))
            top += 1
    return res

SPIRAL_CCW = get_ccw_spiral(14)
# Build all 8 spiral orientations (4 rotations x CCW/CW)
def rot_coords(coords, k, n=14):
    res = coords
    for _ in range(k):
        res = [(c, n - 1 - r) for r, c in res]
    return res

ALL_SPIRALS = []
for k in range(4):
    s_ccw = rot_coords(SPIRAL_CCW, k)
    s_cw = [(c, r) for r, c in s_ccw]
    ALL_SPIRALS.append((f"CCW_r{k*90}", s_ccw))
    ALL_SPIRALS.append((f"CW_r{k*90}", s_cw))

def bits_to_bytes(bits):
    n = (len(bits) // 8) * 8
    out = bytearray()
    for i in range(0, n, 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)

def matrix_sum_list(g):
    rs = [sum(row) for row in g]
    cs = [sum(g[r][c] for r in range(len(g))) for c in range(len(g[0]))]
    return "".join(str(x) for x in rs + cs), "".join(str(x) for x in rs), "".join(str(x) for x in cs)

# POSITIVE CONTROLS!
ctrl_bits = [GENESIS[r][c] for r, c in SPIRAL_CCW[:192]]
ctrl_url = bits_to_bytes(ctrl_bits)
ctrl_msl, _, _ = matrix_sum_list(GENESIS)
print(f"[CONTROL POSITIVO 1] Espiral CCW de Génesis -> {ctrl_url!r}")
print(f"[CONTROL POSITIVO 2] matrixsumlist de Génesis -> {ctrl_msl}")
assert ctrl_url == b"gsmg.io/theseedisplanted"
assert ctrl_msl == "6108766549978798108108736759668"
print("[PASS] Ambos lectores reproducen Fase 0 al 100%!\n")

def rot90(g): return [[g[13-r][c] for r in range(14)] for c in range(14)]
def flip_h(g): return [row[::-1] for row in g]
def flip_v(g): return g[::-1]
def transp(g): return [[g[r][c] for r in range(14)] for c in range(14)]
def inv_g(g):  return [[1 - g[r][c] for c in range(14)] for r in range(14)]
def xor_g(a, b): return [[a[r][c] ^ b[r][c] for c in range(14)] for r in range(14)]
def and_g(a, b): return [[a[r][c] & b[r][c] for c in range(14)] for r in range(14)]
def or_g(a, b):  return [[a[r][c] | b[r][c] for c in range(14)] for r in range(14)]

def str_to_14x14(s, fn, spiral=False):
    bits = [fn(ch) for ch in s]
    while len(bits) < 196: bits.append(0)
    g = [[0]*14 for _ in range(14)]
    if spiral:
        for i, (r, c) in enumerate(SPIRAL_CCW): g[r][c] = bits[i]
    else:
        for i in range(196): g[i//14][i%14] = bits[i]
    return g

# Build all overlaid 14x14 grids
G = GENESIS
G90 = rot90(G); G180 = rot90(G90); G270 = rot90(G180)
GFH = flip_h(G); GFV = flip_v(G); GTR = transp(G)
GSH_R7 = G[7:] + G[:7]
GSH_C7 = [row[7:] + row[:7] for row in G]

grids = {}
for name, other in [
    ("G90", G90), ("G180", G180), ("G270", G270),
    ("FlipH", GFH), ("FlipV", GFV), ("Transp", GTR),
    ("ShiftR7", GSH_R7), ("ShiftC7", GSH_C7),
]:
    grids[f"G_XOR_{name}"] = xor_g(G, other)
    grids[f"G_AND_{name}"] = and_g(G, other)
    grids[f"G_OR_{name}"]  = or_g(G, other)
    grids[f"G_XNOR_{name}"] = inv_g(xor_g(G, other))

bin_fns = {
    "ge_e": lambda c: 1 if c >= 'e' else 0,
    "ge_f": lambda c: 1 if c >= 'f' else 0,
    "odd":  lambda c: (ord(c) - ord('a') + 1) % 2,
    "only_g": lambda c: 1 if c == 'g' else 0,
    "only_gi": lambda c: 1 if c in "gi" else 0,
    "only_b": lambda c: 1 if c == 'b' else 0,
    "only_be": lambda c: 1 if c in "be" else 0,
    "primes": lambda c: 1 if c in "bceg" else 0,
}

sources = {
    "dbbi+abba1": dbbi + abba1 + "a",
    "abba1+dbbi": abba1 + dbbi + "a",
    "faed0": faed[0:196],
    "faed1": faed[196:392],
    "faed2": faed[374:570],
}
for sname, s196 in sources.items():
    for fname, fn in bin_fns.items():
        for sp in (False, True):
            M = str_to_14x14(s196, fn, spiral=sp)
            grids[f"{sname}_{fname}_sp{int(sp)}"] = M
            grids[f"G_XOR_{sname}_{fname}_sp{int(sp)}"] = xor_g(G, M)
            grids[f"G_AND_{sname}_{fname}_sp{int(sp)}"] = and_g(G, M)

# Also 3-layer XOR of faed
for fname, fn in bin_fns.items():
    L0 = str_to_14x14(faed[0:196], fn, False)
    L1 = str_to_14x14(faed[196:392], fn, False)
    L2 = str_to_14x14(faed[374:570], fn, False)
    L012 = xor_g(xor_g(L0, L1), L2)
    grids[f"faed_L012_{fname}"] = L012
    grids[f"G_XOR_faed_L012_{fname}"] = xor_g(G, L012)

print(f"Total matrices 14x14 interpuestas generadas: {len(grids)}")

# 1. Read EVERY grid via all 8 spirals (+ reversed + inverted + H8 bitrev) looking for readable ASCII / URLs!
def h8_inv(bs):
    return bytes(int(f"{b:08b}"[::-1], 2) for b in bs)[::-1]

def score_ascii(bs):
    pr = sum(1 for b in bs if 32 <= b <= 126) / len(bs)
    alnum = sum(1 for b in bs if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b in (46, 47, 32)) / len(bs)
    # longest printable run
    best = cur = 0
    for b in bs:
        if 32 <= b <= 126:
            cur += 1
            if cur > best: best = cur
        else:
            cur = 0
    return pr, alnum, best

ascii_hits = []
msl_cands = set()

for gname, gr in grids.items():
    # Collect new matrixsumlist candidates
    msl_full, msl_r, msl_c = matrix_sum_list(gr)
    msl_cands.add(msl_full)
    msl_cands.add(msl_r)
    msl_cands.add(msl_c)
    msl_cands.add(msl_c + msl_r)
    # Also check all 8 spirals (both normal bits and inverted bits, both raw and H8-reversed)
    for spname, coords in ALL_SPIRALS:
        bits = [gr[r][c] for r, c in coords[:192]]
        for inv_flag, b_arr in [(False, bits), (True, [1-x for x in bits])]:
            bs = bits_to_bytes(b_arr)
            for tname, tbs in [("raw", bs), ("H8", h8_inv(bs)), ("rev", bs[::-1])]:
                pr, alnum, run = score_ascii(tbs)
                if pr >= 0.75 or run >= 10 or b"gsmg" in tbs.lower() or b"http" in tbs.lower() or b"yin" in tbs.lower():
                    ascii_hits.append((pr, run, alnum, gname, spname, inv_flag, tname, tbs))

ascii_hits.sort(reverse=True)
print(f"\n=== 1. LECTURA ESPIRAL (8 ORIENTACIONES × INV × H8) DE {len(grids)} MATRICES ===")
print(f"Candidatos con >=75% ASCII o racha >=10: {len(ascii_hits)}")
for pr, run, alnum, gname, spname, invf, tn, tbs in ascii_hits[:15]:
    print(f"  pr={pr:.2f} run={run:2d} alnum={alnum:.2f} | {gname} [{spname} inv={invf} {tn}] -> {tbs!r}")

# 2. Test ALL generated matrixsumlist values (+ combined with 479484/ciaobellao) against the 3 real AES blobs!
BLOBS = {
    "p32_trailing": base64.b64decode("".join((BASE / "ct_p32_trailing.txt").read_text().split())),
    "salph_inner":  base64.b64decode("".join((BASE / "ct_salphaseion.txt").read_text().split())),
    "cosmic":       base64.b64decode("".join((BASE / "ct_cosmic.txt").read_text().split())),
}
pws = set()
for m in msl_cands:
    b = m.encode("ascii")
    pws.add(b)
    pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    # Also test as raw 196-bit grid hex? Add below!
for gname, gr in grids.items():
    bs = bits_to_bytes([gr[r][c] for r, c in SPIRAL_CCW[:192]])
    pws.add(bs)
    pws.add(bs.hex().encode("ascii"))
    pws.add(hashlib.sha256(bs).hexdigest().encode("ascii"))
    pws.add(hashlib.sha256(bs.hex().encode("ascii")).hexdigest().encode("ascii"))

print(f"\n=== 2. BARRIDO AES DE NUEVAS MATRIXSUMLIST Y BYTES ESPIRALES ({len(pws):,} passphrases) ===")
MAGIC_PREFIXES = (b"\x89PNG", b"GIF8", b"\xff\xd8\xff", b"PK\x03\x04", b"\x1f\x8b", b"<svg", b"Salted__")
ops = 0
aes_hits = []
for bname, ct_raw in BLOBS.items():
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    for pw in pws:
        for md in ("sha256", "md5"):
            ops += 1
            k, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
            pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv)
            res = gsmg_oracle.evaluate_plaintext(pt_nopad)
            if res:
                aes_hits.append((bname, md, pw[:60], res["tipo"], res.get("pt", b"")[:60]))
            else:
                pt_u = gsmg_oracle.unpad_pkcs7(pt_nopad)
                if pt_u and any(pt_u.startswith(mp) for mp in MAGIC_PREFIXES):
                    aes_hits.append((bname, md, pw[:60], "MAGIC_IMG", pt_u[:40]))

print(f"Total ops AES: {ops:,} | HITS: {len(aes_hits)}")
for h in aes_hits:
    print("  >>> HIT:", h)
