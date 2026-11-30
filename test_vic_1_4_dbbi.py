import itertools

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
dbbi_num = "".join(str(ord(c) - ord('a') + 1) for c in dbbi)

print("dbbi_num:", dbbi_num)

# Si los straddles son 1 y 4:
d1, d2 = 1, 4
free_cols = [c for c in range(1, 10) if c != d1 and c != d2] # 7 columnas libres: [2, 3, 5, 6, 7, 8, 9]

# Tokenicemos dbbi_num usando 1 y 4 como prefijos:
tokens = []
i = 0
while i < len(dbbi_num):
    if int(dbbi_num[i]) in (d1, d2):
        if i + 1 < len(dbbi_num):
            tokens.append(dbbi_num[i:i+2])
            i += 2
        else:
            tokens.append(dbbi_num[i])
            i += 1
    else:
        tokens.append(dbbi_num[i])
        i += 1

print(f"\nTotal tokens con straddles (1, 4): {len(tokens)}")
print("Tokens:", tokens)
unique_tokens = sorted(list(set(tokens)))
print(f"Tokens unicos ({len(unique_tokens)}):", unique_tokens)

# Probemos con varios alfabetos conocidos:
alphabets = {
    "vic_p32": "FUBCDORA.LETHINGKYMVPS/JQZXW",
    "english_freq": "ETAOINSHRDLCUMWFGYPBVKJXQZ",
    "matrix_reloaded": "THEMATRIXHASYOUBCDFGJKLNPQ",
    "salphaseion": "SALPHASEIONBCDFGJKMQRTVWXYZ",
    "ciaobellao": "CIAOBELLAO..",
}

for aname, alpha in alphabets.items():
    # Asignar a tokens
    # Fila 0: 7 cols libres
    # Fila 1 (prefijo 1): 9 cols
    # Fila 2 (prefijo 4): 9 cols
    cb = {}
    idx = 0
    for col in free_cols:
        if idx < len(alpha):
            cb[str(col)] = alpha[idx]; idx += 1
    for col in range(1, 10):
        if idx < len(alpha):
            cb[f"1{col}"] = alpha[idx]; idx += 1
    for col in range(1, 10):
        if idx < len(alpha):
            cb[f"4{col}"] = alpha[idx]; idx += 1
            
    dec = "".join(cb.get(t, '?') for t in tokens)
    print(f"\nAlfabeto {aname}:")
    print(f"Decoded: {dec}")

