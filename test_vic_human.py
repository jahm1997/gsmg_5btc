import json, os
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
dbbi = d["dbbi"]
faed = d["faed"]

print("dbbi:", dbbi)
print("faed len:", len(faed))

# Let's check mappings where straddlers are 'b' and 'e' (or 'a' and 'd')
# If a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8
# Then straddlers are '1' and '4' (which are 'b' and 'e')!

# What is the table from Phase 3.2?
# Row 0: 0:F, 2:U, 3:B, 5:C, 6:D, 7:O, 8:R, 9:A (note 9 is 'A')
# Row 1 (straddle 1): 10:., 11:L, 12:E, 13:T, 14:H, 15:I, 16:N, 17:G, 18:K, 19:Y
# Row 2 (straddle 4): 40:M, 41:V, 42:P, 43:S, 44:., 45:J, 46:Q, 47:Z, 48:X, 49:W

# If letters only use 0..8, where does '9' go? Or what if 0 is omitted and 1..9 is used?
# Let's test all possible interpretations!

# Interpretation A: a..i -> 0..8
# Interpretation B: a..i -> 1..9 (so straddlers 1 and 4 would be 'a' and 'd')
# Interpretation C: custom mapping of a..i to the 9 most frequent digits or specific columns.

alphabet_p32 = "FUBCDORA.LETHINGKYMVPS.JQZXW"

# Let's inspect all 2-straddle combinations of 9 symbols for dbbi:
print("\n--- Testing all straddle pairs on dbbi with a..i -> 0..8 ---")
M_08 = {c: str(i) for i, c in enumerate("abcdefghi")}

# VIC table with 10 columns (0..9)
table_10 = {
 '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
 '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
 '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}

def decode(s, strad, tbl):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in strad and i + 1 < len(s):
            out.append(tbl.get(s[i:i+2], '?'))
            i += 2
        else:
            out.append(tbl.get(c, '?'))
            i += 1
    return ''.join(out)

d_08 = ''.join(M_08[c] for c in dbbi)
res_08 = decode(d_08, ('1', '4'), table_10)
print("a..i -> 0..8 with straddles (1,4):", res_08)

# Interpretation B: a..i -> 1..9
M_19 = {c: str(i+1) for i, c in enumerate("abcdefghi")}
d_19 = ''.join(M_19[c] for c in dbbi)
res_19 = decode(d_19, ('1', '4'), table_10)
print("a..i -> 1..9 with straddles (1,4):", res_19)

# What if straddles in 1..9 are (2, 5) which corresponds to 'b' and 'e' in 1-based indexing?
# In 1-based: a=1, b=2, c=3, d=4, e=5. If 'b' and 'e' are the straddles, they are 2 and 5!
# What if the table was constructed with straddles at positions 2 and 5?
print("\nLet's test straddles (b, e) directly on letters 'a'..'i'!")

