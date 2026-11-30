import math

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
print("Length of dbbi:", len(dbbi))
print("Bits of 91 base-9 chars:", 91 * math.log2(9))
print("Bits of 81 base-9 chars:", 81 * math.log2(9))
print("Bits of 64 base-9 chars:", 64 * math.log2(9))

# Check removing 'be'
# If we replace 'be' with 'b' (removing the 'e', 10 characters removed):
dbbi_no_e = dbbi.replace("be", "b")
print("Len after replacing 'be' with 'b':", len(dbbi_no_e))

# If we remove 'be' completely (20 characters removed):
dbbi_no_be = dbbi.replace("be", "")
print("Len after removing 'be':", len(dbbi_no_be))

# Convert to integer in base 9 (a=0..i=8)
def to_int_base9(s, offset=0):
    val = 0
    for c in s:
        d = ord(c) - ord('a') + offset
        val = val * 9 + d
    return val

# Test 81 chars
val81 = to_int_base9(dbbi_no_e)
print("val81 bit length:", val81.bit_length())
hex81 = hex(val81)[2:]
print("val81 hex:", hex81)
print("val81 hex len:", len(hex81))

# What about the 64 chars tail?
tail64 = dbbi[27:]
print("\ntail64 len:", len(tail64))
val64 = to_int_base9(tail64)
print("val64 bit length:", val64.bit_length())
