import json

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
faed = json.load(open('puzzles/gsmg_5btc/bloques_salphaseion.json'))['faed']

primes = set('bceg') # 2, 3, 5, 7

bacon_dict = {
    "00000": "a", "00001": "b", "00010": "c", "00011": "d", "00100": "e",
    "00101": "f", "00110": "g", "00111": "h", "01000": "i", "01001": "k",
    "01010": "l", "01011": "m", "01100": "n", "01101": "o", "01110": "p",
    "01111": "q", "10000": "r", "10001": "s", "10010": "t", "10011": "u",
    "10100": "w", "10101": "x", "10110": "y", "10111": "z"
}

b64_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

print("=================================================================")
print("=== PRUEBA 1A: MAPA BINARIO PRIMO(1) VS NO-PRIMO(0) EN DBBI ===")
print("=================================================================")
for inv in [False, True]:
    # inv=False: Primos (bceg) = 1, No-primos = 0
    # inv=True:  Primos (bceg) = 0, No-primos = 1
    bits = ''.join(('1' if (c in primes) ^ inv else '0') for c in dbbi)
    print(f"\n--- DBBI (Inv={inv}, Primos={'0' if inv else '1'}) ---")
    print(f"Bits ({len(bits)}):\n{bits}")
    
    # 5-bit (A1Z26 / Bacon)
    chars_5 = [int(bits[i:i+5], 2) for i in range(0, len(bits) - 4, 5)]
    s_a1z26 = ''.join(chr(ord('a') + x - 1) if 1 <= x <= 26 else '_' for x in chars_5)
    s_bacon = ''.join(bacon_dict.get(bits[i:i+5], '?') for i in range(0, len(bits) - 4, 5))
    print(f"5-bit A1Z26: {s_a1z26}")
    print(f"5-bit Bacon: {s_bacon}")
    
    # 6-bit (Base64)
    chars_6 = [int(bits[i:i+6], 2) for i in range(0, len(bits) - 5, 6)]
    s_b64 = ''.join(b64_chars[x] for x in chars_6)
    print(f"6-bit Base64: {s_b64}")
    
    # 7-bit (ASCII)
    chars_7 = [int(bits[i:i+7], 2) for i in range(0, len(bits) - 6, 7)]
    s_7 = ''.join(chr(x) if 32 <= x <= 126 else f'\\x{x:02x}' for x in chars_7)
    print(f"7-bit ASCII: {s_7}")
    
    # 8-bit (Bytes)
    chars_8 = [int(bits[i:i+8], 2) for i in range(0, len(bits) - 7, 8)]
    s_8 = ''.join(chr(x) if 32 <= x <= 126 else '.' for x in chars_8)
    hex_8 = bytes(chars_8).hex()
    print(f"8-bit ASCII: {s_8} | Hex: {hex_8}")

print("\n=================================================================")
print("=== PRUEBA 1B: MAPA BINARIO PRIMO(1) VS NO-PRIMO(0) EN FAED ===")
print("=================================================================")
for inv in [False, True]:
    bits = ''.join(('1' if (c in primes) ^ inv else '0') for c in faed)
    print(f"\n--- FAED (Inv={inv}, Primos={'0' if inv else '1'}) ---")
    print(f"Total bits: {len(bits)} (divisible por 5: {len(bits)%5==0}, por 6: {len(bits)%6==0})")
    
    # 5-bit (114 caracteres exactos)
    chars_5 = [int(bits[i:i+5], 2) for i in range(0, len(bits), 5)]
    s_a1z26 = ''.join(chr(ord('a') + x - 1) if 1 <= x <= 26 else '_' for x in chars_5)
    s_bacon = ''.join(bacon_dict.get(bits[i:i+5], '?') for i in range(0, len(bits), 5))
    print(f"5-bit A1Z26 (114 chars):\n{s_a1z26}")
    print(f"5-bit Bacon (114 chars):\n{s_bacon}")
    
    # 6-bit (95 caracteres exactos)
    chars_6 = [int(bits[i:i+6], 2) for i in range(0, len(bits), 6)]
    s_b64 = ''.join(b64_chars[x] for x in chars_6)
    print(f"6-bit Base64 (95 chars):\n{s_b64}")
    
    # 8-bit (71 bytes)
    chars_8 = [int(bits[i:i+8], 2) for i in range(0, len(bits) - 7, 8)]
    s_8 = ''.join(chr(x) if 32 <= x <= 126 else '.' for x in chars_8)
    hex_8 = bytes(chars_8).hex()
    print(f"8-bit ASCII (71 chars): {s_8[:70]}")
    print(f"8-bit Hex: {hex_8[:70]}...")

