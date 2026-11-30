import os
import json
import hashlib

print("=" * 80)
print("TEST RIGUROSO: DESCIFRADO POLIALFABETICO DE FAED (114 SIMBOLOS) CON DIRECTIVAS")
print("=" * 80)

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# 1. Cargar bloques
with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    bloques = json.load(f)

faed = bloques['faed'] # 570 chars
vowels = {'a', 'e', 'i'}

# 114 símbolos de 5 bits
b1 = "".join('1' if ch in vowels else '0' for ch in faed)
chunks = [b1[i:i+5] for i in range(0, len(b1), 5)]
val_5bit = [int(c, 2) for c in chunks] # 114 enteros en [0..31]

# Cargar lista BIP39
wordlist_path = os.path.join(base_dir, 'wordlist_bip39.txt')
bip39_words = set()
bip39_list = []
if os.path.exists(wordlist_path):
    with open(wordlist_path, 'r') as f:
        for line in f:
            w = line.strip().lower()
            if w:
                bip39_words.add(w)
                bip39_list.append(w)
    print(f"Diccionario BIP39 cargado: {len(bip39_words)} palabras.")
else:
    print("ALERTA: wordlist_bip39.txt no encontrado.")

# Target Wallets
TARGET_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
HASH160_HALF = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
HASH160_LUCY = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

# Claves candidatas de la directiva
keys = [
    "quit",
    "desk",
    "seeds",
    "youwon",
    "thispassword",
    "youwonquitdeskseeds",
    "youwondesk",
    "quitdesk",
    "fead",
    "faed",
    "ourfirsthintisyourlastcommand",
    "lastcommand",
    "theone",
    "ciaobella"
]

# Probar descifrado sobre val_5bit con cada clave
# Variantes de operacion:
# 1. Vigenere clasico mod 26: (v - k) % 26
# 2. Beaufort mod 26: (k - v) % 26
# 3. Suma mod 26: (v + k) % 26
# 4. XOR mod 32: v ^ (k % 32)
# 5. Resta mod 32: (v - k) % 32
# 6. Suma mod 32: (v + k) % 32

def analizar_resultado_texto(txt, orig):
    # Buscar secuencias de palabras BIP39
    words = txt.split()
    bip_count = sum(1 for w in words if w in bip39_words)
    if bip_count >= 3:
        print(f"  [POTENCIAL BIP39] {orig} -> {txt[:60]} (coincidencias: {bip_count})")
        return True
    return False

print("\n--- EJECUTANDO PRUEBAS POLIALFABETICAS ---")
hits = 0

for k in keys:
    k_nums = [ord(c) - ord('a') for c in k.lower() if 'a' <= c <= 'z']
    if not k_nums:
        continue
    L = len(k_nums)
    
    # Mod 26
    v_sub26 = "".join(chr(ord('a') + (v - k_nums[i % L]) % 26) for i, v in enumerate(val_5bit))
    v_beau26 = "".join(chr(ord('a') + (k_nums[i % L] - v) % 26) for i, v in enumerate(val_5bit))
    v_add26 = "".join(chr(ord('a') + (v + k_nums[i % L]) % 26) for i, v in enumerate(val_5bit))
    
    # Mod 32
    v_xor32 = [(v ^ (k_nums[i % L] % 32)) for i, v in enumerate(val_5bit)]
    v_sub32 = [((v - k_nums[i % L]) % 32) for i, v in enumerate(val_5bit)]
    v_add32 = [((v + k_nums[i % L]) % 32) for i, v in enumerate(val_5bit)]
    
    # Comprobar textos mod 26
    for name, txt in [('Sub26', v_sub26), ('Beaufort26', v_beau26), ('Add26', v_add26)]:
        # Calcular Indice de Coincidencia (IC)
        counts = {}
        for ch in txt:
            counts[ch] = counts.get(ch, 0) + 1
        n = len(txt)
        ic = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1)) if n > 1 else 0
        
        # Si IC > 0.055 o contiene palabras claves en ingles
        keywords = ['seed', 'desk', 'quit', 'btc', 'private', 'key', 'half', 'wallet', 'bitcoin']
        found_kw = [kw for kw in keywords if kw in txt]
        
        if ic >= 0.060 or len(found_kw) >= 2:
            print(f"[{k}] {name} (IC={ic:.4f}, KW={found_kw}): {txt[:60]}...")
            hits += 1

# Probar si val_5bit directo mapea a indices BIP39
# 114 valores de 5 bits: si agrupamos de a 11 bits (11 bits = 2048 palabras BIP39)
# 114 * 5 = 570 bits. 570 / 11 = 51 palabras con 9 bits de resto.
# O 12 palabras = 132 bits, 24 palabras = 264 bits.
print("\n--- PRUEBA DE AGRUPACION DE 11 BITS (INDICES BIP39 DIRECTOS) ---")
bitstream = "".join(chunks) # 570 bits
for offset in range(11):
    sub_bits = bitstream[offset:]
    palabras_candidatas = []
    for i in range(0, len(sub_bits) - 10, 11):
        idx = int(sub_bits[i:i+11], 2)
        if idx < len(bip39_list):
            palabras_candidatas.append(bip39_list[idx])
        else:
            palabras_candidatas.append("???")
    # Mostrar primeros 12 de cada offset
    print(f"Offset {offset:2d} (primeras 12 palabras): {' '.join(palabras_candidatas[:12])}")

print("\n" + "=" * 80)
print(f"TOTAL HITS SIGNIFICATIVOS ENCONTRADOS: {hits}")
print("=" * 80)

