import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

dbbi_canonical = data['dbbi']
dbbi_mutated = dbbi_canonical[:12] + 'bg' + dbbi_canonical[14:]

print("Length canonical:", len(dbbi_canonical))
print("Slice [10:16] canonical:", dbbi_canonical[10:16])
print("Slice [10:16] mutated:  ", dbbi_mutated[10:16])

# Let's test base-9 standard (a=0..i=8) and base-9 biyective (a=1..i=9) on CANONICAL dbbi
def base9_standard(s):
    n = 0
    for c in s:
        v = ord(c) - ord('a') # 0..8
        n = n * 9 + v
    h = hex(n)[2:]
    if len(h) % 2 != 0: h = '0' + h
    return bytes.fromhex(h)

def base9_biyective(s):
    n = 0
    for c in s:
        v = ord(c) - ord('a') + 1 # 1..9
        n = n * 9 + v
    h = hex(n)[2:]
    if len(h) % 2 != 0: h = '0' + h
    return bytes.fromhex(h)

std_can = base9_standard(dbbi_canonical)
bij_can = base9_biyective(dbbi_canonical)

print("\n--- CANONICAL DBBI BASE-9 ---")
print("Base-9 standard len:", len(std_can), "bytes")
print("Base-9 standard raw:", std_can[:40])
try:
    print("Base-9 standard utf8:", std_can.decode('utf-8'))
except Exception as e:
    print("Base-9 standard utf8 error:", e)

print("Base-9 biyective len:", len(bij_can), "bytes")
print("Base-9 biyective raw:", bij_can[:40])
try:
    print("Base-9 biyective utf8:", bij_can.decode('utf-8'))
except Exception as e:
    print("Base-9 biyective utf8 error:", e)

