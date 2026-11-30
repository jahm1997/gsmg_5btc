import re

with open(r'./sopa_salphaseion_cruda.txt', 'r') as f:
    text = f.read()

m = re.search(r'(faed[a-i]{566})', text)
faed = m.group(1) if m else ""

def score_ascii(b):
    return sum(1 for x in b if 32 <= x <= 126 or x in (10, 13)) / len(b) if b else 0

best_score = 0
best_res = None

# If faed is 285 pairs:
for mult in [1, 2, 4, 5, 7, 8]:
    for shift in range(9):
        # transform chars
        t = [ (mult * ((ord(c) - ord('a')) - shift)) % 9 for c in faed ]
        # Pairwise
        # 1. Base 9 pair: 9*d1 + d2 (values 0..80) -> ASCII?
        # Note ASCII uppercase starts at 65, lowercase at 97. If 9*d1 + d2 in 0..80, ord + 32?
        p1 = bytes([9*t[2*i] + t[2*i+1] for i in range(len(t)//2)])
        p1_plus32 = bytes([(x + 32) % 256 for x in p1])
        
        # 2. Hex pairs: if values are 0..8, they can only be 0..8 hex digits!
        # Hex pairs: hex(d1) + hex(d2)
        try:
            p2 = bytes.fromhex("".join(f"{d:x}" for d in t))
        except Exception:
            p2 = b""
            
        for name, b in [("p1", p1), ("p1+32", p1_plus32), ("p2_hex", p2)]:
            sc = score_ascii(b)
            if sc > best_score:
                best_score = sc
                best_res = (name, mult, shift, sc, b[:50])

print("Best pairwise score:", best_score, best_res)
