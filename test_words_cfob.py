import binascii

parts = [
    "dbbibfbhcc",
    "bgiha",
    "ih",
    "ggege",
    "bbgehhebhhfbabfdh",
    "ffcdbbfcccgbf",
    "eggec",
    "dcibfbffgig",
    "eea",
]

print("=== CONVERSIÓN DE LAS PALABRAS SEPARADAS POR 'be' ===\n")

for i, p in enumerate(parts, 1):
    # 1. Modo encode_cfob inverso (Base 10: a=1..i=9, o=0)
    # Digitos directos:
    digits = "".join(str(ord(c) - ord('a') + 1) for c in p)
    n_dec = int(digits)
    h_dec = hex(n_dec)[2:]
    if len(h_dec) % 2 != 0: h_dec = '0' + h_dec
    try:
        ascii_dec = bytes.fromhex(h_dec).decode('latin1')
    except:
        ascii_dec = "ERR"
        
    # 2. Modo Base-9 Biyectiva (a=1..i=9):
    n_b9 = 0
    for c in p:
        n_b9 = n_b9 * 9 + (ord(c) - ord('a') + 1)
    h_b9 = hex(n_b9)[2:]
    if len(h_b9) % 2 != 0: h_b9 = '0' + h_b9
    try:
        ascii_b9 = bytes.fromhex(h_b9).decode('latin1')
    except:
        ascii_b9 = "ERR"
        
    print(f"Palabra {i} ('{p}', len {len(p)}):")
    print(f"  Base 10 -> Dec: {digits} | Hex: {h_dec} | ASCII: {repr(ascii_dec)}")
    print(f"  Base 9  -> Dec: {n_b9} | Hex: {h_b9} | ASCII: {repr(ascii_b9)}")

