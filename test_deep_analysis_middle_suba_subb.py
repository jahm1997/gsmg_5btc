# Analisis profundo de middle (44 chars) y sub_a / sub_b
from collections import Counter
import itertools

middle = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXY"
sub_a = "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi"
sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca"

print("=== 1. ANALISIS DEL SEGMENTO MIDDLE (44 CHARS) ===")
print("Middle:", middle)
print("Frecuencias Middle:", sorted(Counter(middle).items()))

# Let's test anagrams or common English n-grams in middle
# Trigrams, bigrams
bigrams = [middle[i:i+2] for i in range(len(middle)-1)]
print("Bigramas repetidos en middle:", [bg for bg, cnt in Counter(bigrams).items() if cnt > 1])

# Is middle an anagram of something?
# Length is 44.
# Could middle be encoded with an autokey, running key, or Vigenere?
# Let's test Vigenere with keys: "YOUWON", "DESK", "HALFINNEY", "FRANFINNEY", "BETTERHALF", "CAUSALITY", "SECP256K1"
keys_test = [
    "YOUWON", "DESK", "HAL", "HALF", "BETTERHALF", "FRAN", "LUCY", "CAUSALITY",
    "MATRIXSUMLIST", "THISPASSWORD", "ENTER", "FUBCDORA", "LETHI"
]

for k in keys_test:
    dec = []
    k_len = len(k)
    for i, ch in enumerate(middle):
        shift = ord(k[i % k_len]) - ord('A')
        dec.append(chr(ord('A') + ((ord(ch) - ord('A') - shift) % 26)))
    dec_str = "".join(dec)
    # Check printable English words
    vowels = sum(1 for c in dec_str if c in "AEIOU")
    print(f"Key {k:15s} -> {dec_str} | Vowels: {vowels}/44 ({vowels/44*100:.1f}%)")

print("\n=== 2. ANALISIS DE SUB_A (48) Y SUB_B (56) DE FAED ===")
print("Frecuencias Sub_A:", sorted(Counter(sub_a).items()))
print("Frecuencias Sub_B:", sorted(Counter(sub_b).items()))

# Notice that both sub_a and sub_b use a..i (9 letters).
# In sub_a (48 letters):
# 'a': 6, 'b': 3, 'c': 7, 'd': 5, 'e': 5, 'f': 5, 'g': 6, 'h': 3, 'i': 8
# In sub_b (56 letters):
# 'a': 3, 'b': 8, 'c': 4, 'd': 3, 'e': 7, 'f': 5, 'g': 18, 'h': 2, 'i': 6
# Notice: 'g' in sub_b appears 18 times out of 56 (32.1%)!
# Why does 'g' appear so overwhelmingly in sub_b?
# In faed as a whole, 'g' is the escape character (107 times out of 570)!
# And in sub_b, 'g' is 32.1%!
# While in sub_a, 'g' is only 6 times out of 48 (12.5%)!

print(f"\nProporción de 'g' en Sub_A: {sub_a.count('g')}/48 ({sub_a.count('g')/48*100:.1f}%)")
print(f"Proporción de 'g' en Sub_B: {sub_b.count('g')}/56 ({sub_b.count('g')/56*100:.1f}%)")

# What about 'i' (the second escape character of faed)?
print(f"Proporción de 'i' en Sub_A: {sub_a.count('i')}/48 ({sub_a.count('i')/48*100:.1f}%)")
print(f"Proporción de 'i' en Sub_B: {sub_b.count('i')}/56 ({sub_b.count('i')/56*100:.1f}%)")
