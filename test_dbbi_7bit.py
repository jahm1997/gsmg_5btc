with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]
dbbi = part0[:91]

primes = set("bceg")

# Case 1: primes = 1, non-primes = 0
bits1 = "".join("1" if c in primes else "0" for c in dbbi)
# Case 2: primes = 0, non-primes = 1
bits2 = "".join("0" if c in primes else "1" for c in dbbi)

print("dbbi len:", len(dbbi))
print("bits1 (primes=1):", bits1)

# Group into 13 chunks of 7 bits
chars1_7 = []
chars2_7 = []
for i in range(13):
    chunk1 = bits1[i*7:(i+1)*7]
    chunk2 = bits2[i*7:(i+1)*7]
    val1 = int(chunk1, 2)
    val2 = int(chunk2, 2)
    chars1_7.append(chr(val1) if 32 <= val1 <= 126 else f"\\x{val1:02x}")
    chars2_7.append(chr(val2) if 32 <= val2 <= 126 else f"\\x{val2:02x}")

print("\n13 chunks of 7-bit ASCII (primes=1):", "".join(chars1_7))
print("13 chunks of 7-bit ASCII (primes=0):", "".join(chars2_7))

# What about reverse?
bits1_rev = bits1[::-1]
bits2_rev = bits2[::-1]
chars1_7_rev = []
chars2_7_rev = []
for i in range(13):
    chunk1 = bits1_rev[i*7:(i+1)*7]
    chunk2 = bits2_rev[i*7:(i+1)*7]
    val1 = int(chunk1, 2)
    val2 = int(chunk2, 2)
    chars1_7_rev.append(chr(val1) if 32 <= val1 <= 126 else f"\\x{val1:02x}")
    chars2_7_rev.append(chr(val2) if 32 <= val2 <= 126 else f"\\x{val2:02x}")

print("13 chunks 7-bit reversed (primes=1):", "".join(chars1_7_rev))
print("13 chunks 7-bit reversed (primes=0):", "".join(chars2_7_rev))

# What about 7 chunks of 13 bits?
# What about 8-bit bytes (91 bits = 11 bytes + 3 bits)?
print("\nInteger value (primes=1):", int(bits1, 2))
print("Hex (primes=1):", hex(int(bits1, 2)))
print("Hex (primes=0):", hex(int(bits2, 2)))
