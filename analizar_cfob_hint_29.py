# Analyze classical cipher combinations between cfob (29) and ourfirsthintisyourlastcommand (29)

cfob = "cfobfdhgdobdgooiigdocdaoofidh"
hint = "ourfirsthintisyourlastcommand"

print(f"Len cfob: {len(cfob)}")
print(f"Len hint: {len(hint)}")

# Let's map a=0..z=25 (or a=1..z=26)
def to_nums(s):
    return [ord(c) - ord('a') for c in s]

def to_str(nums):
    return "".join(chr((n % 26) + ord('a')) for n in nums)

n_cfob = to_nums(cfob)
n_hint = to_nums(hint)

# 1. Vigenere: (cfob - hint) % 26
v_sub = to_str([(c - h) % 26 for c, h in zip(n_cfob, n_hint)])
print("Vigenere (cfob - hint):", v_sub)

# 2. Vigenere add: (cfob + hint) % 26
v_add = to_str([(c + h) % 26 for c, h in zip(n_cfob, n_hint)])
print("Vigenere (cfob + hint):", v_add)

# 3. Beaufort: (hint - cfob) % 26
b_sub = to_str([(h - c) % 26 for c, h in zip(n_cfob, n_hint)])
print("Beaufort (hint - cfob):", b_sub)

# What if 'o' in cfob is 0? (remember in cfob, o was digit 0)
# In cfob: a=1, b=2, c=3, d=4, e=5, f=6, g=7, h=8, i=9, o=0
cfob_digits = {'a':1, 'b':2, 'c':3, 'd':4, 'e':5, 'f':6, 'g':7, 'h':8, 'i':9, 'o':0}
n_cfob_digits = [cfob_digits[c] for c in cfob]
print("cfob digits:", "".join(map(str, n_cfob_digits)))

# Shift hint by cfob digits:
# Shift right:
shift_r = to_str([(h + d) % 26 for h, d in zip(n_hint, n_cfob_digits)])
print("Hint shifted by cfob digits (+):", shift_r)
# Shift left:
shift_l = to_str([(h - d) % 26 for h, d in zip(n_hint, n_cfob_digits)])
print("Hint shifted by cfob digits (-):", shift_l)

