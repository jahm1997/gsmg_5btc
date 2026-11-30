with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    import json
    soup = json.load(f)

dbbi = soup["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

diff = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff[27:]

print("tail_64 (len=64):", tail_64)

# Test Vigenere, Beaufort, Variant Beaufort with keys:
# "salapjgs", "salapjgsuusee", "FUBCDORA", "NGKYMVPS", "sorertci"

keys = ["salapjgs", "salapjgsuusee", "FUBCDORA", "NGKYMVPS", "sorertci", "sorertcicoukm"]

for k in keys:
    k_clean = k.lower().replace(".", "")
    L = len(k_clean)
    
    # Vigenere: P = (C - K) mod 26
    vig = "".join(chr(ord('a') + (ord(c) - ord(k_clean[i % L])) % 26) for i, c in enumerate(tail_64))
    
    # Beaufort: P = (K - C) mod 26
    beaf = "".join(chr(ord('a') + (ord(k_clean[i % L]) - ord(c)) % 26) for i, c in enumerate(tail_64))
    
    # Variant Beaufort: P = (C + K) mod 26
    vbeaf = "".join(chr(ord('a') + (ord(c) - ord('a') + ord(k_clean[i % L]) - ord('a')) % 26) for i, c in enumerate(tail_64))
    
    print(f"\n--- Key: '{k}' ---")
    print(f"Vigenere (first 64): {vig}")
    print(f"Beaufort (first 64): {beaf}")
    print(f"VarBeaf  (first 64): {vbeaf}")
