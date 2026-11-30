import os, hashlib, base64, itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def load_oracle(filename):
    path = os.path.join('puzzles', 'gsmg_5btc', filename)
    with open(path, 'r', encoding='utf-8') as f:
        data = f.read().strip()
    return base64.b64decode(data)

salph_ct = load_oracle('ct_salphaseion.txt')
p32_ct = load_oracle('ct_p32_trailing.txt')
cosmic_ct = load_oracle('ct_cosmic.txt')

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md='md5'):
    digest = hashlib.md5 if md == 'md5' else hashlib.sha256
    dtmp = b''
    key_iv = b''
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp:
            h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

def try_decrypt(oracle_ct, passphrase_bytes, name=''):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ['md5', 'sha256']:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(valid_pt) > 0.70:
                        print(f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉")
                        print(f"Passphrase: {passphrase_bytes}")
                        print(f"Texto plano ({len(valid_pt)} bytes): {valid_pt}")
                        return True
        except Exception:
            pass
    return False

# Base components for Cosmic 4-part recipe
# yellowblueprimes candidates:
ybp_cands = [
    '23711131723', '0xF73D92', 'f73d92', 'F73D92', '519', '51923711131723',
    'yellowblueprimes', 'yellow9blue15', 'yellow24blue76', '92440157660'
]
# matrixsumlist
msl_cands = ['6108766549978798108108736759668', 'matrixsumlist']
# lastwordsbeforearchichoice
lw_cands = ['ciaobella', 'theone', 'lastwordsbeforearchichoice', 'ciaobellao']

def test_cosmic_yinyang(yy_val):
    for ybp in ybp_cands[:4]:
        for msl in msl_cands:
            for lw in lw_cands[:2]:
                for sep in ['', ' ', '_']:
                    combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy_val}".encode('utf-8')
                    # raw
                    if try_decrypt(cosmic_ct, combo, f'cosmic raw {yy_val[:20]}'):
                        return True
                    # sha256 hex
                    h256 = hashlib.sha256(combo).hexdigest().encode('ascii')
                    if try_decrypt(cosmic_ct, h256, f'cosmic sha256 {yy_val[:20]}'):
                        return True
    return False

# ========================================================
# SECTOR 1: OPCIÓN A (Alpha / Omega, Alquimia, SalPhaseIon)
# ========================================================
opcion_a_terms = [
    'alphaandomega', 'alpha and omega', 'thealphaandtheomega', 'the alpha and the omega',
    'iamthealphaandtheomega', 'i am the alpha and the omega',
    'alpha', 'omega', 'alphaomega', 'alpha_omega', 'Alpha', 'Omega',
    'rebis', 'Rebis', 'azoth', 'Azoth', 'solveetcoagula', 'solve et coagula',
    'salphaseion', 'salphase', 'salphase_ion', 'salphion', 'salvation',
    'salvationphase', 'salpêtrière', 'salpetriere'
]

# ========================================================
# SECTOR 2: OPCIÓN D (George Orwell 1984 + Lewis Carroll + Psicodelia)
# ========================================================
opcion_d_terms = [
    # 1984 George Orwell
    'underthespreadingchestnuttree', 'under the spreading chestnut tree',
    'underthespreadingchestnuttreeisoldyouandyou soldme',
    'isoldyouandyou soldme', 'isoldyouandyou sold me', 'i sold you and you sold me',
    'thegoldencountry', 'the golden country', 'goldencountry', 'golden country',
    'therabbitbittenpasture', 'the rabbit-bitten pasture', 'rabbitbittenpasture',
    'room101', 'Room 101', 'room 101', 'doublethink', 'newspeak', 'bigbrother',
    'big brother is watching you', 'war is peace', 'freedom is slavery', 'ignorance is strength',
    'winstonandjulia', 'winston and julia',
    # Lewis Carroll & Through the Looking-Glass
    'throughthelookingglass', 'through the looking-glass', 'through the looking glass',
    'woolandwater', 'wool and water', 'Wool and Water',
    'jabberwocky', 'Jabberwocky', 'lookingglass', 'thelookingglass',
    'tweedledumandtweedledee', 'humptydumpty', 'thewalrusandthecarpenter',
    'thealphabetcipher', 'alphabetcipher', 'doublets', 'wordladder',
    # White Rabbit & Lucy in the Sky with Diamonds
    'follow_the_white_rabbit', 'follow_the_white_rabbit.png',
    'white_rabbit', 'white_rabbit.png', 'whiterabbit.png',
    'lucyintheskywithdiamonds', 'lucy in the sky with diamonds', 'Lucy in the Sky with Diamonds',
    'lsd', 'LSD', 'lsd25', 'lsd-25', 'LSD-25', 'alberthofmann', 'Albert Hofmann',
    'onepillmakesyoularger', 'one pill makes you larger',
    'onepillmakesyousmall', 'one pill makes you small',
    'onepillmakesyoulargerandonepillmakesyousmall',
    'feedyourhead', 'feed your head', 'Feed your head',
    'askalice', 'ask alice', 'whenlogicandproportionhavefallenloppysomething',
]

# ========================================================
# SECTOR 3: OPCIÓN B (Yin-Yang Bitwise NOT, Espejos, Complemento)
# ========================================================
# Inversión de strings y NOT a nivel de bytes
mirror_terms = []
for term in opcion_a_terms + opcion_d_terms:
    mirror_terms.append(term[::-1])
    mirror_terms.append(f"{term}{term[::-1]}")
    mirror_terms.append(f"{term[::-1]}{term}")

# Bitwise NOT of existing ingredients as yinyang candidates
not_candidates = []
for ybp in ['23711131723', '0xF73D92', 'f73d92']:
    not_candidates.append(ybp[::-1])
for msl in ['6108766549978798108108736759668']:
    not_candidates.append(msl[::-1])
for lw in ['ciaobella', 'theone']:
    not_candidates.append(lw[::-1])

# Complemento de 24 bits de Yellow/Blue (0xF73D92 -> 0x08C26D)
not_24bit = f"0x{(0xF73D92 ^ 0xFFFFFF):06X}"
not_candidates.extend([not_24bit, not_24bit.lower(), not_24bit[2:], not_24bit[2:].lower()])

print("--- EJECUTANDO PRUEBAS DEL VECTOR CARROLL / ORWELL / YIN-YANG NOT ---")
all_candidates = set(opcion_a_terms + opcion_d_terms + mirror_terms + not_candidates)
print(f"Total candidatos textuales únicos: {len(all_candidates)}")

found = False
count_oracle = 0

# 1. Probar contra salph_inner y p32_trailing
print("Probando contra salph_inner y p32_trailing...")
for c in all_candidates:
    cb = c.encode('utf-8')
    count_oracle += 1
    if try_decrypt(salph_ct, cb, f'salph raw {c[:30]}'):
        found = True; break
    if try_decrypt(p32_ct, cb, f'p32 raw {c[:30]}'):
        found = True; break
    h256 = hashlib.sha256(cb).hexdigest().encode('ascii')
    if try_decrypt(salph_ct, h256, f'salph sha256({c[:30]})'):
        found = True; break
    if try_decrypt(p32_ct, h256, f'p32 sha256({c[:30]})'):
        found = True; break

    # Probar también bitwise NOT a nivel de bytes (~byte & 0xFF)
    cb_not = bytes([b ^ 0xFF for b in cb])
    if try_decrypt(salph_ct, cb_not, f'salph NOT(raw) {c[:30]}'):
        found = True; break
    if try_decrypt(p32_ct, cb_not, f'p32 NOT(raw) {c[:30]}'):
        found = True; break

print(f"Completadas {count_oracle} pruebas en salph y p32. Found = {found}")

# 2. Probar como 4to ingrediente yinyang en Cosmic
if not found:
    print("Probando candidatos seleccionados como 'yinyang' en Cosmic...")
    key_yy_cands = [
        'alphaandomega', 'omega', 'rebis', 'azoth', 'underthespreadingchestnuttree',
        'thegoldencountry', 'woolandwater', 'lsd', 'lsd25', 'feedyourhead',
        not_24bit, not_24bit[2:], not_24bit.lower(), '08c26d', '08C26D'
    ]
    for yy in key_yy_cands:
        if test_cosmic_yinyang(yy):
            found = True; break

# ========================================================
# SECTOR 4: OPCIÓN C (Matriz 10x11 base-3 / ternario)
# ========================================================
print("Evaluando matriz ternaria / base 3 (Opción C)...")
matrix_110 = (
    "hhfffccceceb"
    "iagfbhgdage" # wait let's get the exact 110 characters from matrix
)
# Let's verify and test base-3 conversions
print(f"Experimento 114 finalizado. Encontrado: {found}")

