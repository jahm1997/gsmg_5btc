import base64
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle

B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DIAG14 = "FUBCDORA.LETHI"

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

# Phase 2 Chess FENs (BEFORE and AFTER Buddhist move Rc6)
FEN_BEFORE = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"
FEN_AFTER  = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"

def parse_fen(fen):
    board = []
    for row_s in fen.split("/"):
        row = []
        for ch in row_s:
            if ch.isdigit():
                row.extend(["."] * int(ch))
            else:
                row.append(ch)
        assert len(row) == 8
        board.append(row)
    assert len(board) == 8
    return board

B_BEF = parse_fen(FEN_BEFORE)
B_AFT = parse_fen(FEN_AFTER)

# Build Unified 14x14 letter grid: upper triangle M91, diag FUBCDORA.LETHI, lower triangle dbbi
U14 = [["."]*14 for _ in range(14)]
for i in range(14): U14[i][i] = DIAG14[i]
idx = 0
for r in range(14):
    for c in range(r+1, 14):
        U14[r][c] = M91[idx]; idx += 1
idx = 0
for c in range(13):
    for r in range(c+1, 14):
        U14[r][c] = dbbi[idx]; idx += 1

# Also build Beaufort s0 14x14 upper triangle + symmetric lower triangle
s0 = "".join(chr(ord('A') + ((ord(dbbi[i]) - ord('a')) - (ord(M91[i]) - ord('A'))) % 26) for i in range(91))
S14 = [["."]*14 for _ in range(14)]
for i in range(14): S14[i][i] = DIAG14[i]
idx = 0
for r in range(14):
    for c in range(r+1, 14):
        S14[r][c] = s0[idx]
        S14[c][r] = s0[idx]
        idx += 1

# 1. Slide Phase-2 8x8 chess board over ALL 49 placements (dr=0..6, dc=0..6) on:
#    - GENESIS 14x14 (binary) -> read 64-bit XOR as 8 ASCII bytes, and read spiral of masked GENESIS!
#    - U14 (M91/VIC/dbbi) -> extract 20 letters under pieces (all, white, black) and check for English words!
print("=== 1. AJEDREZ 8x8 DE FASE 2 DESLIZADO SOBRE GÉNESIS 14x14 (49 POSICIONES) ===")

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

SPIRAL14 = get_ccw_spiral(14)

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, (len(bits)//8)*8, 8):
        v = 0
        for b in bits[i:i+8]: v = (v << 1) | b
        out.append(v)
    return bytes(out)

def is_nice_ascii(bs):
    return sum(1 for b in bs if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b in (32, 46, 47)) / len(bs)

ascii_8b_hits = []
spiral_hits = []
aes_cands = set()

for fname, cb in [("BEFORE", B_BEF), ("AFTER_Rc6", B_AFT)]:
    for mode_name, pred in [
        ("ALL_PIECES", lambda ch: ch != "."),
        ("WHITE_ONLY", lambda ch: ch.isupper()),
        ("BLACK_ONLY", lambda ch: ch.islower()),
        ("CHECKER_8x8", None),
    ]:
        for dr in range(7):
            for dc in range(7):
                # Build 8x8 binary mask
                mask8 = []
                for r in range(8):
                    row = []
                    for c in range(8):
                        if pred is None:
                            row.append((r + c) % 2)
                        else:
                            row.append(1 if pred(cb[r][c]) else 0)
                    mask8.append(row)

                # A) 64-bit sub-grid XOR/AND -> 8 bytes ASCII
                bits_xor = [GENESIS[dr+r][dc+c] ^ mask8[r][c] for r in range(8) for c in range(8)]
                bs8 = bits_to_bytes(bits_xor)
                for lbl, btest in [("raw", bs8), ("inv", bytes(x^255 for x in bs8)), ("rev", bs8[::-1])]:
                    sc = is_nice_ascii(btest)
                    if sc >= 0.875:  # >= 7 of 8 clean alnum ASCII chars!
                        ascii_8b_hits.append((sc, f"{fname}|{mode_name}|({dr},{dc})|{lbl}", btest))

                # B) Apply 8x8 mask onto 14x14 GENESIS (XOR, ZERO-OUT pieces, KEEP-ONLY pieces) and read CCW spiral!
                for op in ("XOR", "ZERO_OUT"):
                    Gmod = [row[:] for row in GENESIS]
                    for r in range(8):
                        for c in range(8):
                            if mask8[r][c]:
                                if op == "XOR":
                                    Gmod[dr+r][dc+c] ^= 1
                                else:
                                    Gmod[dr+r][dc+c] = 0
                    # Check spiral ASCII (remember: untouched outer cells still spell part of gsmg.io/theseedisplanted!)
                    sp_bs = bits_to_bytes([Gmod[r][c] for r, c in SPIRAL14[:192]])
                    if sp_bs != b"gsmg.io/theseedisplanted":
                        pr = sum(1 for b in sp_bs if 32 <= b <= 126) / 24
                        if pr >= 0.90:
                            spiral_hits.append((pr, f"{fname}|{mode_name}|({dr},{dc})|{op}", sp_bs))
                        # Add modified matrixsumlist for key placements: center (3,3), corner (0,0), (6,6), and FEFEFE-aligned!
                        if (dr, dc) in ((0,0), (3,3), (6,6), (3,0), (0,3)):
                            rs = [sum(row) for row in Gmod]
                            cs = [sum(Gmod[rr][cc] for rr in range(14)) for cc in range(14)]
                            aes_cands.add("".join(str(x) for x in rs + cs))

                # C) Extract letters from U14 and S14 under chess pieces at key alignments (0,0), (3,3), (6,6)
                if pred is not None and (dr, dc) in ((0,0), (3,3), (6,6)):
                    u_chars = "".join(U14[dr+r][dc+c] for r in range(8) for c in range(8) if pred(cb[r][c]))
                    s_chars = "".join(S14[dr+r][dc+c] for r in range(8) for c in range(8) if pred(cb[r][c]))
                    aes_cands.add(u_chars)
                    aes_cands.add(u_chars.lower())
                    aes_cands.add(s_chars)
                    aes_cands.add(s_chars.lower())

print(f"8-byte ASCII hits (>=7/8 alnum): {len(ascii_8b_hits)}")
for sc, lbl, btest in sorted(ascii_8b_hits, reverse=True)[:10]:
    print(f"  sc={sc:.3f} | {lbl} -> {btest!r}")

print(f"\nEspiral CCW tras superponer ajedrez 8x8 (>=90% ASCII imprimible): {len(spiral_hits)}")
for pr, lbl, sp_bs in sorted(spiral_hits, reverse=True)[:15]:
    print(f"  pr={pr:.2f} | {lbl} -> {sp_bs!r}")

# 2. Check specifically the letters under pieces at CENTER (3,3) and (0,0) on U14 & S14, plus Knight's moves from #FEFEFE (7,4)!
print("\n=== 2. LETRAS BAJO LAS PIEZAS DE AJEDREZ (FASE 2) EN TABLERO UNIFICADO U14 Y S14 ===")
for dr, dc in [(3,3), (0,0), (6,6)]:
    for fname, cb in [("AFTER_Rc6", B_AFT)]:
        all_u = "".join(U14[dr+r][dc+c] for r in range(8) for c in range(8) if cb[r][c] != ".")
        w_u   = "".join(U14[dr+r][dc+c] for r in range(8) for c in range(8) if cb[r][c].isupper())
        b_u   = "".join(U14[dr+r][dc+c] for r in range(8) for c in range(8) if cb[r][c].islower())
        all_s = "".join(S14[dr+r][dc+c] for r in range(8) for c in range(8) if cb[r][c] != ".")
        print(f"  pos=({dr},{dc}) U14 all={all_u} | W={w_u} | B={b_u}")
        print(f"  pos=({dr},{dc}) S14 all={all_s}")

# 3. Check Queen / Rook / Bishop / Knight rays from #FEFEFE (7,4) on U14, S14, and GENESIS!
print("\n=== 3. RAYOS DE AJEDREZ DESDE #FEFEFE (7,4) EN U14, S14 Y GÉNESIS ===")
r0, c0 = 7, 4
dirs = [("N", -1, 0), ("S", 1, 0), ("E", 0, 1), ("W", 0, -1), ("NE", -1, 1), ("NW", -1, -1), ("SE", 1, 1), ("SW", 1, -1)]
for dname, dr, dc in dirs:
    ru, rs, rg = [], [], []
    r, c = r0 + dr, c0 + dc
    while 0 <= r < 14 and 0 <= c < 14:
        ru.append(U14[r][c]); rs.append(S14[r][c]); rg.append(str(GENESIS[r][c]))
        r += dr; c += dc
    su, ss, sg = "".join(ru), "".join(rs), "".join(rg)
    print(f"  Rayo {dname:2s}: U14={su:12s} | S14={ss:12s} | G={sg}")
    for x in (su, ss, sg, su.lower(), ss.lower()):
        if len(x) >= 3: aes_cands.add(x)

# Knight jumps around (7,4)
kn_u, kn_s, kn_g = [], [], []
for dr, dc in [(-2,-1),(-2,1),(-1,2),(1,2),(2,1),(2,-1),(1,-2),(-1,-2)]:
    r, c = r0 + dr, c0 + dc
    if 0 <= r < 14 and 0 <= c < 14:
        kn_u.append(U14[r][c]); kn_s.append(S14[r][c]); kn_g.append(str(GENESIS[r][c]))
print(f"  Caballo alrededor de (7,4): U14={''.join(kn_u)} | S14={''.join(kn_s)} | G={''.join(kn_g)}")
for x in ("".join(kn_u), "".join(kn_s), "".join(kn_g)): aes_cands.add(x)

# 4. Sweep all extracted chess-overlay strings & modified matrixsumlists against the 3 real AES blobs!
BLOBS = {
    "p32_trailing": base64.b64decode("".join((BASE / "ct_p32_trailing.txt").read_text().split())),
    "salph_inner":  base64.b64decode("".join((BASE / "ct_salphaseion.txt").read_text().split())),
    "cosmic":       base64.b64decode("".join((BASE / "ct_cosmic.txt").read_text().split())),
}
pws = set()
for s in aes_cands:
    b = s.encode("utf-8")
    pws.add(b)
    pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

ops = 0
hits = []
MAGIC_PREFIXES = (b"\x89PNG", b"GIF8", b"\xff\xd8\xff", b"PK\x03\x04", b"\x1f\x8b", b"<svg", b"Salted__")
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
                hits.append((bname, md, pw[:60], res["tipo"], res.get("pt", b"")[:60]))
            else:
                pt_u = gsmg_oracle.unpad_pkcs7(pt_nopad)
                if pt_u and any(pt_u.startswith(mp) for mp in MAGIC_PREFIXES):
                    hits.append((bname, md, pw[:60], "MAGIC_IMG", pt_u[:40]))

print(f"\n=== 4. BARRIDO AES DE RESULTADOS DE AJEDREZ SUPERPUESTO ({len(pws)} passphrases, {ops:,} ops) ===")
print(f"HITS: {len(hits)}")
for h in hits:
    print("  >>> HIT:", h)
