import re

with open(r'./sopa_salphaseion_cruda.txt', 'r') as f:
    text = f.read()

m = re.search(r'(faed[a-i]{566})', text)
faed = m.group(1) if m else ""

# Let's test simkas claim:
# "base 9 (a=0..i=8) + afín P = 2(C - 1) mod 9 -> hex -> ASCII = textbook definition of cryptography"
# Or a=1..i=9
# Let's test all (a, b) mod 9 where gcd(a, 9) = 1 (a in {1, 2, 4, 5, 7, 8}, b in 0..8)

print(f"Testing faed (len={len(faed)})...")

def score_ascii(b):
    return sum(1 for x in b if 32 <= x <= 126 or x in (10, 13)) / len(b) if b else 0

best_score = 0
best_info = ""

for offset_type in [0, 1]: # a=0 or a=1
    for mult in [1, 2, 4, 5, 7, 8]:
        for shift in range(9):
            # map C to P in 0..8
            digits = []
            for char in faed:
                val = ord(char) - ord('a') # 0..8
                p = (mult * (val - shift)) % 9
                digits.append(p)
            
            # Now how is digits converted to hex or bytes?
            # Possibility 1: paired base 9 -> base 16? 9^2 = 81 (not 256)
            # Possibility 2: big int base 9 -> bytes
            val_int = 0
            for d in digits:
                val_int = val_int * 9 + d
            
            # to hex
            hex_str = hex(val_int)[2:]
            if len(hex_str) % 2 != 0:
                hex_str = '0' + hex_str
            try:
                b = bytes.fromhex(hex_str)
                sc = score_ascii(b)
                if sc > best_score:
                    best_score = sc
                    best_info = f"BigInt base 9: mult={mult}, shift={shift}, offset={offset_type}, score={sc:.3f}"
                    print(best_info)
                    print("Sample:", b[:60])
            except Exception:
                pass

print("Finished testing affine base 9 on faed. Best score:", best_score, best_info)
