import itertools
import json
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]

MORSE = {
    ".-":"A", "-...":"B", "-.-.":"C", "-..":"D", ".":"E", "..-.":"F", "--.":"G",
    "....":"H", "..":"I", ".---":"J", "-.-":"K", ".-..":"L", "--":"M", "-.":"N",
    "---":"O", ".--.":"P", "--.-":"Q", ".-.":"R", "...":"S", "-":"T", "..-":"U",
    "...-":"V", ".--":"W", "-..-":"X", "-.--":"Y", "--..":"Z",
    "-----":"0", ".----":"1", "..---":"2", "...--":"3", "....-":"4",
    ".....":"5", "-....":"6", "--...":"7", "---..":"8", "----.":"9",
}

def test_ternary_morse(name, s):
    best = []
    for perm in itertools.permutations([".", "-", " "]):
        for swap_order in (False, True):
            for rev_str in (False, True):
                src = s[::-1] if rev_str else s
                out = []
                for ch in src:
                    v = ord(ch) - ord('a')
                    t1, t2 = divmod(v, 3)
                    if swap_order: t1, t2 = t2, t1
                    out.append(perm[t1] + perm[t2])
                m_str = "".join(out)
                tokens = [tok for tok in m_str.split(" ") if tok]
                if len(tokens) < 10:
                    continue
                valid = sum(1 for tok in tokens if tok in MORSE)
                ratio = valid / len(tokens)
                dec = "".join(MORSE.get(tok, "?") for tok in tokens)
                # Score by valid ratio and English vowel/common letter ratio
                if ratio >= 0.80:
                    best.append((ratio, len(tokens), perm, swap_order, rev_str, dec[:70]))
    best.sort(reverse=True)
    print(f"=== TERNARY-PAIR MORSE EN {name} (hits ratio>=0.80: {len(best)}) ===")
    for row in best[:6]:
        print(f"  ratio={row[0]:.3f} toks={row[1]:3d} map={row[2]} swap={row[3]} rev={row[4]} | {row[5]}")

test_ternary_morse("dbbi", dbbi)
test_ternary_morse("faed", faed)

# Also check EBCDIC decimal (minus 0) distribution against dbbi and faed!
mono = (BASE / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip().lower()
eb_dec = "".join(str(b) for b in mono[:200].encode("cp037")).replace("0", "")
c_eb = Counter(eb_dec)
print("\n=== CTRL: EBCDIC DECIMAL (minus '0') FRECUENCIAS ===")
for d in "123456789":
    print(f"  {d}: {100*c_eb[d]/len(eb_dec):5.2f}%")

# Check ASCII HEX -> decimal digits? No, hex has a-f.
# Check if faed (570) or dbbi (91) decoded as Base-9 -> UTF-8 / EBCDIC / Base64 / hex!
print("\n=== CHECK BASE-9 BIGINT -> EBCDIC / REVERSED BYTES ===")
for name, s in [("dbbi", dbbi), ("faed", faed)]:
    for rev in (False, True):
        src = s[::-1] if rev else s
        n = 0
        for ch in src:
            n = n * 9 + (ord(ch) - ord('a'))
        bs = n.to_bytes((n.bit_length()+7)//8, "big")
        for enc in ("latin1", "cp037"):
            txt = bs.decode(enc, errors="ignore")
            pr = sum(1 for c in txt if 32 <= ord(c) <= 126) / len(txt)
            if pr > 0.55:
                print(f"  {name} rev={rev} {enc}: pr={pr:.2f} sample={txt[:50]!r}")
        bs_r = bs[::-1]
        for enc in ("latin1", "cp037"):
            txt = bs_r.decode(enc, errors="ignore")
            pr = sum(1 for c in txt if 32 <= ord(c) <= 126) / len(txt)
            if pr > 0.55:
                print(f"  {name} rev={rev} BYTEREV {enc}: pr={pr:.2f} sample={txt[:50]!r}")
