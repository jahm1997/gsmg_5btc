import json
import math
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
p32_vic = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"

print("=== 1. COMPARACIÓN DE FRECUENCIAS: P32_VIC (149) vs DBBI (91) vs FAED (570) ===")
c_p32 = Counter(p32_vic)
print("P32_VIC (len=149):")
for d in "0123456789":
    print(f"  {d}: {c_p32[d]:3d} ({100*c_p32[d]/len(p32_vic):5.2f}%)")

# 2. Decode DBBI directly with Phase 3.2 VIC checkerboard (a=0..i=8 -> b=1, e=4)
# Wait: Phase 3.2 VIC board:
# Row 0 (single digit, excluding 1 and 4): 0:F, 2:U, 3:B, 5:C, 6:D, 7:O, 8:R, 9:A
# Row 1 (prefix 1): 10:., 11:L, 12:E, 13:T, 14:H, 15:I, 16:N, 17:G, 18:K, 19:Y
# Row 2 (prefix 4): 40:M, 41:V, 42:P, 43:S, 44:., 45:J, 46:Q, 47:Z, 48:X, 49:W
# Let's first verify our VIC decoder on p32_vic (positive control!)
def build_p32_vic_table():
    # Let's check exact column assignment of FUBCDORA.LETHINGKYMVPS.JQZXW on p32_vic
    top_cols = [0, 2, 3, 5, 6, 7, 8, 9]
    top_chars = "FUBCDORA"
    # Wait: let's verify standard order!
    # In p32_vic, first chars are 15 16 5 9 43 12 19 7 ... -> I N C A S E Y O ...
    # Check: 15=I, 16=N, 5=C, 9=A, 43=S, 12=E, 19=Y, 7=O, 2=U, 40=M, 9=A, 16=N, 9=A, 17=G, 12=E...
    tbl = {}
    for col, ch in zip(top_cols, "FUBCDORA"):
        tbl[str(col)] = ch
    for col, ch in enumerate(".LETHINGKY"):
        tbl["1" + str(col)] = ch
    for col, ch in enumerate("MVPS.JQZXW"):
        tbl["4" + str(col)] = ch
    return tbl

def decode_vic(digits, tbl, esc=("1", "4")):
    out = []
    i = 0
    rem = 0
    while i < len(digits):
        if digits[i] in esc:
            if i + 1 < len(digits):
                out.append(tbl.get(digits[i:i+2], "?"))
                i += 2
            else:
                rem = 1
                out.append("[" + digits[i] + "]")
                i += 1
        else:
            out.append(tbl.get(digits[i], "?"))
            i += 1
    return "".join(out), rem

tbl = build_p32_vic_table()
ctrl, rem = decode_vic(p32_vic, tbl)
print("\n=== 2. CONTROL POSITIVO VIC PHASE 3.2 ===")
print(f"Decoded (len={len(ctrl)}, rem={rem}): {ctrl}")
assert ctrl == "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
print("[PASS] Control positivo VIC 100% exacto!")

# Now test DBBI mapped a=0..i=8 AND a=1..i=9 AND reversed!
print("\n=== 3. DECODIFICAR DBBI EN EL TABLERO VIC DE FASE 3.2 ===")
for label, s in [
    ("dbbi a=0..i=8", "".join(str(ord(c)-ord('a')) for c in dbbi)),
    ("dbbi a=1..i=9", "".join(str(ord(c)-ord('a')+1) for c in dbbi)),
    ("dbbi rev a=0..i=8", "".join(str(ord(c)-ord('a')) for c in dbbi[::-1])),
    ("dbbi rev a=1..i=9", "".join(str(ord(c)-ord('a')+1) for c in dbbi[::-1])),
    ("dbbi comp 8-x", "".join(str(8-(ord(c)-ord('a'))) for c in dbbi)),
    ("dbbi comp 9-x", "".join(str(9-(ord(c)-ord('a'))) for c in dbbi)),
]:
    dec, rem = decode_vic(s, tbl)
    print(f"  {label:20s} (toks={len(dec):2d}, rem={rem}): {dec}")

# 4. Tokenize DBBI with its own two most frequent symbols (b, e) as escapes!
print("\n=== 4. TOKENIZACIÓN VIC PROPIA DE DBBI (escapes b y e) ===")
def tokenize_custom(s, esc):
    toks = []
    i = 0
    rem = 0
    while i < len(s):
        if s[i] in esc:
            if i + 1 < len(s):
                toks.append(s[i:i+2])
                i += 2
            else:
                rem = 1
                toks.append(s[i])
                i += 1
        else:
            toks.append(s[i])
            i += 1
    return toks, rem

toks_be, rem_be = tokenize_custom(dbbi, ("b", "e"))
print(f"dbbi escapes ('b','e'): len={len(toks_be)}, rem={rem_be}, unique={len(set(toks_be))}")
c_be = Counter(toks_be)
ic_be = sum(v*(v-1) for v in c_be.values()) / (len(toks_be)*(len(toks_be)-1))
print(f"  IC={ic_be:.5f}, top tokens={c_be.most_common(12)}")
print("  tokens:", " ".join(toks_be))

# Also check dbbi reversed with ('b','e')
toks_be_r, rem_be_r = tokenize_custom(dbbi[::-1], ("b", "e"))
c_be_r = Counter(toks_be_r)
ic_be_r = sum(v*(v-1) for v in c_be_r.values()) / (len(toks_be_r)*(len(toks_be_r)-1))
print(f"dbbi REV escapes ('b','e'): len={len(toks_be_r)}, rem={rem_be_r}, unique={len(set(toks_be_r))}, IC={ic_be_r:.5f}")
print("  tokens:", " ".join(toks_be_r))

# Check ALL pairs of escapes on dbbi (36 pairs)
print("\nTop 8 escape pairs on DBBI by IC (rem==0):")
res_pairs = []
alpha9 = "abcdefghi"
for i in range(9):
    for j in range(i+1, 9):
        t, r = tokenize_custom(dbbi, (alpha9[i], alpha9[j]))
        ct = Counter(t)
        ic = sum(v*(v-1) for v in ct.values()) / (len(t)*(len(t)-1))
        res_pairs.append((ic, r, alpha9[i]+alpha9[j], len(t), len(ct)))
for row in sorted(res_pairs, reverse=True)[:10]:
    print(f"  esc={row[2]}: toks={row[3]:2d}, uniq={row[4]:2d}, rem={row[1]}, IC={row[0]:.5f}")

# 5. Check "zeroed out" hypothesis: what if replacing ONE letter in dbbi or faed with '0' makes BigInt->hex->ASCII?!
print("\n=== 5. TEST 'ZEROED OUT' DIRECTO EN DBBI Y FAED (reemplazar 1 letra por '0', o borrar 1 letra) ===")
def test_bigint_ascii(digit_str, label):
    if not digit_str or digit_str[0] == '0':
        pass
    try:
        n = int(digit_str)
        hx = hex(n)[2:]
        if len(hx) % 2: hx = "0" + hx
        bs = bytes.fromhex(hx)
        pr = sum(1 for b in bs if 32 <= b <= 126) / len(bs)
        if pr >= 0.75:
            print(f"  [HIT!] {label}: pr={pr:.2f}, bytes={bs[:80]!r}")
        return pr, bs
    except Exception:
        return 0.0, b""

m_19 = {c: str(ord(c)-ord('a')+1) for c in "abcdefghi"}
m_08 = {c: str(ord(c)-ord('a')) for c in "abcdefghi"}

for name, s in [("dbbi", dbbi), ("faed", faed)]:
    best_pr = 0
    for zero_ch in "abcdefghi":
        # Replace zero_ch with '0'
        for mode_name, mp in [("1..9", m_19), ("0..8", m_08)]:
            ds = "".join("0" if c == zero_ch else mp[c] for c in s)
            pr, _ = test_bigint_ascii(ds, f"{name} replace {zero_ch}->0 ({mode_name})")
            best_pr = max(best_pr, pr)
            # Also reversed
            pr2, _ = test_bigint_ascii(ds[::-1], f"{name} REV replace {zero_ch}->0 ({mode_name})")
            best_pr = max(best_pr, pr2)
            # Also delete zero_ch
            ds_del = "".join(mp[c] for c in s if c != zero_ch)
            pr3, _ = test_bigint_ascii(ds_del, f"{name} DEL {zero_ch} ({mode_name})")
            best_pr = max(best_pr, pr3)
    # Also replace prime letters {b,c,e,g} or prime indices with '0' or delete them
    for mode_name, mp in [("1..9", m_19), ("0..8", m_08)]:
        ds_p = "".join("0" if c in "bceg" else mp[c] for c in s)
        test_bigint_ascii(ds_p, f"{name} primes->0 ({mode_name})")
        # Prime indices (1-based)
        def is_p(k):
            if k < 2: return False
            for d in range(2, int(k**0.5)+1):
                if k % d == 0: return False
            return True
        ds_pi = "".join("0" if is_p(idx+1) else mp[c] for idx, c in enumerate(s))
        test_bigint_ascii(ds_pi, f"{name} prime_idx(1)->0 ({mode_name})")
        ds_pi0 = "".join("0" if is_p(idx) else mp[c] for idx, c in enumerate(s))
        test_bigint_ascii(ds_pi0, f"{name} prime_idx(0)->0 ({mode_name})")
        ds_pi_del = "".join(mp[c] for idx, c in enumerate(s) if not is_p(idx+1))
        test_bigint_ascii(ds_pi_del, f"{name} DEL prime_idx(1) ({mode_name})")
    print(f"  {name} max printable ratio across single-char zero-out/del BigInt tests: {best_pr:.3f}")

# 6. Check dbbi as ASCII DECIMAL or BASE-9 directly!
print("\n=== 6. CHECK DBBI COMO BASE-9 BIGINT Y COMO PARES/TRIOS ASCII ===")
for name, s in [("dbbi", dbbi), ("faed", faed)]:
    for base in (9, 10):
        for off in (0, 1):
            if base == 9 and off == 1: continue
            n = 0
            for c in s:
                n = n * base + (ord(c) - ord('a') + off)
            hx = hex(n)[2:]
            if len(hx) % 2: hx = "0" + hx
            bs = bytes.fromhex(hx)
            pr = sum(1 for b in bs if 32 <= b <= 126) / len(bs)
            print(f"  {name} base={base} off={off} -> {len(bs)}B, printable={pr:.2f}, hex[:32]={hx[:32]}")
