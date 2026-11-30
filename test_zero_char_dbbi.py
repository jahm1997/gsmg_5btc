import binascii

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

print("=== PRUEBA 2: REEMPLAZAR CADA LETRA POR '0' EN BASE 10 (ENCODE_CFOB INVERSO) ===\n")

for zero_char in 'abcdefghi':
    # Mapeo: zero_char -> '0', los demas a su digito 1..9
    mapping = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}
    mapping[zero_char] = '0'
    
    digits = "".join(mapping[c] for c in dbbi)
    n = int(digits)
    h = hex(n)[2:]
    if len(h) % 2 != 0: h = '0' + h
    raw = bytes.fromhex(h)
    
    printable = sum(1 for b in raw if 32 <= b < 127) / len(raw)
    ascii_clean = "".join(chr(b) if 32 <= b < 127 else '.' for b in raw)
    
    print(f"Letra '{zero_char}' = '0': len={len(raw)}B, printable={printable:.2f}")
    print(f"  ASCII: {ascii_clean}")
    print(f"  Hex  : {h[:50]}...")

