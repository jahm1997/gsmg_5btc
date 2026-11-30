import string

pref_21 = "vozijbdtiqbrgveomznbc"
tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

print("=== Caesar Shifts on pref_21 ===")
for shift in range(26):
    s = "".join(chr((ord(c) - 97 + shift) % 26 + 97) for c in pref_21)
    # Check if contains common words
    print(f"Shift {shift:2d}: {s}")

print("\n=== Atbash on pref_21 ===")
atbash_pref = "".join(chr(122 - (ord(c) - 97)) for c in pref_21)
print(f"Atbash: {atbash_pref}")

print("\n=== Caesar Shifts on tail_64 (first 32 chars) ===")
for shift in range(1, 26):
    s = "".join(chr((ord(c) - 97 + shift) % 26 + 97) for c in tail_64[:32])
    if any(w in s for w in ["the", "and", "key", "btc", "yin", "you", "for"]):
        print(f"Shift {shift:2d}: {s}")
