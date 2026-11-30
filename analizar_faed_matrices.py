faed_str = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

faed_nums = [ord(c) - ord('a') + 1 for c in faed_str]

# 6 x 95 matrix
mat_6_95 = [faed_nums[i*95:(i+1)*95] for i in range(6)]
row_sums_6 = [sum(r) for r in mat_6_95]
col_sums_95 = [sum(mat_6_95[r][c] for r in range(6)) for c in range(95)]

print("faed 6x95 row sums (6):", row_sums_6)
print("faed 6x95 col sums (95):", col_sums_95[:20], "...")

# 95 x 6 matrix
mat_95_6 = [faed_nums[i*6:(i+1)*6] for i in range(95)]
row_sums_95 = [sum(r) for r in mat_95_6]
col_sums_6 = [sum(mat_95_6[r][c] for r in range(95)) for c in range(6)]

print("faed 95x6 col sums (6):", col_sums_6)

# Straddling checkerboard on faed with prime digits {2,3,5,7}:
# Check how many tokens faed generates with {2,3,5,7}!
tokens_faed = []
i = 0
while i < len(faed_nums):
    d = faed_nums[i]
    if d in (2, 3, 5, 7):
        if i + 1 < len(faed_nums):
            tokens_faed.append(f"{d}{faed_nums[i+1]}")
            i += 2
        else:
            tokens_faed.append(f"{d}")
            i += 1
    else:
        tokens_faed.append(f"{d}")
        i += 1

print(f"Total tokens in faed tokenized with {2,3,5,7}: {len(tokens_faed)}")
print(f"Unique tokens in faed: {len(set(tokens_faed))}")
print("Primeros 30 tokens de faed:", tokens_faed[:30])

