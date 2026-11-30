import json
import base64
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# 1. Cargar oraculos
BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_oracle(fn):
    with open(f"{BASE_DIR}\\{fn}", 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d)

salph_raw = load_oracle("ct_salphaseion.txt")
salt_salph, ct_salph = salph_raw[8:16], salph_raw[16:]

p32_raw = load_oracle("ct_p32_trailing.txt")
salt_p32, ct_p32 = p32_raw[8:16], p32_raw[16:]

cosmic_raw = load_oracle("ct_cosmic.txt")
salt_cosmic, ct_cosmic = cosmic_raw[8:16], cosmic_raw[16:]

def test_key(target_name, salt, ct, key_candidate, desc=""):
    for kdf in ['md5', 'sha256']:
        d = b''
        d_i = b''
        b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
        while len(d) < 48:
            h = hashlib.md5() if kdf == 'md5' else hashlib.sha256()
            h.update(d_i + b_cand + salt)
            d_i = h.digest()
            d += d_i
        k = d[:32]
        iv = d[32:48]
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(ct)
            pt_un = unpad(pt, AES.block_size)
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate[:40]}' | Desc={desc}")
            if ratio > 0.65:
                print(f"*** CRACK REAL EN [{target_name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

bloques = json.load(open(f"{BASE_DIR}\\bloques_salphaseion.json"))
dbbi = bloques['dbbi']
faed = bloques['faed']

print(f"dbbi: {len(dbbi)} chars")
print(f"faed: {len(faed)} chars")

# Obtener las 26 partes
parts = dbbi.split('b')
code_to_letter = {}
letter_to_code = {}
for idx, p in enumerate(parts):
    let = chr(ord('A') + idx)
    if p: # si no esta vacia
        letter_to_code[let] = p
        # Guardar si no existe conflicto o guardar lista
        if p not in code_to_letter:
            code_to_letter[p] = []
        code_to_letter[p].append(let)

print("\nMapeo de codigos a letras (dbbi -> A..Z):")
for p, lets in sorted(code_to_letter.items(), key=lambda x: (len(x[0]), x[0])):
    print(f"  '{p}' -> {lets}")

# Metodo 1: Greedy parsing de faed usando los codigos de dbbi como prefijos
# Ordenar codigos por longitud decreciente (longest prefix match)
sorted_codes = sorted([p for p in code_to_letter.keys()], key=len, reverse=True)

def parse_faed_greedy(disambig_choice=0):
    # disambig_choice: 0 para primera letra, 1 para segunda si hay colision
    pos = 0
    decoded = []
    unmatched = 0
    while pos < len(faed):
        matched = False
        for code in sorted_codes:
            if faed.startswith(code, pos):
                lets = code_to_letter[code]
                chosen = lets[disambig_choice % len(lets)]
                decoded.append(chosen)
                pos += len(code)
                matched = True
                break
        if not matched:
            # Salta 1 caracter
            decoded.append('?')
            pos += 1
            unmatched += 1
    return "".join(decoded), unmatched

candidates = []

for choice in range(4):
    dec, un = parse_faed_greedy(choice)
    desc = f"greedy_choice_{choice}_unmatched_{un}"
    print(f"\n{desc}:")
    print(f"  {dec[:120]}... (total {len(dec)} chars, {un} unmatched)")
    candidates.append((dec, desc))
    clean = dec.replace('?', '')
    if clean:
        candidates.append((clean, f"clean_{desc}"))
        candidates.append((clean.lower(), f"clean_lower_{desc}"))

# Metodo 2: Probar division de faed en bloques de tamano 26 (como el alfabeto)
# faed len = 570
# Que pasa si faed se analiza con Vigenere usando dbbi como clave?
# Convertir a-i a 0-8 o 1-9
def vigenere_decrypt(text, key, mode='sub'):
    # text y key en a-i (base 9)
    res = []
    for i, c in enumerate(text):
        k = key[i % len(key)]
        v_c = ord(c) - ord('a')
        v_k = ord(k) - ord('a')
        if mode == 'sub':
            v_res = (v_c - v_k) % 9
        elif mode == 'add':
            v_res = (v_c + v_k) % 9
        elif mode == 'xor':
            v_res = (v_c ^ v_k) % 9
        res.append(chr(ord('a') + v_res))
    return "".join(res)

for m in ['sub', 'add', 'xor']:
    v_out = vigenere_decrypt(faed, dbbi, m)
    candidates.append((v_out, f"vigenere_{m}_faed_dbbi"))
    # Y que pasa si convertimos esa salida a int -> hex -> ascii?
    # como en agda/cfob:
    digits = "".join(str(ord(c) - ord('a') + 1) for c in v_out)
    try:
        num = int(digits)
        h = hex(num)[2:]
        if len(h) % 2 != 0: h = '0' + h
        raw = bytes.fromhex(h).decode('latin-1', errors='ignore')
        clean = "".join(c for c in raw if 32 <= ord(c) <= 126)
        if len(clean) > 3:
            candidates.append((clean, f"vigenere_{m}_hex_ascii"))
    except:
        pass

# Metodo 3: Diagonal WNWWWWWWNNNNNN aplicada como mascara sobre dbbi y faed
# La diagonal tiene 14 elementos: W=0, N=1
diag_bits = [0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1]
diag_str = "WNWWWWWWNNNNNN"
diag_bin = "01000000111111"
candidates.append((diag_str, "diag_str"))
candidates.append((diag_bin, "diag_bin"))
candidates.append(("0x103f", "diag_hex")) # 01000000111111 en binario = 0x103f o 4159

# Probar candidatos generados
print(f"\nProbando {len(candidates)} candidatos contra salph_inner y p32_trailing...")
hits = 0
for cand, desc in candidates:
    if isinstance(cand, str) and len(cand) > 0:
        if test_key("salph_inner", salt_salph, ct_salph, cand, desc): hits += 1
        if test_key("p32", salt_p32, ct_p32, cand, desc): hits += 1
        # sha256
        sha_cand = hashlib.sha256(cand.encode()).hexdigest()
        if test_key("salph_inner", salt_salph, ct_salph, sha_cand, f"sha256_{desc}"): hits += 1

print(f"\nAciertos totales: {hits}")

