import os, sys, hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
from experimento_174_harness import test_candidate, hits

print("=== EXPERIMENTO 176: SHABEF (SHA256) + ENTER (\\n) + ANS TOO ===")

# Las parejas exactas de (Hint, Answer) a lo largo de la historia del puzzle:

pairs = [
    # Pareja 1: Fase 1 (The Seed is Planted -> The Flower Blossoms)
    ("theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
    ("theseedisplantedwhenoppositesattract", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
    ("the seed is planted", "the flower blossoms through what seems to be a concrete surface"),
    ("followthewhiterabbit", "theseedisplanted"),
    ("follow the white rabbit", "the seed is planted"),
    
    # Pareja 2: Poema de 2020 (Roses are white... -> Rabbit's nest / Yellow blue primes)
    ("rosesarewhitebutoftenred", "yellowhasanumberandsodoesblue"),
    ("gobacktothefirstpuzzlepiece", "yellowblueprimes"),
    ("gobacktothefirstpuzzlepiecewithoutfurtherado", "yellowblueprimes"),
    ("gobacktothefirstpuzzlepiece", "rabbitsnest"),
    ("bewarethattherabbitsnestmaycontainawholelotmore", "yellowblueprimes"),
    ("ourfirsthintisyourlastcommand", "anstoo"),
    ("our first hint is your last command", "ans too"),
    ("our first hint is your last command", "answer too"),
    
    # Pareja 3: Decentraland -> SalPhaseIon
    ("hashthetext", "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"),
    ("hashthetext", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
    
    # Pareja 4: Matrix / Merovingio -> Causality
    ("choiceisanillusioncreatedbetweenthosewithpowerandthosewithout", "causality"),
    ("causeandeffect", "causality"),
    
    # Pareja 5: Fase 3.2 (Architect) -> Lucy / Better Half
    ("half", "betterhalf"),
    ("half", "better half"),
    ("theprivatekeysbelongtohalfandbetterhalf", "theyalsoneedfundstolive"),
    ("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"),
    ("1GSMG1", "17ucy1"),
    ("1GSMG1", "17ucy1K"),
    ("jrk", "lucy"),
    ("jork", "lucy"),
    ("wederhelft", "betere helft")
]

cands = set()

def sha256_str(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def sha256_bytes(s):
    return hashlib.sha256(s.encode('utf-8')).digest()

separators = ["", "\n", "\r\n", "enter", " ", ":", "+", "-"]

for hint, ans in pairs:
    # 1. Sin echo (\n interno)
    h_hash = sha256_str(hint)
    a_hash = sha256_str(ans)
    
    # 2. Con echo de Linux (\n interno antes de sha256)
    h_echo_hash = sha256_str(hint + "\n")
    a_echo_hash = sha256_str(ans + "\n")

    for sep in separators:
        # sha256(hint) + sep + sha256(ans)
        cands.add(f"{h_hash}{sep}{a_hash}")
        cands.add(f"{a_hash}{sep}{h_hash}")
        
        # Con hashes generados por echo
        cands.add(f"{h_echo_hash}{sep}{a_echo_hash}")
        cands.add(f"{a_echo_hash}{sep}{h_echo_hash}")

        # Sin sha256 (texto puro unido con enter / \n)
        cands.add(f"{hint}{sep}{ans}")
        cands.add(f"{ans}{sep}{hint}")

    # Hash del conjunto completo
    cands.add(sha256_str(f"{hint}\n{ans}"))
    cands.add(sha256_str(f"{hint}enter{ans}"))
    cands.add(sha256_str(f"{hint}{ans}"))
    
    # Fusión 32 + 32 bytes (los digests binarios directos)
    h_b = sha256_bytes(hint)
    a_b = sha256_bytes(ans)
    cands.add(h_b + a_b) # 64 bytes raw
    cands.add(hashlib.sha256(h_b + a_b).digest()) # 32 bytes raw
    cands.add(hashlib.sha256(h_b + a_b).hexdigest())

    # Fusión topológica "enter" (meter B en medio de A)
    # A partido en 2 (longitud/2), B insertado en medio
    half_len = len(h_hash) // 2
    cands.add(h_hash[:half_len] + a_hash + h_hash[half_len:])
    cands.add(a_hash[:half_len] + h_hash + a_hash[half_len:])

print(f"Total de candidatos generados para el pipeline shabef+enter+anstoo: {len(cands)}")

for c in cands:
    test_candidate(c, "shabef_enter_anstoo")

print(f"Batería terminada. Total hits válidos: {len(hits)}")

