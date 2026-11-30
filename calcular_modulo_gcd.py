import math

dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

# 1. Base 9 (a=0..i=8)
num_dbbi_9 = 0
for c in dbbi_str:
    num_dbbi_9 = num_dbbi_9 * 9 + (ord(c) - ord('a'))

num_faed_9 = 0
for c in faed_str:
    num_faed_9 = num_faed_9 * 9 + (ord(c) - ord('a'))

# 2. Base 10 (a=1..i=9)
num_dbbi_10 = int("".join(str(ord(c) - ord('a') + 1) for c in dbbi_str))
num_faed_10 = int("".join(str(ord(c) - ord('a') + 1) for c in faed_str))

print("=== Calculo de Resto / Modulo y GCD ===")
# Base 9
rem_9 = num_faed_9 % num_dbbi_9
gcd_9 = math.gcd(num_faed_9, num_dbbi_9)
print(f"Base 9: faed % dbbi = {rem_9}")
print(f"Base 9: hex(faed % dbbi) = {hex(rem_9)}")
print(f"Base 9: gcd(faed, dbbi) = {gcd_9}")

# Base 10
rem_10 = num_faed_10 % num_dbbi_10
gcd_10 = math.gcd(num_faed_10, num_dbbi_10)
print(f"Base 10: faed % dbbi = {rem_10}")
print(f"Base 10: hex(faed % dbbi) = {hex(rem_10)}")
print(f"Base 10: gcd(faed, dbbi) = {gcd_10}")

# Convert hex to ASCII
for val, name in [(rem_9, "rem_9"), (gcd_9, "gcd_9"), (rem_10, "rem_10"), (gcd_10, "gcd_10")]:
    hx = hex(val)[2:]
    if len(hx) % 2 != 0: hx = "0" + hx
    try:
        raw = bytes.fromhex(hx)
        pr = sum(1 for b in raw if 32 <= b <= 126) / len(raw)
        print(f"{name} ASCII: pr={pr:.2f} | {raw}")
    except:
        pass

