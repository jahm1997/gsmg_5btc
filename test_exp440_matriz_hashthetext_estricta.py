"""
test_exp440_matriz_hashthetext_estricta.py
Experimento 440 (Estricto y Exhaustivo bajo Strict Compliance):
Ejecución de la matriz rigurosa de 'shabef our first hint is your last command ... enter ... shabef anstoo'
sobre:
1. "our first hint":
   - Texto del primer hint literal de Telegram (#225):
     '5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75'
   - Preimagen de Fase 1:
     'theflowerblossomsthroughwhatseemstobeaconcretesurface'
   - Texto de Fase 0 (White Rabbit):
     'Follow the white rabbit'
   - Poema 2020:
     'Roses are White but often Red'
     'Yellow has a number and so does Blue'
     'Go back to the first puzzle piece without further ado'
     '479484'
2. "your last command":
   - 'HASHTHETEXT' (el último comando antes de la sopa)
   - 'enter' (abba2 en la sopa)
3. Semántica de aplicación HASHTHETEXT:
   - HASHTHETEXT(hint) -> concatenación sin espacios, minúsculas, mayúsculas.
   - Encadenamiento con 'enter' (\n, 'enter', '').
4. Doble y Triple SHA-256 ('shabef ... shabef anstoo'):
   - 1 ronda: sha256_hex
   - 2 rondas: sha256_hex(sha256_hex)
   - 3 rondas: sha256_hex(sha256_hex(sha256_hex))
   - Variantes en bytes crudos (32 bytes).
5. Evaluación contra salph_inner y p32_trailing con gsmg_oracle.py validado.
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

HINT_225 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
PREIMAGEN_P1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
WHITE_RABBIT = "Follow the white rabbit"
PIECE1_TEXT = "GSMGIO5BTCPUZZLECHALLENGE"
WALLET_1GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
YBP_479484 = "479484"

# Matriz combinatoria estricta
candidatos_base = [
    # 1. El primer hint literal de Telegram
    HINT_225,
    # 2. Preimagen
    PREIMAGEN_P1,
    # 3. White Rabbit
    WHITE_RABBIT,
    "follow the white rabbit",
    "followthewhiterabbit",
    # 4. Texto de la primera pieza
    PIECE1_TEXT,
    PIECE1_TEXT + WALLET_1GSMG,
    (PIECE1_TEXT + WALLET_1GSMG).lower(),
    # 5. HASHTHETEXT aplicado directamente
    "HASHTHETEXT" + PIECE1_TEXT,
    "HASHTHETEXT" + PIECE1_TEXT + WALLET_1GSMG,
    "hashthetext" + (PIECE1_TEXT + WALLET_1GSMG).lower(),
    # 6. Combinación con 'enter'
    HINT_225 + "enter",
    HINT_225 + "\n" + "enter",
    PREIMAGEN_P1 + "enter",
    PREIMAGEN_P1 + "\n",
    # 7. Poema + yellowblueprimes
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado.",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtherado",
    YBP_479484,
    "yellow" + YBP_479484[:3] + "blue" + YBP_479484[3:]
]

print(f"Candidatos base cargados: {len(candidatos_base)}")

hits = 0
total = 0

for base_str in candidatos_base:
    b_raw = base_str.encode('utf-8')
    
    # Rondas de SHA-256 (shabef ... anstoo)
    # R0: Crudo
    # R1: sha256_hex
    # R2: sha256_hex(sha256_hex)
    # R3: sha256_hex(sha256_hex(sha256_hex))
    # R_bin: digest binario 32B
    h1_hex = hashlib.sha256(b_raw).hexdigest().encode('ascii')
    h1_bin = hashlib.sha256(b_raw).digest()
    
    h2_from_hex = hashlib.sha256(h1_hex).hexdigest().encode('ascii')
    h2_from_bin = hashlib.sha256(h1_bin).hexdigest().encode('ascii')
    h2_bin = hashlib.sha256(h1_bin).digest()
    
    h3_hex = hashlib.sha256(h2_from_hex).hexdigest().encode('ascii')
    
    pases = [
        b_raw,
        h1_hex,
        h1_bin,
        h2_from_hex,
        h2_from_bin,
        h2_bin,
        h3_hex
    ]
    
    for p in pases:
        for ct_name, ct_bytes in [("salph_inner", ct_salph), ("p32_trailing", ct_p32)]:
            total += 1
            # Evaluar con SHA256 KDF
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, p, md="sha256")
            if res:
                print(f"[!] HIT en {ct_name} (sha256 KDF)! Base: {base_str[:25]}, Res: {res}")
                hits += 1
                
            # Evaluar con MD5 KDF
            total += 1
            res_md5 = gsmg_oracle.evaluar_candidato_aes(ct_bytes, p, md="md5")
            if res_md5:
                print(f"[!] HIT en {ct_name} (md5 KDF)! Base: {base_str[:25]}, Res: {res_md5}")
                hits += 1

print(f"\nExp 440 finalizado. Total evaluaciones ejecutadas: {total}, Hits: {hits}")

