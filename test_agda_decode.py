agda_soup = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
agda_dig = "".join("0" if c == "o" else str(ord(c) - ord("a") + 1) for c in agda_soup)
print("agda_dig:", agda_dig)
val = int(agda_dig)
h = hex(val)[2:]
if len(h) % 2 != 0:
    h = "0" + h
print("agda hex:", h)
print("agda raw bytes:", bytes.fromhex(h))
try:
    print("agda ASCII:", bytes.fromhex(h).decode("ascii"))
except Exception as e:
    print("ASCII decode err:", e)
