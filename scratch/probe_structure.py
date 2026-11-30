import json
import codecs
from collections import Counter

with open("bloques_salphaseion.json", "r", encoding="utf-8") as f:
    blk = json.load(f)

dbbi = blk["dbbi"]
faed = blk["faed"]

print("len(faed) =", len(faed), "counts =", dict(sorted(Counter(faed).items())))
print("len(dbbi) =", len(dbbi), "counts =", dict(sorted(Counter(dbbi).items())))

ge_idx = [i for i, ch in enumerate(faed) if ch in ("g", "e")]
print("ge len =", len(ge_idx), "last idx =", ge_idx[-1], "tail len =", len(faed) - (ge_idx[-1] + 1))
print("faed[538:570] =", faed[538:570], "len =", len(faed[538:570]))

# Check pairs (X, Y) in faed and dbbi whose sum is divisible by 7 or 8
for name, s in [("faed", faed), ("dbbi", dbbi)]:
    cnt = Counter(s)
    chars = sorted(cnt.keys())
    pairs_7_8 = []
    for i in range(len(chars)):
        for j in range(i + 1, len(chars)):
            tot = cnt[chars[i]] + cnt[chars[j]]
            if tot % 7 == 0 or tot % 8 == 0:
                pairs_7_8.append((chars[i] + chars[j], cnt[chars[i]], cnt[chars[j]], tot, tot % 7 == 0, tot % 8 == 0))
    print(f"{name} pairs mod 7/8:", pairs_7_8)

# Check dbbi tokenization right-to-left:
# "{a,c,d,i} unarios y {e,f} sufijos exclusivos de {b,e,f,g,h}, dando 67 tokens der.->izq. con 14 simbolos unicos"
def tok_rtl(s):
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

def tok_ltr_prefix(s):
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

def tok_ltr_suffix(s):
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

t_rtl = tok_rtl(dbbi)
t_ltr_p = tok_ltr_prefix(dbbi)
t_ltr_s = tok_ltr_suffix(dbbi)
print("RTL:", len(t_rtl), "unique:", len(set(t_rtl)), sorted(set(t_rtl)))
print("LTR prefix {e,f}:", len(t_ltr_p), "unique:", len(set(t_ltr_p)), sorted(set(t_ltr_p)))
print("LTR suffix {e,f}:", len(t_ltr_s), "unique:", len(set(t_ltr_s)), sorted(set(t_ltr_s)))

# Check EBCDIC codecs available
for enc in ["cp037", "cp273", "cp500", "cp1026", "cp1140"]:
    try:
        codecs.lookup(enc)
        print("codec ok:", enc)
    except LookupError:
        pass
