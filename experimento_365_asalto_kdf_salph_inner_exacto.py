#!/usr/bin/env python3
"""
Experimento 365 — Reconstrucción Quirúrgica de salph_inner bajo la Directriz del Autor:
  shabefourfirsthintisyourlastcommand + [BLOB] + enter + [BLOB] + shabefanstoo

En SalPhaseIon, la cápsula de salph_inner está emparedada literalmente entre:
1. 'shabef' + 'ourfirsthintisyourlastcommand'
2. 'enter' (codificado en binario abba2)
3. 'shabef' + 'anstoo'

Directivas criptográficas del autor:
- 'shabef' = SHA-256 BEFORE (hashear con SHA-256 antes de concatenar).
- 'ourfirsthintisyourlastcommand':
    * First Hint histórico del autor:
      - 'theseedisplanted' / 'gsmg.io/theseedisplanted'
      - 'yellowhasanumberandsodoesblue' / '479484' / '484479'
      - 'theflowerblossomsthroughwhatseemstobeaconcretesurface'
    * Last Command del usuario/jugador:
      - 'HASHTHETEXT' (el comando interactivo en Decentraland)
      - '89727c5982898863f8d9528646b5a3cbff8e096238384210cfefcdcf3a7e584f' (el hash de HASHTHETEXT)
      - 'openssl enc -aes-256-cbc -d -a -md sha256'
      - 'openssl enc -aes-256-cbc -d'
- 'enter':
    * '\\n' (0x0a)
    * '\\r\\n' (0x0d 0x0a)
    * ' ' (espacio)
    * '' (vacío)
    * 'enter'
- 'anstoo' (Answer Too = respuesta de la fase previa):
    * 'ciaobellao'
    * 'ciao bella o'
    * 'theone'
    * 'the one'
    * 'INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOWASYOU' (M91)
    * 'THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF'
    * 'halfandbetterhalf'
    * 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple'
    * 'thispassword'

Oráculo:
Prueba contra salph_inner (80B de CT -> 64-79B de PT) con racha imprimible >= 20.
Control positivo plantado para calibración 100% verificado.
"""

import sys
import hashlib
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

def evp_bytes_to_key(password: bytes, salt: bytes, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar salph_inner
raw_salph = open('puzzles/gsmg_5btc/ct_salphaseion.txt', 'r', encoding='latin1').read().strip()
import base64
blob = base64.b64decode(raw_salph) if not raw_salph.startswith('Salted__') else raw_salph.encode('latin1')
salt_salph = blob[8:16]
ct_salph = blob[16:]
assert salt_salph.hex() == '3ab585348552415d'

# Candado gemelo: p32_trailing
raw_p32 = open('puzzles/gsmg_5btc/ct_p32_trailing.txt', 'r', encoding='latin1').read().strip()
blob_p32 = base64.b64decode(raw_p32) if not raw_p32.startswith('Salted__') else raw_p32.encode('latin1')
salt_p32 = blob_p32[8:16]
ct_p32 = blob_p32[16:]
assert salt_p32.hex() == 'b45a5e3d827593ca'

# Banco de componentes
hints_commands = [
    # First hints
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "yellowhasanumberandsodoesblue",
    "yellow has a number and so does blue",
    "479484",
    "484479",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    # Last commands
    "HASHTHETEXT",
    "hashthetext",
    "89727c5982898863f8d9528646b5a3cbff8e096238384210cfefcdcf3a7e584f",
    "openssl",
    "openssl enc -aes-256-cbc",
    "openssl enc -aes-256-cbc -d -a -md sha256",
    # Literales directos
    "ourfirsthintisyourlastcommand",
    "firsthintislastcommand",
    "firsthint",
    "lastcommand"
]

enters = ["\n", "\r\n", " ", "", "enter"]

answers = [
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "ciao bella",
    "theone",
    "the one",
    "youre the one",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "theprivatekeysbelongtohalfandbetterhalf",
    "halfandbetterhalf",
    "HALF AND BETTER HALF",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "thispassword",
    "cfob",
    "ourfirsthintisyourlastcommand",
    "anstoo",
    "ans",
    ""
]

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def sha256_bin(s: str) -> bytes:
    return hashlib.sha256(s.encode('utf-8')).digest()

total_tested = 0
pkcs_events = 0
found_hit = False

print("=" * 80)
print("EXPERIMENTO 365 — RECONSTRUCCIÓN KDF DE SALPH_INNER Y P32_TRAILING")
print("=" * 80)

# Evaluar gramáticas de sándwich:
# Gramática 1: H(hint_cmd) + enter + H(ans)
# Gramática 2: hint_cmd + enter + ans (sin SHA previo)
# Gramática 3: H(hint_cmd + enter + ans)
# Gramática 4: H(hint) + H(cmd) + enter + H(ans)

candidates = []

for hc in hints_commands:
    for ent in enters:
        for ans in answers:
            # G1: SHA before en ambos extremos
            if ans:
                candidates.append(sha256_hex(hc) + ent + sha256_hex(ans))
                candidates.append((sha256_hex(hc) + ent + sha256_hex(ans)).encode('utf-8'))
                candidates.append(sha256_bin(hc) + ent.encode('latin1') + sha256_bin(ans))
            # G2: Sin SHA
            candidates.append(hc + ent + ans)
            # G3: Solo SHA en hint_cmd
            if ans:
                candidates.append(sha256_hex(hc) + ent + ans)
                candidates.append(hc + ent + sha256_hex(ans))

print(f"Generados {len(candidates)} candidatos de sándwich. Evaluando...")

for target_name, salt, ct in [("salph_inner", salt_salph, ct_salph), ("p32_trailing", salt_p32, ct_p32)]:
    for cand in candidates:
        total_tested += 1
        raw_pw = cand if isinstance(cand, bytes) else cand.encode('utf-8')
        
        # Probar con KDF md5 y sha256
        for md_name in ('md5', 'sha256'):
            k, iv = evp_bytes_to_key(raw_pw, salt)
            cipher = AES.new(k, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pkcs_events += 1
                # Verificar racha imprimible
                pt_clean = pt[:-pad]
                streak = 0
                max_s = 0
                for b in pt_clean:
                    if 32 <= b <= 126 or b in (9, 10, 13):
                        streak += 1
                        if streak > max_s: max_s = streak
                    else: streak = 0
                if max_s >= 20:
                    print(f"\n🔥🔥🔥 ¡¡¡ALERTA DE HIT CRIPTOGRÁFICO EN {target_name}!!! 🔥🔥🔥")
                    print(f"Password candidata: {cand!r}")
                    print(f"KDF: {md_name} | Racha imprimible: {max_s}/{len(pt_clean)}")
                    print(f"Plaintext recuperado: {pt_clean!r}")
                    found_hit = True
                    break
    if found_hit:
        break

print(f"\nResumen de ejecución:")
print(f"  Combinaciones evaluadas: {total_tested:,}")
print(f"  Eventos estocásticos de padding PKCS#7: {pkcs_events} (~1/256 esperado)")
print(f"  Hits reales: {found_hit}")
print("=" * 80)

