import itertools

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(dbbi) == 91

def test_mapping(mapping, name=""):
    try:
        digits = "".join(str(mapping[c]) for c in dbbi)
        val = int(digits, 9)
        hex_str = hex(val)[2:]
        if len(hex_str) % 2 != 0:
            hex_str = "0" + hex_str
        raw_bytes = bytes.fromhex(hex_str)
        # Check printable ASCII ratio
        printable = sum(1 for b in raw_bytes if 32 <= b <= 126)
        ratio = printable / len(raw_bytes)
        ascii_repr = "".join(chr(b) if 32 <= b <= 126 else "." for b in raw_bytes)
        return {
            "name": name,
            "val": val,
            "hex": hex_str,
            "bytes": raw_bytes,
            "printable": printable,
            "total": len(raw_bytes),
            "ratio": ratio,
            "ascii": ascii_repr
        }
    except Exception as e:
        return None

# Candidate mappings:
letters = "abcdefghi"

results = []

# 1. Natural a=0..i=8
m1 = {c: i for i, c in enumerate(letters)}
r1 = test_mapping(m1, "a=0..i=8")
if r1: results.append(r1)

# 2. Inverted i=0..a=8
m2 = {c: 8 - i for i, c in enumerate(letters)}
r2 = test_mapping(m2, "i=0..a=8")
if r2: results.append(r2)

# 3. First appearance in dbbi: d=0, b=1, i=2, f=3, h=4, c=5, e=6, g=7, a=8
first_app = []
for c in dbbi:
    if c not in first_app:
        first_app.append(c)
m3 = {c: i for i, c in enumerate(first_app)}
r3 = test_mapping(m3, "first_appearance (d=0..a=8)")
if r3: results.append(r3)

# 4. Inverted first appearance
m4 = {c: 8 - i for i, c in enumerate(first_app)}
r4 = test_mapping(m4, "inverted_first_app (d=8..a=0)")
if r4: results.append(r4)

# 5. Cyclic shifts of natural order (9 shifts)
for s in range(1, 9):
    m_shift = {c: (i + s) % 9 for i, c in enumerate(letters)}
    r_shift = test_mapping(m_shift, f"shift_{s}")
    if r_shift: results.append(r_shift)

# 6. Cyclic shifts of first appearance (9 shifts)
for s in range(1, 9):
    m_shift = {c: (i + s) % 9 for i, c in enumerate(first_app)}
    r_shift = test_mapping(m_shift, f"shift_first_app_{s}")
    if r_shift: results.append(r_shift)

print(f"Total candidate mappings tested: {len(results)}")
for r in sorted(results, key=lambda x: x["ratio"], reverse=True):
    print(f"[{r['name']}] Printable: {r['printable']}/{r['total']} ({r['ratio']:.1%}) | Hex: {r['hex'][:20]}... | Text: {r['ascii']}")

