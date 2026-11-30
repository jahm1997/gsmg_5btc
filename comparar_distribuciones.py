from collections import Counter

dbbi_let = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_let = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

dbbi = [ord(c) - ord('a') + 1 for c in dbbi_let]
faed = [ord(c) - ord('a') + 1 for c in faed_let]

print("Frecuencias en dbbi (91):", sorted(Counter(dbbi).items()))
print("Frecuencias en faed (570):", sorted(Counter(faed).items()))

rabbit7 = [4, 9, 6, 3, 9, 4, 2]
rabbit4 = [4, 9, 6, 3]
print("Frecuencias en rabbit7:", sorted(Counter(rabbit7).items()))

# Wait! Look at the frequencies in dbbi:
# Let's see which numbers are most common in dbbi and faed!
print("Orden por frecuencia en dbbi:", [k for k, v in Counter(dbbi).most_common()])
print("Orden por frecuencia en faed:", [k for k, v in Counter(faed).most_common()])

