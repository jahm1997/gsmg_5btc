import itertools

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

# Convertir dbbi a digitos 1..9
# a=1, b=2, c=3, d=4, e=5, f=6, g=7, h=8, i=9
dbbi_num = "".join(str(ord(c) - ord('a') + 1) for c in dbbi)
print(f"dbbi_num ({len(dbbi_num)} digits):\n{dbbi_num}\n")

# Alfabeto VIC Fase 3.2: FUBCDORA.LETHINGKYMVPS/JQZXW
# En Fase 3.2:
# Fila 0 (sin prefijo): 1 digito
# Fila 1 (con straddle 1): 2 digitos (1x)
# Fila 2 (con straddle 4): 2 digitos (4x)

vic_alpha = "FUBCDORA.LETHINGKYMVPS/JQZXW"

# Probemos diferentes pares de straddle digits (d1, d2) del 1 al 9:
for d1 in range(1, 10):
    for d2 in range(d1 + 1, 10):
        # Armar el checkerboard con d1 y d2
        # Las 7 columnas libres de fila 0:
        free_cols = [c for c in range(1, 10) if c != d1 and c != d2]
        
        # Mapeo:
        # Fila 0: 7 letras
        # Fila 1 (d1): 9 letras (d1 + col)
        # Fila 2 (d2): 9 letras (d2 + col)
        # Total: 7 + 9 + 9 = 25 letras (+1 si hay col 0 o digito extra)
        checkerboard = {}
        idx = 0
        for col in free_cols:
            if idx < len(vic_alpha):
                checkerboard[str(col)] = vic_alpha[idx]
                idx += 1
        for col in range(1, 10):
            if idx < len(vic_alpha):
                checkerboard[f"{d1}{col}"] = vic_alpha[idx]
                idx += 1
        for col in range(1, 10):
            if idx < len(vic_alpha):
                checkerboard[f"{d2}{col}"] = vic_alpha[idx]
                idx += 1
                
        # Decodificar dbbi_num
        decoded = []
        i = 0
        valid = True
        while i < len(dbbi_num):
            if int(dbbi_num[i]) in (d1, d2):
                if i + 1 < len(dbbi_num):
                    tok = dbbi_num[i:i+2]
                    decoded.append(checkerboard.get(tok, '?'))
                    i += 2
                else:
                    decoded.append('?')
                    i += 1
            else:
                tok = dbbi_num[i]
                decoded.append(checkerboard.get(tok, '?'))
                i += 1
        
        dec_str = "".join(decoded)
        # Buscar palabras en ingles comunes
        common = ["THE", "AND", "YOU", "FOR", "KEY", "BTC", "HALF", "LUCY", "ONE", "ALL", "WIN", "ARE", "NOT"]
        hits = [w for w in common if w in dec_str]
        if hits:
            print(f"Straddles ({d1}, {d2}) -> Hits: {hits} | Decoded: {dec_str}")

