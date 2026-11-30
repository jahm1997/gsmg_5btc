import json
import math
import random
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
p32_vic = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
mono = (BASE / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip().upper()

def stats(name, s, alphabet):
    n = len(s)
    k = len(alphabet)
    c = Counter(s)
    ic = sum(v*(v-1) for v in c.values()) / (n*(n-1))
    u_chi2 = sum((c[ch] - n/k)**2 / (n/k) for ch in alphabet)
    
    # Markov-1 chi2
    bg = Counter(s[i:i+2] for i in range(n-1))
    c1, c2 = Counter(s[:-1]), Counter(s[1:])
    m_chi2 = 0.0
    for a in alphabet:
        for b in alphabet:
            exp = c1[a]*c2[b]/(n-1)
            if exp > 0:
                m_chi2 += (bg[a+b] - exp)**2 / exp
    df = (k-1)**2
    z_m = (m_chi2 - df) / math.sqrt(2*df)
    top3 = ", ".join(f"{ch}:{100*cnt/n:.1f}%" for ch, cnt in c.most_common(3))
    print(f"{name:36s} | n={n:3d} | IC={ic:.4f} | u_chi2={u_chi2:6.1f} | m_chi2={m_chi2:6.1f} (z={z_m:+5.2f}) | top3: {top3}")

print("=== COMPARACIÓN DE CONTROLES POSITIVOS VS DBBI Y FAED ===")
stats("REAL: dbbi", dbbi, "abcdefghi")
stats("REAL: faed", faed, "abcdefghi")
stats("REAL: p32_vic (10-digit VIC)", p32_vic, "0123456789")

# Build a 9-digit VIC (1..9 -> a..i, escapes g=7, i=9, top row ESTONIA on a,b,c,d,e,f,h)
def encode_vic9(text, top="ESTONIA", esc1="g", esc2="i"):
    top_slots = [c for c in "abcdefghi" if c not in (esc1, esc2)]
    rest = [c for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ" if c not in top]
    mp = {}
    for ch, sym in zip(top, top_slots):
        mp[ch] = sym
    for ch, sym in zip(rest[:9], "abcdefghi"):
        mp[ch] = esc1 + sym
    for ch, sym in zip(rest[9:18], "abcdefghi"):
        mp[ch] = esc2 + sym
    mp["J"] = mp["I"]
    return "".join(mp[c] for c in text if c in mp)

eng_sample = "".join(c for c in mono if c.isalpha())[:436]
vic9_eng = encode_vic9(eng_sample)[:570]
stats("CTRL: VIC9(English 436ch)", vic9_eng, "abcdefghi")

# VIC9 with suboptimal top-row (like FUBCDORA -> FUBCDOR)
vic9_sub = encode_vic9(eng_sample, top="FUBCDOR", esc1="g", esc2="i")[:570]
stats("CTRL: VIC9(Eng, top=FUBCDOR)", vic9_sub, "abcdefghi")

# VIC9 + Columnar transposition (width 14)
def col_transpose(s, key_order):
    w = len(key_order)
    cols = [s[i::w] for i in range(w)]
    return "".join(cols[k] for k in key_order)

vic9_trans = col_transpose(vic9_eng, [3,1,4,0,5,2,6])
stats("CTRL: VIC9(Eng) + ColTrans(7)", vic9_trans, "abcdefghi")

# VIC9 of random shuffled English (destroys English bigrams, keeps letter freq!)
eng_shuf = list(eng_sample)
random.Random(42).shuffle(eng_shuf)
vic9_shuf = encode_vic9("".join(eng_shuf))[:570]
stats("CTRL: VIC9(Shuffled English)", vic9_shuf, "abcdefghi")

# VIC9 of Vigenere-encrypted English (key="THEMATRIXHASYOU")
key = "THEMATRIXHASYOU"
vig_eng = "".join(chr(ord('A') + (ord(c) - ord('A') + ord(key[i%len(key)]) - ord('A')) % 26) for i, c in enumerate(eng_sample))
vic9_vig = encode_vic9(vig_eng)[:570]
stats("CTRL: VIC9(Vig15(English))", vic9_vig, "abcdefghi")

# Check what happens if you take 10-digit VIC of English and DELETE all '0's!
# Wait: use Phase 3.2 exact VIC board!
top_cols = [0, 2, 3, 5, 6, 7, 8, 9]
mp32 = {}
for col, ch in zip(top_cols, "FUBCDORA"): mp32[ch] = str(col)
for col, ch in enumerate(".LETHINGKY"):
    if ch != ".": mp32[ch] = "1" + str(col)
for col, ch in enumerate("MVPS.JQZXW"):
    if ch != ".": mp32[ch] = "4" + str(col)
vic10_eng = "".join(mp32[c] for c in eng_sample if c in mp32)
vic10_no0 = vic10_eng.replace("0", "")[:570]
stats("CTRL: P32_VIC(Eng) minus '0'", vic10_no0, "123456789")

# Check English a1z26 -> digital root / mod 9
dr_eng = "".join(chr(ord('a') + (ord(c) - ord('A')) % 9) for c in mono[:570] if c.isalpha())
stats("CTRL: English mod 9", dr_eng, "abcdefghi")

# Check ASCII lowercase decimal of English minus '0'
asc_no0 = "".join(str(ord(c.lower())) for c in eng_sample).replace("0", "")[:570]
stats("CTRL: ASCII_dec(eng) minus '0'", asc_no0, "123456789")

# Check random i.i.d. with faed's exact unigram frequencies (100 trials average)
faed_list = list(faed)
m_zs = []
for seed in range(20):
    sh = faed_list[:]
    random.Random(seed).shuffle(sh)
    s = "".join(sh)
    bg = Counter(s[i:i+2] for i in range(len(s)-1))
    c1, c2 = Counter(s[:-1]), Counter(s[1:])
    mc = sum((bg[a+b] - c1[a]*c2[b]/(len(s)-1))**2 / (c1[a]*c2[b]/(len(s)-1)) for a in "abcdefghi" for b in "abcdefghi")
    m_zs.append((mc - 64)/math.sqrt(128))
print(f"\nCTRL: faed shuffled 20x -> Markov-1 z mean={sum(m_zs)/len(m_zs):+.2f}, range=[{min(m_zs):+.2f}, {max(m_zs):+.2f}]")
