dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
parts = dbbi.split("a")
print(f"dbbi split by 'a' ({len(parts)} parts):")
for i, p in enumerate(parts):
    print(f"  Part {i+1} (len {len(p)}): {p}")

# Also check frequencies of each part
from collections import Counter
for i, p in enumerate(parts):
    c = Counter(p)
    print(f"  Part {i+1} counts: {dict(sorted(c.items()))}")

