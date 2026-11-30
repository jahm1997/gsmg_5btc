import os
import json

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    bloques = json.load(f)

faed = bloques['faed']
dbbi = bloques['dbbi']
M91_real = 'INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE'

vowels = {'a', 'e', 'i'}
b1 = "".join('1' if ch in vowels else '0' for ch in faed)
chunks = [b1[i:i+5] for i in range(0, len(b1), 5)]
val_5bit = [int(c, 2) for c in chunks] # 114 valores (0..31)

print(f"Total valores 5-bit: {len(val_5bit)}")

# Probar Vigenere / Sustitucion con varias claves mod 26 y mod 32
keys_to_test = [
    ("M91", M91_real),
    ("dbbi", dbbi),
    ("ourfirsthintisyourlastcommand", "ourfirsthintisyourlastcommand"),
    ("fourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand"),
    ("RosesAreWhite", "RosesareWhitebutoftenRedYellowhasanumberandsooesBlue"),
    ("youwondeskseeds", "youwonquitfeaddeskseeds"),
    ("thispassword", "thispassword"),
    ("lastwordsbeforearchichoice", "lastwordsbeforearchichoice")
]

for kname, kval in keys_to_test:
    k_nums = [ord(c.lower()) - ord('a') for c in kval if c.isalpha()]
    
    # Mod 26 (restando y sumando)
    dec_sub26 = "".join(chr(ord('a') + (v - k_nums[i % len(k_nums)]) % 26) for i, v in enumerate(val_5bit))
    dec_add26 = "".join(chr(ord('a') + (v + k_nums[i % len(k_nums)]) % 26) for i, v in enumerate(val_5bit))
    
    # Mod 32 (XOR y suma/resta)
    dec_xor32 = "".join(chr(ord('a') + ((v ^ k_nums[i % len(k_nums)]) % 26)) for i, v in enumerate(val_5bit))
    
    print(f"\n--- Clave: {kname} ---")
    print(f"Sub mod 26: {dec_sub26[:50]}...")
    print(f"Add mod 26: {dec_add26[:50]}...")
    print(f"XOR mod 32: {dec_xor32[:50]}...")
    
    # Buscar palabras en ingles comunes
    for target in ["the", "btc", "key", "half", "fund", "live", "seed", "desk", "quit", "won", "pass"]:
        if target in dec_sub26:
            idx = dec_sub26.index(target)
            print(f"  [HIT sub26] '{target}' en idx {idx}: {dec_sub26[max(0, idx-5):idx+15]}")
        if target in dec_add26:
            idx = dec_add26.index(target)
            print(f"  [HIT add26] '{target}' en idx {idx}: {dec_add26[max(0, idx-5):idx+15]}")
        if target in dec_xor32:
            idx = dec_xor32.index(target)
            print(f"  [HIT xor32] '{target}' en idx {idx}: {dec_xor32[max(0, idx-5):idx+15]}")


