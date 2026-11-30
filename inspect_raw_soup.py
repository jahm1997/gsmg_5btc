with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    raw = f.read().strip()

print(f"Total length of raw soup: {len(raw)}")

# Search for the key markers:
# dbbi, abba1, faed, agda, cfob, shabefourfirsthintisyourlastcommand, Base64 Part 1, abba2, Base64 Part 2, shabefanstoo

pos_dbbi = raw.find("dbbi")
pos_faed = raw.find("faed")
pos_agda = raw.find("agda")
pos_cfob = raw.find("cfob")
pos_shabef1 = raw.find("shabefourfirsthintisyourlastcommand")
pos_u2f = raw.find("U2FsdGVkX18")
pos_shabef2 = raw.find("shabefanstoo")

print(f"pos_dbbi:    {pos_dbbi}")
print(f"pos_faed:    {pos_faed}")
print(f"pos_agda:    {pos_agda}")
print(f"pos_cfob:    {pos_cfob}")
print(f"pos_shabef1: {pos_shabef1}")
print(f"pos_u2f:     {pos_u2f}")
print(f"pos_shabef2: {pos_shabef2}")

# Slice exact pieces:
s_dbbi = raw[pos_dbbi:pos_dbbi+91]
s_abba1 = raw[pos_dbbi+91:pos_faed]
s_faed = raw[pos_faed:pos_faed+570]

# After faed:
rem1 = raw[pos_faed+570:pos_shabef1]
print(f"\nBetween faed and shabef1: '{rem1}'")

# Between shabef1 and shabef2:
rem2 = raw[pos_shabef1+len("shabefourfirsthintisyourlastcommand"):pos_shabef2]
print(f"\nBetween shabef1 and shabef2 (len={len(rem2)}):")
print(rem2)

# Check the Base64 parts:
print("\nBase64 part 1 and trailing:")
b64_part1 = rem2[:64]
print(f"Part 1 (64 chars): {b64_part1}")
after_part1 = rem2[64:]
print(f"After part 1: {after_part1}")
