#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 145: Operación Criptográfica Profunda 'shabef our first hint is your last command' + anstoo
Operaciones XOR de hashes de 32 bytes, derivaciones cruzadas, y respuestas previas (anstoo).
"""
import base64
import hashlib
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

first_hints = [
    # 1. Mensaje #225 (primer hint oficial de Telegram)
    ("fh_msg225", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
    # 2. Semilla de Génesis
    ("fh_genesis", "theseedisplanted"),
    # 3. Poema 2020
    ("fh_poem", "Go back to the first puzzle piece without further ado."),
    ("fh_poem_raw", "gobacktothefirstpuzzlepiecewithoutfurtherado"),
    ("fh_rabbitsnest", "beware that the rabbits nest may contain a whole lot more"),
    ("fh_bunnyhunter", "Nice to see you around! Good luck little bunny hunter ;)"),
    ("fh_whiterabbit", "follow the white rabbit"),
]

last_commands = [
    # 1. Clave que abrió la Fase 3.2 (The Architect)
    ("lc_p32_pw_hex", "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"),
    ("lc_ciaobellao", "ciao bella o"),
    ("lc_ciaobellao_raw", "ciaobellao"),
    # 2. Comando Decentraland
    ("lc_hashthetext", "HASHTHETEXT"),
    ("lc_hashthetext_lower", "hashthetext"),
    # 3. Hash de entrada a SalPhaseIon
    ("lc_salph_url_hash", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
    # 4. Mensaje VIC de Fase 3.2
    ("lc_vic_phrase", "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"),
    ("lc_vic_raw", "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"),
]

# Respuestas para 'anstoo' (la respuesta también):
answers_too = [
    "bgfceabbaebhhffcci", # 18 supervivientes de dbbi
    "bbaebhhffccibgfcea",
    "765", # producto sagrado
    "210555", "555210",
    "2669", "6926",
    "4582", "8245",
    "matrixsumlist",
    "6108766549978798108108736759668",
    "yellowblueprimes",
    "thispassword",
    "86", "64", "104", "127",
    "1812bit", "adu",
]

candidates = set()

# A. Operaciones entre First Hint y Last Command
for fh_name, fh_val in first_hints:
    h_fh = hashlib.sha256(fh_val.encode()).hexdigest()
    b_fh = bytes.fromhex(h_fh)
    
    for lc_name, lc_val in last_commands:
        # Si lc_val ya es hex de 64 chars
        if len(lc_val) == 64 and all(c in '0123456789abcdefABCDEF' for c in lc_val):
            h_lc = lc_val.lower()
        else:
            h_lc = hashlib.sha256(lc_val.encode()).hexdigest()
        b_lc = bytes.fromhex(h_lc)
        
        # 1. XOR de los dos hashes de 32 bytes (shabef XOR)
        xor_b = bytes(a ^ b for a, b in zip(b_fh, b_lc))
        xor_hex = xor_b.hex()
        candidates.add(xor_hex)
        candidates.add(hashlib.sha256(xor_hex.encode()).hexdigest())
        candidates.add(hashlib.sha256(xor_b).hexdigest())
        
        # 2. Concatenación de hashes hex
        candidates.add(f"{h_fh}{h_lc}")
        candidates.add(f"{h_lc}{h_fh}")
        candidates.add(f"{h_fh} {h_lc}")
        candidates.add(f"{h_fh}\n{h_lc}")
        candidates.add(f"{h_fh}enter{h_lc}")
        candidates.add(hashlib.sha256(f"{h_fh}{h_lc}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{h_lc}{h_fh}".encode()).hexdigest())
        
        # 3. Concatenación en texto plano y luego hash
        candidates.add(hashlib.sha256(f"{fh_val}{lc_val}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{fh_val} {lc_val}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{fh_val}\n{lc_val}".encode()).hexdigest())
        candidates.add(hashlib.sha256(f"{fh_val}enter{lc_val}".encode()).hexdigest())
        
        # 4. Con anstoo (añadiendo respuesta previa)
        for ans in answers_too:
            h_ans = hashlib.sha256(ans.encode()).hexdigest()
            b_ans = bytes.fromhex(h_ans)
            
            # XOR triple
            xor3_b = bytes(a ^ b ^ c for a, b, c in zip(b_fh, b_lc, b_ans))
            candidates.add(xor3_b.hex())
            candidates.add(hashlib.sha256(xor3_b.hex().encode()).hexdigest())
            
            # Concatenaciones con anstoo
            candidates.add(f"{xor_hex}{h_ans}")
            candidates.add(f"{h_fh}{h_lc}{h_ans}")
            candidates.add(hashlib.sha256(f"{xor_hex}{ans}".encode()).hexdigest())
            candidates.add(hashlib.sha256(f"{fh_val}{lc_val}{ans}".encode()).hexdigest())

print(f"Total candidatos de shabef(first_hint, last_cmd) + anstoo: {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ ¡¡¡HIT CONFIRMADO EN {tname} ({md})!!! ★★★]")
                        print(f"Password: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 145 finalizado. Total hits: {hits}")

