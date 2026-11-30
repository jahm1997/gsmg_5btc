tail_64 = 'egebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
print(f"tail_64 empieza por: {tail_64[0]}")
# Para cada z de 0 a 15:
for z in range(16):
    L = 64 + z
    n_min = 5 * (10**(L-1))
    h_min = hex(n_min)[2:]
    if len(h_min) % 2 != 0:
        h_min = '0' + h_min
    b0 = int(h_min[:2], 16)
    char = chr(b0) if 32 <= b0 <= 126 else '.'
    print(f"z={z:2d} (L={L:2d}): hex={h_min[:6]}... byte0=0x{b0:02x} ({b0:3d}) '{char}'")

