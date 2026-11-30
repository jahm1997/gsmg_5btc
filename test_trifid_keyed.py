import json

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
faed = json.load(open('puzzles/gsmg_5btc/bloques_salphaseion.json'))['faed']

keywords = [
    "SALVATION",
    "YINYANG",
    "WHITERABBIT",
    "CONCRETE",
    "CAUSALITY",
    "GSMG",
    "MATRIX",
    "THEMATRIXHASYOU",
    "ARCHITECT",
    "LUCY",
]

def make_keyed_alphabet(kw):
    seen = set()
    alpha = []
    for c in kw.lower():
        if c.isalpha() and c not in seen:
            seen.add(c)
            alpha.append(c)
    for c in "abcdefghijklmnopqrstuvwxyz ":
        if c not in seen:
            seen.add(c)
            alpha.append(c)
    return "".join(alpha)

for kw in [""] + keywords:
    alpha = make_keyed_alphabet(kw) if kw else "abcdefghijklmnopqrstuvwxyz "
    
    # Decodificar faed (1140 trits -> 380 letras)
    trits = []
    for c in faed:
        v = ord(c) - ord('a')
        trits.extend([v // 3, v % 3])
    
    third = len(trits) // 3
    t1, t2, t3 = trits[:third], trits[third:2*third], trits[2*third:]
    
    pt = []
    for i in range(third):
        val = t1[i]*9 + t2[i]*3 + t3[i]
        pt.append(alpha[val % 27])
    
    pt_str = "".join(pt)
    # Check frequency of spaces and common English trigrams
    common_words = ["the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his", "from", "they", "say", "her", "she", "or", "an", "will", "my", "one", "all", "would", "there", "their"]
    hits = [w for w in common_words if f" {w} " in pt_str or pt_str.startswith(w + " ")]
    if hits:
        print(f"Keyword '{kw}': Found words {hits}! Sample: {pt_str[:80]}")
    else:
        # Check IC (Index of Coincidence)
        counts = {}
        for c in pt_str:
            if c.isalpha(): counts[c] = counts.get(c, 0) + 1
        n = sum(counts.values())
        ic = sum(v*(v-1) for v in counts.values()) / max(1, n*(n-1))
        if ic > 0.055: # English IC is ~0.067
            print(f"Keyword '{kw}': High IC={ic:.4f}! Sample: {pt_str[:80]}")

print("Trifid keyed test completed.")

