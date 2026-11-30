"""
test_exp437_shabef_double_triple_hashthetext.py
Experimento 437:
Prueba exhaustiva de la hipotesis de doble y triple SHA-256 (shabef ... shabef anstoo)
aplicando la regla HASHTHETEXT ("our first hint is your last command") sobre:
1. Primer hint del Telegram (#225 / #226)
2. El poema de los colores (2020)
3. La frase inicial "Follow the white rabbit" (Fase 0)
4. El texto de la pieza 1 / imagen de Fase 0 / Fase 1
5. Hint #4 de las 5 pistas canónicas
6. Variantes con y sin direcciones BTC de premio (1GSMG... y 17ucy...)

Se evalua contra:
- salph_inner (ct_salphaseion.txt)
- p32_trailing (ct_p32_trailing.txt)
usando el validador gsmg_oracle (ASCII racha >= 24, EBCDIC racha >= 24, y SECP256K1).
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar ciphertexts objetivo
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "r") as f:
    ct_salph_raw = base64.b64decode(f.read().strip())

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "r") as f:
    ct_p32_raw = base64.b64decode(f.read().strip())

print(f"salph_inner raw CT len = {len(ct_salph_raw)}")
print(f"p32_trailing raw CT len = {len(ct_p32_raw)}")

# 1. Corpus de candidatos canónicos a "our first hint" / "four first hint"
CANDIDATOS_BASE = [
    # Telegram Hint #1 (#225 / #226)
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "just try hit your options against that hash",
    "justtryhityouroptionsagainstthathash",
    
    # Fase 0 / White Rabbit
    "Follow the white rabbit",
    "followthewhiterabbit",
    "FOLLOWTHEWHITERABBIT",
    "Follow The White Rabbit",
    
    # El Poema de los colores (2020)
    "Roses are White but often Red",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado.",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtherado",
    
    # Texto de la primera pieza / Decentraland command target
    "GSMGIO5BTCPUZZLECHALLENGE",
    "gsmgio5btcpuzzlechallenge",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "gsmgio5btcpuzzlechallenge1gsmg1jc9wtdswfwapgj2xcmjpawx7prbe",
    
    # Hint #4 canónico
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "fourfirsthintisyourlastcommand",
    "HASHTHETEXT",
    "hashthetext",
    
    # Frase clave combinada de Decentraland
    "HASHTHETEXT GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "hashthetext gsmgio5btcpuzzlechallenge1gsmg1jc9wtdswfwapgj2xcmjpawx7prbe",
    "HASHTHETEXTGSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    
    # yellowblueprimes
    "yellowblueprimes",
    "161363208564062747188122896626944402803",
    "YELLOWBLUEPRIMES"
]

# Generar variantes de cada candidato
variantes = set()
for c in CANDIDATOS_BASE:
    variantes.add(c)
    variantes.add(c.lower())
    variantes.add(c.upper())
    variantes.add(c.strip())
    # Sin espacios ni puntuacion
    c_clean = "".join([ch for ch in c if ch.isalnum()])
    variantes.add(c_clean)
    variantes.add(c_clean.lower())
    variantes.add(c_clean.upper())

print(f"Total variantes de texto recopiladas: {len(variantes)}")

# Generar cadenas de hash:
# - sha256_hex = sha256(text).hexdigest()
# - sha256_raw = sha256(text).digest()
# - double_hex_of_hex = sha256(sha256_hex).hexdigest()
# - double_hex_of_raw = sha256(sha256_raw).hexdigest()
# - double_raw = sha256(sha256_raw).digest()
# - triple_hex = sha256(double_hex_of_hex).hexdigest()

candidatos_pass = []

for v in variantes:
    b_v = v.encode('utf-8')
    # Texto directo
    candidatos_pass.append((b_v, f"raw_text:{v[:20]}"))
    
    # Ronda 1
    h1_raw = hashlib.sha256(b_v).digest()
    h1_hex = hashlib.sha256(b_v).hexdigest().encode('ascii')
    candidatos_pass.append((h1_hex, f"sha256_hex_r1:{v[:20]}"))
    candidatos_pass.append((h1_raw, f"sha256_raw_r1:{v[:20]}"))
    
    # Ronda 2 ("shabef ... shabef anstoo")
    h2_from_hex = hashlib.sha256(h1_hex).hexdigest().encode('ascii')
    h2_from_raw = hashlib.sha256(h1_raw).hexdigest().encode('ascii')
    h2_raw = hashlib.sha256(h1_raw).digest()
    candidatos_pass.append((h2_from_hex, f"sha256_r2_from_hex:{v[:20]}"))
    candidatos_pass.append((h2_from_raw, f"sha256_r2_from_raw:{v[:20]}"))
    candidatos_pass.append((h2_raw, f"sha256_r2_raw:{v[:20]}"))
    
    # Ronda 3
    h3_hex = hashlib.sha256(h2_from_hex).hexdigest().encode('ascii')
    candidatos_pass.append((h3_hex, f"sha256_r3_hex:{v[:20]}"))

print(f"Total combinaciones de passphrases generadas: {len(candidatos_pass)}")

# Evaluacion contra salph_inner y p32_trailing
hits = 0
total_pruebas = 0

for pass_bytes, desc in candidatos_pass:
    for ct_name, ct_bytes in [("salph_inner", ct_salph_raw), ("p32_trailing", ct_p32_raw)]:
        total_pruebas += 1
        salt = ct_bytes[8:16]
        ct_enc = ct_bytes[16:]
        
        # Desencriptar AES-256-CBC Openssl
        key, iv = gsmg_oracle.openssl_kdf(pass_bytes, salt)
        pt = gsmg_oracle.decrypt_aes_cbc_key_iv(ct_enc, key, iv)
        
        eval_res = gsmg_oracle.evaluate_plaintext(pt)
        if eval_res is not None:
            print(f"[!] HIT DETECTADO EN {ct_name}! Pass: {desc}")
            print(f"    Detalle del oraculo: {eval_res}")
            print(f"    Texto plano (primeros 60 bytes): {eval_res['pt'][:60]}")
            hits += 1

print(f"\nResumen de Experimento 437:")
print(f"Total pruebas ejecutadas: {total_pruebas}")
print(f"Total hits detectados: {hits}")

