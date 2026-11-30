import itertools
import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    dbbi = json.load(f)["dbbi"]

letters = "abcdefghi"
L = len(dbbi)
W = {c: 0 for c in letters}
for k, c in enumerate(dbbi):
    W[c] += 9 ** (L - 1 - k)
weights = [W[c] for c in letters]

# Weights mod 256 for the last byte
w_mod256 = [w % 256 for w in weights]

# Target keys to test
keys = [
    b"", # Direct (no key)
    b"thispassword",
    b"lastwordsbeforearchichoice",
    b"matrixsumlist",
    b"enter",
    b"youwon",
    b"yellowblueprimes"
]

valid_english = set(range(97, 123)).union({32}) # a-z and space

print("=== BARRIDO PRUNED CON FILTRO MODULAR (DIRECTO, XOR, SUBTRACTION) ===")

survivors = []

for k_bytes in keys:
    k_len = len(k_bytes)
    # Check both direct and repeated key
    for op in ["xor", "sub", "add"]:
        if len(k_bytes) == 0 and op != "xor": continue # direct only once
        
        # Determine target last byte
        if len(k_bytes) == 0:
            target_last = valid_english
        else:
            k_last = k_bytes[35 % k_len]
            if op == "xor":
                target_last = {v ^ k_last for v in valid_english}
            elif op == "sub": # pt = (b - k) % 256 => b = (pt + k) % 256
                target_last = {(v + k_last) % 256 for v in valid_english}
            elif op == "add": # pt = (b + k) % 256 => b = (pt - k) % 256
                target_last = {(v - k_last) % 256 for v in valid_english}
        
        # Test permutations
        hits_op = []
        for perm in itertools.permutations(range(9)):
            last_byte = sum(d * w for d, w in zip(perm, w_mod256)) % 256
            if last_byte in target_last:
                # Candidate passed first filter! Compute full N
                N = sum(d * w for d, w in zip(perm, weights))
                b_raw = N.to_bytes((N.bit_length() + 7) // 8, "big")
                if len(b_raw) in (35, 36, 37):
                    # Pad to 36 if 35
                    if len(b_raw) == 35: b_raw = b"\x00" + b_raw
                    b36 = b_raw[-36:]
                    
                    if len(k_bytes) == 0:
                        pt = b36
                    else:
                        stream = (k_bytes * (36 // k_len + 1))[:36]
                        if op == "xor":
                            pt = bytes(b ^ k for b, k in zip(b36, stream))
                        elif op == "sub":
                            pt = bytes((b - k) % 256 for b, k in zip(b36, stream))
                        elif op == "add":
                            pt = bytes((b + k) % 256 for b, k in zip(b36, stream))
                    
                    # Count English lowercase letters
                    eng_count = sum(1 for b in pt if b in valid_english)
                    if eng_count >= 24: # >= 66%
                        hits_op.append((eng_count, perm, pt))
        
        lbl = f"key={k_bytes.decode() if k_bytes else 'NONE'}, op={op}"
        print(f"[{lbl}] Sobrevivientes >=24 eng chars: {len(hits_op)}")
        if hits_op:
            hits_op.sort(key=lambda x: x[0], reverse=True)
            for cnt, p, pt in hits_op[:3]:
                txt = "".join(chr(b) if 32 <= b <= 126 else "." for b in pt)
                print(f"   Score: {cnt}/36 | Perm: {p} | Text: '{txt}'")

