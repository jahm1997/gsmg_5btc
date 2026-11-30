import os, sys, hashlib, base64, itertools
from pathlib import Path

# Add puzzle dir to sys.path
sys.path.insert(0, str(Path.cwd()))
import gsmg_oracle

# Load ct_salphaseion
salph_raw = Path('ct_salphaseion.txt').read_bytes()
b64_clean = b"".join(salph_raw.split())
salph_ct = base64.b64decode(b64_clean)
assert salph_ct.startswith(b"Salted__")
print(f"Loaded ct_salphaseion: {len(salph_ct)} bytes (Salt: {salph_ct[8:16].hex()}, CT: {len(salph_ct)-16} bytes)")

# Collect all primary ingredients
poema_lines = [
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "roses are white but often red",
    "Yellow has a number and so does Blue.",
    "Yellow has a number and so does Blue",
    "yellow has a number and so does blue",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "go back to the first puzzle piece without further ado",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "It might have shown you only one door",
    "beware that the rabbits nest may contain a whole lot more",
    "Hush hush.",
    "Hush hush",
    "hush hush",
    "without further ado",
    "withoutfurtherado",
    "follow the white rabbit",
    "Follow the white rabbit",
    "follow the white rabbit.",
    "Follow the white rabbit.",
    "followthewhiterabbit",
]

payloads_fase0 = [
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    "610876654997879",
    "8108108736759668",
    "6108766549978798108108736759668",
    "479484",
    "484479",
    "479",
    "484",
    "5",
    "5 BTC",
    "5btc",
    "theseed",
    "the seed",
    "planted",
    "the rabbits nest",
    "rabbits nest",
    "rabbitsnest",
    "rabbit",
]

comandos_y_hashes = [
    "HASHTHETEXT",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "https://gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
]

tokens_sopa = [
    "thispassword",
    "enter",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    "ciaobellao",
    "ciao bella o",
    "return to the source codes",
    "reinserting the prime basics",
    "salvation",
    "salphation",
    "salphaseion",
    "yinyang",
    "yin yang",
    "anstoo",
    "ans too",
    "answer too",
    "answertoo",
    "1nst00",
    "anst00",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
]

# Build comprehensive candidate pool
candidatos_set = set()

# 1. Direct items
for lst in [poema_lines, payloads_fase0, comandos_y_hashes, tokens_sopa]:
    for item in lst:
        candidatos_set.add(item)
        candidatos_set.add(item.lower())
        candidatos_set.add(item.upper())
        candidatos_set.add(item.replace(" ", ""))

# 2. SHA-256 transformations of direct items
sha_set = set()
for s in list(candidatos_set):
    h = hashlib.sha256(s.encode('utf-8')).hexdigest()
    sha_set.add(h)
    h_nl = hashlib.sha256((s + "\n").encode('utf-8')).hexdigest()
    sha_set.add(h_nl)
    # double sha
    h2 = hashlib.sha256(h.encode('ascii')).hexdigest()
    sha_set.add(h2)

candidatos_set.update(sha_set)

# 3. Terminal pairs: (command / hint) + (enter / sep) + (answer)
# Hints / commands:
cmds = [
    "HASHTHETEXT", "hashthetext",
    "theseedisplanted", "gsmg.io/theseedisplanted",
    "follow the white rabbit", "followthewhiterabbit",
    "Roses are White but often Red", "roses are white but often red",
    "Go back to the first puzzle piece without further ado",
    "without further ado", "withoutfurtherado",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "thispassword",
]
# Answers:
answers = [
    "theseedisplanted",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "479484", "484479",
    "6108766549978798108108736759668",
    "salvation", "Salvation", "salphation", "yinyang",
    "thispassword",
    "anstoo", "1nst00", "answer too",
]

for c in cmds:
    for a in answers:
        sha_c = hashlib.sha256(c.encode('utf-8')).hexdigest()
        sha_a = hashlib.sha256(a.encode('utf-8')).hexdigest()
        for sep in ["", " ", "\n", ":", "enter"]:
            candidatos_set.add(f"{c}{sep}{a}")
            candidatos_set.add(f"{a}{sep}{c}")
            candidatos_set.add(f"{sha_c}{sep}{sha_a}")
            candidatos_set.add(f"{sha_c}{sep}{a}")
            candidatos_set.add(f"{c}{sep}{sha_a}")
            # sha of combination
            comb = f"{c}{sep}{a}".encode('utf-8')
            candidatos_set.add(hashlib.sha256(comb).hexdigest())

print(f"Total candidate passphrases generated: {len(candidatos_set)}")

# Run evaluation on ct_salphaseion
hits = []
evaluated = 0
for cand in candidatos_set:
    pw_bytes = cand.encode('utf-8')
    for md in ['sha256', 'md5']:
        evaluated += 1
        res = gsmg_oracle.evaluar_candidato_aes(salph_ct, pw_bytes, md=md)
        if res is not None:
            # Check if printable streak >= 16 or SECP256K1 or C22
            r = res.get('racha', 0)
            tipo = res.get('tipo', '')
            pt = res.get('pt', b'')
            # Filter out single-byte pad noise with random bytes
            if r >= 16 or tipo in ('SECP256K1_HIT', 'C22_SALVATION') or b'salvation' in pt.lower() or b'yinyang' in pt.lower():
                hits.append((cand, md, res))
                print(f"\n[!!! POSIBLE HIT !!!] cand='{cand[:40]}' md={md} tipo={tipo} racha={r}")
                print(f"Plaintext: {pt}")

print(f"\nTotal evaluations executed: {evaluated}")
print(f"Total structural hits found: {len(hits)}")
