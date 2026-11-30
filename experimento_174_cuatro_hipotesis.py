import os, sys, base64, hashlib, itertools
from PIL import Image
import numpy as np

# Import harness
sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
from experimento_174_harness import test_candidate, hits

print("=== INICIANDO EXPERIMENTO 174: LAS 4 HIPÓTESIS CONCEPTUALES ===")

# =========================================================================
# HIPÓTESIS 1: El Secreto Personal ("Close Friends" + "Better Half")
# =========================================================================
print("\n--- Ejecutando Hipótesis 1: El Secreto Personal ---")
cands_h1 = set()

names = [
    "jrk", "sowut", "jrkbgrt", "jork", "bogart", "jorkbogart", "jork bogart",
    "lucy", "lucy bogart", "lucybogart", "lucy and jork", "jork and lucy",
    "jrk and lucy", "lucy and jrk", "half and better half", "halfandbetterhalf",
    "better half", "betterhalf", "the better half", "thebetterhalf",
    "neo", "trinity", "neo and trinity", "neoandtrinity",
    "jacque", "roxanne", "jacquefresco", "roxannemeadows",
    "alice", "bob", "alice and bob", "aliceandbob",
    "fuxi", "nuwa", "fuxi and nuwa", "fuxinuwa",
    "salvation", "salphaseion", "alpha and zion", "alphaandzion",
    "ciao bella", "ciaobella", "the one", "theone", "the seed is planted",
    "theseedisplanted"
]

for n in names:
    cands_h1.add(n)
    cands_h1.add(n.replace(" ", ""))
    cands_h1.add(n.upper())
    cands_h1.add(n.title())

# Cruce con frases de Phase 3.2
phase32_tokens = ["thematrixhasyou", "oneforone", "fourforone", "1141", "fubcdora"]
for n in ["lucy", "betterhalf", "jrk", "jork"]:
    for tok in phase32_tokens:
        cands_h1.add(f"{n}+{tok}")
        cands_h1.add(f"{tok}+{n}")
        cands_h1.add(f"{n}{tok}")
        cands_h1.add(f"{tok}{n}")

# Addresses
addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
cands_h1.add(f"{addr1}+{addr2}")
cands_h1.add(f"{addr2}+{addr1}")
cands_h1.add(f"{addr1}{addr2}")
cands_h1.add(f"{addr2}{addr1}")
cands_h1.add(f"1GSMG1+17ucy1")
cands_h1.add(f"17ucy1+1GSMG1")

for c in cands_h1:
    test_candidate(c, "H1_secreto_personal")

print(f"Probados {len(cands_h1)} candidatos en Hipótesis 1.")

# =========================================================================
# HIPÓTESIS 2: La Píldora Púrpura (Fusión XOR / Intercalado / Zip)
# =========================================================================
print("\n--- Ejecutando Hipótesis 2: Fusión Píldora Púrpura ---")
cands_h2 = set()

tail_64 = "xcpkwgbnchzfgvbrtdfvsdxfvcfvgtrgbgfvsdfvbfdswrefvbgytfvdcxzsawetgred"
half1 = tail_64[:32]
half2 = tail_64[32:64]

# 1. Intercalado / Zip de caracteres
zip_direct = "".join(a + b for a, b in zip(half1, half2))
zip_rev = "".join(a + b for a, b in zip(half1, half2[::-1]))
zip_mirror = "".join(a + b for a, b in zip(half1[::-1], half2))
cands_h2.add(zip_direct)
cands_h2.add(zip_rev)
cands_h2.add(zip_mirror)

# 2. Intercalado de las dos direcciones Bitcoin
zip_addrs = "".join(a + b for a, b in zip(addr1, addr2))
zip_addrs_rev = "".join(a + b for a, b in zip(addr1, addr2[::-1]))
cands_h2.add(zip_addrs)
cands_h2.add(zip_addrs_rev)

# 3. Operación XOR byte a byte
xor_halves = bytes(a ^ b for a, b in zip(half1.encode(), half2.encode()))
cands_h2.add(xor_halves)
cands_h2.add(xor_halves.hex())

# XOR de los SHA256 de ambas mitades
h1_sha = hashlib.sha256(half1.encode()).digest()
h2_sha = hashlib.sha256(half2.encode()).digest()
xor_sha = bytes(a ^ b for a, b in zip(h1_sha, h2_sha))
cands_h2.add(xor_sha)
cands_h2.add(xor_sha.hex())

# XOR de los SHA256 de las direcciones
a1_sha = hashlib.sha256(addr1.encode()).digest()
a2_sha = hashlib.sha256(addr2.encode()).digest()
xor_a_sha = bytes(a ^ b for a, b in zip(a1_sha, a2_sha))
cands_h2.add(xor_a_sha)
cands_h2.add(xor_a_sha.hex())

# 4. Primos amarillos y azules fusionados
blue_primes = [7, 23, 31, 47, 103, 127]
yellow_primes = [71, 79, 151, 167, 191]
# Zip de los primeros 5 primos de cada color
zip_primes = "".join(f"{b}{y}" for b, y in zip(blue_primes[:5], yellow_primes))
cands_h2.add(zip_primes)
cands_h2.add("".join(str(p) for p in sorted(blue_primes + yellow_primes)))
cands_h2.add(f"{sum(blue_primes)}{sum(yellow_primes)}")
cands_h2.add(f"{sum(yellow_primes)}{sum(blue_primes)}")
cands_h2.add(str(sum(blue_primes + yellow_primes))) # 997

for c in cands_h2:
    test_candidate(c, "H2_pildora_purpura_fusion")

print(f"Probados {len(cands_h2)} candidatos en Hipótesis 2.")

# =========================================================================
# HIPÓTESIS 3: "Our first hint is your last command"
# =========================================================================
print("\n--- Ejecutando Hipótesis 3: First Hint is Your Last Command ---")
cands_h3 = set()

h1_poem = "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush."
poem_clean = "".join(c for c in h1_poem.lower() if c.isalnum())
cands_h3.add(h1_poem)
cands_h3.add(poem_clean)

# Comandos imperativos dentro del poema
commands = [
    "gobacktothefirstpuzzlepiece",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "theseedisplanted",
    "followthewhiterabbit",
    "entertherabbithole",
    "hashthetext"
]
for cmd in commands:
    cands_h3.add(cmd)
    cands_h3.add(cmd.upper())

# Combinación con "anstoo" (del texto de SalPhaseIon: "shabef our first hint is your last command ... shabef anstoo")
for cmd in commands:
    cands_h3.add(f"{cmd}anstoo")
    cands_h3.add(f"anstoo{cmd}")
    cands_h3.add(f"{cmd} anstoo")
    cands_h3.add(f"anstoo {cmd}")

# Beaufort / Vigenere de tail_64 con clave del poema
# In Phase 3.2, key was THEMATRIXHASYOU
def beaufort_dec(ct, key):
    res = []
    klen = len(key)
    for i, c in enumerate(ct):
        if c.isalpha():
            k = key[i % klen].lower()
            val = (ord(k) - ord(c.lower())) % 26
            res.append(chr(ord('a') + val))
        else:
            res.append(c)
    return "".join(res)

for k in ["THEMATRIXHASYOU", "RABBIT", "DUCK", "YINYANG", "COSMICDUALITY", "LUCY"]:
    b_pt = beaufort_dec(tail_64, k)
    cands_h3.add(b_pt)

# Inversión de bits y bytes sobre tail_64 (como en H8)
t_bytes = tail_64.encode()
rev_bytes = t_bytes[::-1]
cands_h3.add(rev_bytes)
cands_h3.add(rev_bytes.decode('latin1'))

for c in cands_h3:
    test_candidate(c, "H3_first_hint_last_command")

print(f"Probados {len(cands_h3)} candidatos en Hipótesis 3.")

# =========================================================================
# HIPÓTESIS 4: Especificidad de Cosmic Duality (1991)
# =========================================================================
print("\n--- Ejecutando Hipótesis 4: Cosmic Duality (Time-Life 1991) ---")
cands_h4 = set()

book_strings = [
    "Cosmic Duality", "cosmicduality", "CosmicDuality",
    "Mysteries of the Unknown", "mysteriesoftheunknown",
    "Time-Life Books", "timelife", "Time Life",
    "080947535X", "9780809475353", "0-8094-7535-X",
    "BL65.C8 C67 1991", "BL65C8C671991",
    "The Primal Division", "theprimaldivision",
    "Forces in the Balance", "forcesinthebalance",
    "Dance of the Opposites", "danceoftheopposites",
    "Light and Dark", "lightanddark",
    "The Two Who Are One", "thetwowhoareone",
    "Fuxi and Nuwa", "fuxiandnuwa",
    "Sun and Moon", "sunandmoon",
    "A world of opposing forces", "aworldofopposingforces"
]

for b in book_strings:
    cands_h4.add(b)
    cands_h4.add(b.lower())
    cands_h4.add(b.upper())
    cands_h4.add(b.replace(" ", ""))

# Cruce de Cosmic Duality con SalPhaseIon
for b in ["cosmicduality", "theprimaldivision", "forcesinthebalance", "danceoftheopposites"]:
    for tok in ["salphaseion", "salvation", "yinyang", "tail64", "betterhalf"]:
        cands_h4.add(f"{b}+{tok}")
        cands_h4.add(f"{tok}+{b}")
        cands_h4.add(f"{b}{tok}")

for c in cands_h4:
    test_candidate(c, "H4_cosmic_duality_book")

print(f"Probados {len(cands_h4)} candidatos en Hipótesis 4.")

print(f"\n==========================================")
print(f"TOTAL HITS VÁLIDOS ENCONTRADOS: {len(hits)}")
if hits:
    for h, pt in hits:
        print(f"  {h}")
        print(f"  --> {pt}")
else:
    print("Ninguna combinación abrió los oráculos con texto en inglés legible ni clave WIF.")

