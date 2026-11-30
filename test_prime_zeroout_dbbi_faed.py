import json
import hashlib

# Load dbbi and faed
with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

dbbi = data["dbbi"]   # 91 chars
faed = data["faed"]   # 570 chars
abba1 = data["abba1"] # 104 chars ('a' and 'b')

# 1. Primes of dbbi (24 primes <= 91)
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_91 = [p for p in range(1, 92) if is_prime(p)]
primes_570 = [p for p in range(1, 571) if is_prime(p)]

print(f"pi(91) = {len(primes_91)}")
print(f"pi(570) = {len(primes_570)}")

# Decode aio function (as used in agda and cfob)
def decode_aio(s):
    m = dict(zip('abcdefghi', '123456789'))
    m['o'] = '0'
    m['0'] = '0'
    digits = ''.join(m.get(c, '0') for c in s)
    try:
        n = int(digits, 10)
        h = hex(n)[2:]
        if len(h) % 2: h = '0' + h
        return bytes.fromhex(h)
    except Exception as e:
        return None

# Let's check printable score
def printable_ratio(b):
    if not b: return 0.0
    return sum(1 for byte in b if 32 <= byte <= 126 or byte in (10, 13)) / len(b)

print("\n--- TEST 1: DBBI con los 24 primos puestos a 'o' (0) ---")
# 1-based indices
chars_dbbi_1 = list(dbbi)
for p in primes_91:
    chars_dbbi_1[p - 1] = 'o'
s_dbbi_1 = "".join(chars_dbbi_1)
res_dbbi_1 = decode_aio(s_dbbi_1)
print(f"Decoded (len {len(res_dbbi_1)}): {res_dbbi_1[:40]} | printable: {printable_ratio(res_dbbi_1):.3f}")

print("\n--- TEST 2: DBBI con los NO-primos puestos a 'o' (0) ---")
chars_dbbi_2 = list(dbbi)
for idx in range(1, 92):
    if idx not in primes_91:
        chars_dbbi_2[idx - 1] = 'o'
s_dbbi_2 = "".join(chars_dbbi_2)
res_dbbi_2 = decode_aio(s_dbbi_2)
print(f"Decoded (len {len(res_dbbi_2)}): {res_dbbi_2[:40]} | printable: {printable_ratio(res_dbbi_2):.3f}")

# TEST 3: FAED con abba1 aplicado a los 104 primos
# abba1 has 'a' and 'b'. Let's test 'a'=0 ('o') and 'b'=keep (or vice versa)
print("\n--- TEST 3A: FAED con abba1 ('a' -> zero-out 'o') en los 104 primos ---")
chars_faed_3a = list(faed)
for p, bit in zip(primes_570, abba1):
    if bit == 'a':
        chars_faed_3a[p - 1] = 'o'
s_faed_3a = "".join(chars_faed_3a)
res_faed_3a = decode_aio(s_faed_3a)
print(f"Decoded (len {len(res_faed_3a)}): {res_faed_3a[:40]} | printable: {printable_ratio(res_faed_3a):.3f}")

print("\n--- TEST 3B: FAED con abba1 ('b' -> zero-out 'o') en los 104 primos ---")
chars_faed_3b = list(faed)
for p, bit in zip(primes_570, abba1):
    if bit == 'b':
        chars_faed_3b[p - 1] = 'o'
s_faed_3b = "".join(chars_faed_3b)
res_faed_3b = decode_aio(s_faed_3b)
print(f"Decoded (len {len(res_faed_3b)}): {res_faed_3b[:40]} | printable: {printable_ratio(res_faed_3b):.3f}")

# Also test zeroing out all 104 primes in faed
print("\n--- TEST 3C: FAED con TODOS los 104 primos puestos a 'o' ---")
chars_faed_3c = list(faed)
for p in primes_570:
    chars_faed_3c[p - 1] = 'o'
s_faed_3c = "".join(chars_faed_3c)
res_faed_3c = decode_aio(s_faed_3c)
print(f"Decoded (len {len(res_faed_3c)}): {res_faed_3c[:40]} | printable: {printable_ratio(res_faed_3c):.3f}")
