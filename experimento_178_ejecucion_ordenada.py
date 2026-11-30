import os, sys, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Load targets
targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode('utf-8') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def sha256_hex(s):
    if isinstance(s, str): s = s.encode('utf-8')
    return hashlib.sha256(s).hexdigest()

def sha256_bytes(s):
    if isinstance(s, str): s = s.encode('utf-8')
    return hashlib.sha256(s).digest()

hits_found = []

def check_plain(pt, cand_desc, target_name):
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
        clean = pt[:-pad]
        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
        ratio = printable / len(clean) if clean else 0
        if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clean:
            print(f"!!! HIT REAL en {target_name}! Ratio: {ratio:.1%}")
            print(f"    Desc: {cand_desc}")
            print(f"    Plaintext ({len(clean)} bytes): {clean}")
            hits_found.append((target_name, cand_desc, clean))
            return True
    return False

# =========================================================================
# DEFINICIÓN DE CANDIDATOS: HINT y ANS
# =========================================================================

# CONJUNTO A: HINTS ("our first hint is your last command")
hints = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "Roses are White but often Red. Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "followthewhiterabbit",
    "follow the white rabbit",
    "theseedisplanted",
    "the seed is planted",
    "theseedisplantedwhenoppositesattract",
    "HASHTHETEXT",
    "hashthetext",
    "thispassword",
    "lastwordsbeforearchichoice"
]

# CONJUNTO B: ANSWERS ("ans too")
answers = [
    # 1. Primos amarillos y azules
    "yellowblueprimes",
    "659338", "338659", "659 338", "338 659",
    "997", "321",
    "7179151167191", "7233147103127",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "[71,79,151,167,191]", "[7,23,31,47,103,127]",
    
    # 2. El nido del conejo y celdas
    "rabbitsnest", "the rabbits nest", "therabbitsnest",
    "difc", "dfci", "difcidb",
    "4963", "4639", "4963942",
    "2278", "7822",
    
    # 3. La segunda puerta
    "seconddoor", "second door", "anotherdoor", "another door",
    "thereisanotherdoor",
    
    # 4. Respuestas canónicas de fases previas
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "causality",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "matrixsumlist",
    "yinyang", "yingyang",
    "PLAAN", "plaan", "PLAN", "plan",
    
    # 5. La pareja / Better Half
    "betterhalf", "better half", "lucy", "Lucy", "17ucy1",
    "wederhelft", "betere helft", "halfandbetterhalf"
]

print(f"Total hints: {len(hints)} | Total answers: {len(answers)}")

# =========================================================================
# TEST 1: EVP Passphrase Combinations (MD5 y SHA256)
# =========================================================================
print("\n--- Ejecutando Test 1: EVP Passphrases ---")
tested_evp = 0

for h in hints:
    for a in answers:
        h_hex = sha256_hex(h)
        a_hex = sha256_hex(a)
        h_echo_hex = sha256_hex(h + "\n")
        a_echo_hex = sha256_hex(a + "\n")
        
        cands_to_test = [
            # A. Hashes unidos
            (f"{h_hex}{a_hex}", "h_hex + a_hex"),
            (f"{h_hex}\n{a_hex}", "h_hex + \\n + a_hex"),
            (f"{h_hex}enter{a_hex}", "h_hex + enter + a_hex"),
            (f"{a_hex}{h_hex}", "a_hex + h_hex"),
            (f"{a_hex}\n{h_hex}", "a_hex + \\n + h_hex"),
            
            # Con echo (\n dentro del hash)
            (f"{h_echo_hex}{a_echo_hex}", "echo_h + echo_a"),
            (f"{h_echo_hex}\n{a_echo_hex}", "echo_h + \\n + echo_a"),
            
            # B. Hash del conjunto
            (sha256_hex(f"{h}{a}"), "sha256(h + a)"),
            (sha256_hex(f"{h}\n{a}"), "sha256(h + \\n + a)"),
            (sha256_hex(f"{h}enter{a}"), "sha256(h + enter + a)"),
            
            # C. Solo la respuesta (en todas sus formas)
            (a, "ans literal"),
            (a_hex, "sha256(ans)"),
            (a_echo_hex, "sha256(ans + \\n)"),
            (f"enter{a}", "enter + ans"),
            (f"{a}enter", "ans + enter"),
        ]
        
        for cand_pw, desc in cands_to_test:
            for tname, (salt, ct) in targets.items():
                for md in ("md5", "sha256"):
                    try:
                        k, iv = evp(cand_pw, salt, 32, 16, md)
                        dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                        pt = dec.update(ct) + dec.finalize()
                        check_plain(pt, f"{desc} [EVP {md}]", tname)
                    except Exception:
                        pass
            tested_evp += 1

print(f"Test 1 completado: {tested_evp} combinaciones probadas.")

# =========================================================================
# TEST 2: Raw Key (-K) y Raw IV (-iv) directos desde SHA256
# =========================================================================
print("\n--- Ejecutando Test 2: Raw Key y Raw IV (-K y -iv) ---")
tested_raw = 0

for h in hints:
    for a in answers:
        k1 = sha256_bytes(h) # 32 bytes
        k2 = sha256_bytes(a) # 32 bytes
        
        # Combinaciones de Key y IV:
        # Case A: Key = sha256(h), IV = sha256(a)[:16]
        # Case B: Key = sha256(a), IV = sha256(h)[:16]
        # Case C: Key = sha256(h+a), IV = salt*2
        # Case D: Key = sha256(a), IV = salt*2
        raw_pairs = [
            (k1, k2[:16], "Key=sha(h), IV=sha(a)[:16]"),
            (k2, k1[:16], "Key=sha(a), IV=sha(h)[:16]"),
            (k1, k2[16:], "Key=sha(h), IV=sha(a)[16:]"),
            (k2, k1[16:], "Key=sha(a), IV=sha(h)[16:]"),
        ]
        
        for k, iv, desc in raw_pairs:
            for tname, (salt, ct) in targets.items():
                try:
                    dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    check_plain(pt, desc, tname)
                except Exception:
                    pass
            tested_raw += 1

print(f"Test 2 completado: {tested_raw} pares de Key/IV probados.")

print(f"\n==========================================")
print(f"TOTAL DE HITS VÁLIDOS ENCONTRADOS: {len(hits_found)}")
if hits_found:
    for tname, desc, pt in hits_found:
        print(f"  [{tname}] {desc} -> {pt[:60]}")
