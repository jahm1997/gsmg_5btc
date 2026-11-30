with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]
dbbi = part0[:91]

# Test 1: a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8 (Base 10 or Base 9)
map_a0 = {c: str(ord(c) - ord('a')) for c in "abcdefghi"}
digits_a0 = "".join(map_a0[c] for c in dbbi)
print("digits_a0:", digits_a0)
val_a0 = int(digits_a0)
h_a0 = hex(val_a0)[2:]
if len(h_a0) % 2 != 0:
    h_a0 = "0" + h_a0
print("hex_a0:", h_a0)
print("bytes_a0:", bytes.fromhex(h_a0))

# Test 2: Base 9 interpretation (digits 0..8)
val_base9 = int(digits_a0, 9)
h_b9 = hex(val_base9)[2:]
if len(h_b9) % 2 != 0:
    h_b9 = "0" + h_b9
print("\nval_base9 hex:", h_b9)
print("bytes_base9:", bytes.fromhex(h_b9))
try:
    print("ASCII base9:", bytes.fromhex(h_b9).decode("ascii"))
except Exception as e:
    print("ASCII base9 err:", e)

# Test 3: Base 9 with digits 1..9 (a=1..i=9 in base 9? No, base 9 is 0..8)
