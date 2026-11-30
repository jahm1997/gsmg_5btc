from collections import Counter

with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]

# Extract dbbi (91)
dbbi = part0[:91]
# Next 104 is matrixsumlist binary
matrixsumlist_bin = part0[91:91+104]
# Next 570 is faed
faed = part0[91+104:91+104+570]

print(f"dbbi len: {len(dbbi)}")
print(f"faed len: {len(faed)}")
print(f"Total part0: {len(part0)} (91 + 104 + 570 = {91+104+570})")

c_dbbi = Counter(dbbi)
c_faed = Counter(faed)

print("\n--- DBBI (91) letter counts ---")
for ch in "abcdefghio":
    print(f"'{ch}': {c_dbbi[ch]:2d} ({c_dbbi[ch]/len(dbbi)*100:4.1f}%)")

print("\n--- FAED (570) letter counts ---")
for ch in "abcdefghio":
    print(f"'{ch}': {c_faed[ch]:2d} ({c_faed[ch]/len(faed)*100:4.1f}%)")
