import os
from collections import Counter

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(dbbi) == 91

# Test 1: Let's check 13 groups of 7 with different bit assignments
print("=== EXPLORING 13x7 and 7x13 BIT MAPPINGS OF DBBI ===")

# Candidate bit assignments
mappings = {
    "A1Z26_primes_{b,c,e,g}": set("bceg"),
    "A1Z26_primes_with_a_{a,b,c,e,g}": set("abceg"),
    "A1Z26_odd_{a,c,e,g,i}": set("acegi"),
    "A1Z26_even_{b,d,f,h}": set("bdfh"),
    "Bifid_first_app_primes_{i,f,c,g}": set("ifcg"),
    "Bifid_first_app_odd_{b,f,c,g}": set("bfcg"),
    "letter_b_only": set("b"),
    "letters_{b,e}_straddlers": set("be"),
    "letters_{d,b,i}": set("dbi")
}

for map_name, true_set in mappings.items():
    bits = "".join("1" if c in true_set else "0" for c in dbbi)
    
    # 13 groups of 7 bits
    # MSB first
    chars_13_msb = [int(bits[i*7:(i+1)*7], 2) for i in range(13)]
    # LSB first
    chars_13_lsb = [int(bits[i*7:(i+1)*7][::-1], 2) for i in range(13)]
    
    # Text representations
    txt_msb = "".join(chr(v) if 32 <= v <= 126 else "." for v in chars_13_msb)
    txt_lsb = "".join(chr(v) if 32 <= v <= 126 else "." for v in chars_13_lsb)
    
    printable_msb = sum(1 for v in chars_13_msb if 32 <= v <= 126)
    printable_lsb = sum(1 for v in chars_13_lsb if 32 <= v <= 126)
    
    if printable_msb >= 8 or printable_lsb >= 8:
        print(f"[{map_name}]")
        print(f"  MSB ({printable_msb}/13): {txt_msb}  vals={chars_13_msb}")
        print(f"  LSB ({printable_lsb}/13): {txt_lsb}  vals={chars_13_lsb}")

