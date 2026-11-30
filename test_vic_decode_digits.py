# Test decoding VIC digits back to text

top_row = "FUBCDORA" # 0..7
mid_row = "LETHINGKYM" # 80..89
bot_row = "VPSJQZXW"   # 90..97

def decode_vic_digits(digits):
    res = []
    i = 0
    while i < len(digits):
        d = digits[i]
        if d in "01234567":
            res.append(top_row[int(d)])
            i += 1
        elif d == '8':
            if i + 1 < len(digits):
                d2 = int(digits[i+1])
                res.append(mid_row[d2])
                i += 2
            else:
                res.append("?")
                i += 1
        elif d == '9':
            if i + 1 < len(digits):
                d2 = int(digits[i+1])
                if d2 < len(bot_row):
                    res.append(bot_row[d2])
                else:
                    res.append(f"[{digits[i:i+2]}]")
                i += 2
            else:
                res.append("?")
                i += 1
    return "".join(res)

from experimento_235_tail_abba1_bridge import add_mod10, sub_mod10, filtered_1, filtered_0

print("Decoded add_mod10:", decode_vic_digits(add_mod10))
print("Decoded sub_mod10:", decode_vic_digits(sub_mod10))
print("Decoded filtered_1:", decode_vic_digits(filtered_1))
print("Decoded filtered_0:", decode_vic_digits(filtered_0))

