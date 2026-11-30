import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 chars
faed = bloques['faed'] # 570 chars

# Prime positions (1-indexed)
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# Map a..i to 1..9
digit_map = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
prime_digits = {'b', 'c', 'e', 'g'} # 2, 3, 5, 7

def test_decode(digits_str, name):
    try:
        # Convert decimal string to integer
        n = int(digits_str)
        # Convert to hex
        h = hex(n)[2:]
        if len(h) % 2 != 0:
            h = '0' + h
        # Convert to bytes
        raw = bytes.fromhex(h)
        printable = sum(1 for b in raw if 32 <= b < 127) / len(raw)
        sample = "".join(chr(b) if 32 <= b < 127 else "." for b in raw)
        print(f"[{name}] len_hex={len(h)} len_bytes={len(raw)} printable={printable*100:.1f}%")
        print(f"   ASCII: {sample[:80]}")
        return raw, printable
    except Exception as e:
        print(f"[{name}] Error: {e}")
        return None, 0

print("=== TESTING ZEROING OUT ON DBBI (91 chars) ===")

# Case 1: Prime positions zeroed out (pos 2, 3, 5, 7... become '0')
d1 = "".join('0' if is_prime(i+1) else digit_map[c] for i, c in enumerate(dbbi))
test_decode(d1, "dbbi: prime positions -> 0")

# Case 2: Composite positions zeroed out (pos 1, 4, 6, 8... become '0')
d2 = "".join(digit_map[c] if is_prime(i+1) else '0' for i, c in enumerate(dbbi))
test_decode(d2, "dbbi: composite positions -> 0")

# Case 3: Prime digits zeroed out (b, c, e, g -> 0)
d3 = "".join('0' if c in prime_digits else digit_map[c] for c in dbbi)
test_decode(d3, "dbbi: prime digits (b,c,e,g) -> 0")

# Case 4: Non-prime digits zeroed out (a, d, f, h, i -> 0)
d4 = "".join(digit_map[c] if c in prime_digits else '0' for c in dbbi)
test_decode(d4, "dbbi: non-prime digits -> 0")

# Case 5: The straddlers 'b' and 'e' zeroed out
d5 = "".join('0' if c in ('b', 'e') else digit_map[c] for c in dbbi)
test_decode(d5, "dbbi: b and e -> 0")

# Case 6: Pure dbbi without any zeroing
d0 = "".join(digit_map[c] for c in dbbi)
test_decode(d0, "dbbi: pure a..i -> 1..9")

