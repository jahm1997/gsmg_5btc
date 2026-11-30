#!/usr/bin/env python3
"""
Exp 750b: PBKDF2 (10,000 iter, HMAC-SHA256) on Alistair Darling and British Genesis candidates.
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados(BASE_DIR)

# Import candidates from exp750
import exp750_alistair_darling_and_genesis_scriptpubkey as exp750
candidates = exp750.candidatos_passwords

print(f"[+] Evaluando PBKDF2-HMAC-SHA256 (10,000 iter) sobre {len(candidates)} candidatos...")

targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

hits = []
total_evals = 0

for c_name, ct_bytes in targets:
    salt = ct_bytes[8:16]
    ciphertext = ct_bytes[16:]
    for pw in candidates:
        pw_b = pw.encode("latin1", errors="ignore")
        derived = hashlib.pbkdf2_hmac("sha256", pw_b, salt, 10000, 48)
        key = derived[:32]
        iv = derived[32:48]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ciphertext)
        total_evals += 1
        
        # Check PKCS7
        pad_len = pt[-1]
        if 1 <= pad_len <= 16:
            if pt[-pad_len:] == bytes([pad_len]) * pad_len:
                unpadded = pt[:-pad_len]
                racha = gsmg_oracle.racha_imprimible(unpadded)
                if racha >= 16:
                    hits.append((c_name, pw, unpadded, racha))
                    print(f"\n[PBKDF2 HIT] {c_name} | {pw[:40]} | Racha: {racha} | Preview: {unpadded[:64]}")

print(f"[+] Total PBKDF2 ops: {total_evals} | Hits: {len(hits)}")
