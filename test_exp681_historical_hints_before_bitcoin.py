"""
Exp 681: Auditoría de Pistas Históricas Previas a Bitcoin ("Sin esto Bitcoin no existiría")
como candidatos a 'our_first_hint' y Llaves de Straddling Checkerboard
"""
import base64
import hashlib
import json
from pathlib import Path
from gsmg_oracle import (
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    openssl_kdf,
    decrypt_aes_cbc,
    unpad_pkcs7,
    racha_imprimible,
    HASH160_HALF,
    HASH160_LUCY,
)

BASE_DIR = Path("puzzles/gsmg_5btc")

# Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

# Compilación exhaustiva de candidatos históricos ("sin esto Bitcoin no existiría"):
historical_candidates = [
    # 1. RPOW (Reusable Proofs of Work - Hal Finney 2004)
    "rpow",
    "RPOW",
    "reusable proofs of work",
    "reusable proof of work",
    "reusableproofofwork",
    "reusableproofsofwork",
    "rpow.net",
    "http://rpow.net",
    
    # 2. Hashcash (Adam Back 1997)
    "hashcash",
    "HASHCASH",
    "proof of work",
    "proofofwork",
    "proof-of-work",
    
    # 3. B-money (Wei Dai 1998)
    "b-money",
    "bmoney",
    "b money",
    "weidai",
    "wei dai",
    
    # 4. Bit Gold (Nick Szabo 1998)
    "bit gold",
    "bitgold",
    "nickszabo",
    "nick szabo",
    
    # 5. PGP 2.0 (Phil Zimmermann & Hal Finney 1991)
    "pgp",
    "PGP",
    "pretty good privacy",
    "prettygoodprivacy",
    "pgp 2.0",
    "pgp2.0",
    "1991",
    "phil zimmermann",
    
    # 6. The Genesis Block & The Times
    "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    "The Times 03/Jan/2009",
    "Chancellor on brink of second bailout for banks",
    "chancellor on brink of second bailout for banks",
    "genesis",
    "genesis block",
    "block 0",
    "block0",
    "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f",
    
    # 7. Bitcoin Whitepaper (Satoshi Nakamoto 31 Oct 2008)
    "Bitcoin: A Peer-to-Peer Electronic Cash System",
    "A Peer-to-Peer Electronic Cash System",
    "bitcoin a peer to peer electronic cash system",
    "peer-to-peer electronic cash system",
    "electronic cash",
    "satoshinakamoto",
    "satoshi nakamoto",
    "satoshi",
    "cryptography mailing list",
    "metzdowd",
    "metzdowd.com",
    
    # 8. Hal Finney's first reactions to Satoshi (Nov 2008)
    "Bitcoin seems to be a very promising idea",
    "bitcoin seems to be a very promising idea",
    "very promising idea",
    "promising idea",
    
    # 9. David Chaum & DigiCash (1982/1989)
    "david chaum",
    "davidchaum",
    "digicash",
    "ecash",
    "blind signatures",
    
    # 10. Merkle Trees (Ralph Merkle 1979)
    "ralph merkle",
    "merkle",
    "merkle tree",
    "merkletree",
    
    # 11. Cypherpunks & Privacy
    "cypherpunks write code",
    "cypherpunk",
    "cypherpunks",
    "a cypherpunk's manifesto",
    "eric hughes",
    "timothy c may",
    "crypto anarchy manifesto",
    
    # 12. Frases icónicas de Hal Finney
    "Running bitcoin",
    "running bitcoin",
    "runningbitcoin",
    "The computer can be used as a tool to liberate and protect people",
    "the computer can be used as a tool to liberate and protect people",
    "Running Bitcoin",
]

print(f"Total candidatos históricos compilados: {len(historical_candidates)}")

candidatos = []

for cand in historical_candidates:
    # shabef(cand) = sha256(cand)
    c_bytes = cand.encode("utf-8")
    h_hex = hashlib.sha256(c_bytes).hexdigest()
    h_bytes = hashlib.sha256(c_bytes).digest()
    
    candidatos.append((f"hist_raw_{cand[:15]}", cand))
    candidatos.append((f"hist_sha256hex_{cand[:15]}", h_hex))
    candidatos.append((f"hist_sha256raw_{cand[:15]}", h_bytes))
    
    # Combinado con "our first hint"
    candidatos.append((f"our_hint_plus_{cand[:10]}", f"ourfirsthint{cand}"))
    candidatos.append((f"sha_our_hint_{cand[:10]}", hashlib.sha256(f"ourfirsthint{cand}".encode()).hexdigest()))

print(f"Total variantes generadas: {len(candidatos)}")

# Evaluar sobre ct_salph y ct_trail
ops = 0
hits = []
for desc, cand in candidatos:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand
    forms = [
        ("raw", cand_bytes),
        ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_bytes).digest()),
        ("md5_hex", hashlib.md5(cand_bytes).hexdigest().encode("ascii")),
    ]
    for fname, fbytes in forms:
        for md in ["sha256", "md5"]:
            ops += 2
            r1 = evaluar_candidato_aes(ct_trail, fbytes, md=md)
            if r1 is not None and (r1.get("tipo") in ("ascii", "hex64", "wif") or r1.get("racha", 0) > 40):
                hits.append((desc, fname, md, "trailing", r1))
            r2 = evaluar_candidato_aes(ct_salph, fbytes, md=md)
            if r2 is not None and (r2.get("tipo") in ("ascii", "hex64", "wif") or r2.get("racha", 0) > 40):
                hits.append((desc, fname, md, "salphaseion", r2))

print(f"\nOperaciones AES evaluadas: {ops}")
print(f"Hits de calidad encontrados: {len(hits)}")
for h in hits:
    print("HIT:", h)
