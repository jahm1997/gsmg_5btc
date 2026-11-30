with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt', 'r', encoding='utf-8') as f:
    s = f.read().strip()

print(f"Total Sopa length: {len(s)} chars\n")

# Components:
# 1. dbbi: 91 chars
dbbi = s[:91]
print(f"1. dbbi (len {len(dbbi)}): {dbbi[:20]}...{dbbi[-20:]}")

# 2. abba1: 104 chars (91 to 91+104 = 195)
abba1 = s[91:195]
print(f"2. abba1 (len {len(abba1)}): {abba1[:20]}...{abba1[-20:]}")

# 3. faed: 570 chars (195 to 195+570 = 765)
faed = s[195:765]
print(f"3. faed (len {len(faed)}): {faed[:20]}...{faed[-20:]}")

rest = s[765:]
print(f"\nRemaining ({len(rest)} chars):")
print(rest)
