"""
test_exp439_determinista_youwon_m91_candados.py
Experimento 439 (Determinista y Riguroso bajo Strict Compliance):
Evaluación de las señales algebraicas exactas de (dbbi - M91) mod 26:
1. diff26 completo (91 caracteres):
   vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga
2. Señales nativas no forzadas:
   - youwon (posiciones 21..27)
   - desk (posiciones 71..75)
   - Segmentos colindantes.
3. Evaluación contra salph_inner y p32_trailing con el validador definitivo gsmg_oracle.py
   (ASCII racha >= 24, EBCDIC, SECP256K1).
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

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
L2D = {c: str(i) for i, c in enumerate("abcdefghi", 1)}

# Generación exacta de diff26
diff26 = "".join(chr(((int(L2D[DBBI[i]]) - (ord(M91[i]) - ord('A') + 1)) % 26) + ord('a')) for i in range(len(DBBI)))

candidatos_deterministas = [
    # diff26 completo
    diff26,
    diff26.upper(),
    
    # Palabras nativas k=0
    "youwon",
    "YOUWON",
    "desk",
    "DESK",
    "youwondesk",
    "youwon desk",
    
    # Segmentos entre palabras nativas
    diff26[:21],             # prefijo antes de youwon
    diff26[21:27],           # youwon
    diff26[27:71],           # cuerpo central
    diff26[71:75],           # desk
    diff26[75:],             # sufijo después de desk
    
    # Cortes clave
    diff26[21:],             # desde youwon hasta el final
    diff26[:75]              # hasta desk
]

hits = 0
total = 0

for cand in candidatos_deterministas:
    cand_bytes = cand.encode('ascii')
    
    # Formatos estándar del autor:
    # 1. pass = hex(sha256(text))  <- regla universal de fases 1, 2, 3, 3.2
    # 2. pass = text directo
    # 3. pass = hex(sha256(hex(sha256(text)))) <- doble hash
    pases = [
        hashlib.sha256(cand_bytes).hexdigest().encode('ascii'),
        cand_bytes,
        hashlib.sha256(hashlib.sha256(cand_bytes).hexdigest().encode('ascii')).hexdigest().encode('ascii'),
        hashlib.sha256(cand_bytes).digest()
    ]
    
    for p in pases:
        for ct_name, ct_raw in [("salph_inner", ct_salph), ("p32_trailing", ct_p32)]:
            total += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, p)
            if res:
                print(f"[!] HIT DETECTADO EN {ct_name}! Candidato: {cand[:25]}, Resultado: {res}")
                hits += 1

print(f"Exp 439 completado. Total evaluaciones: {total}, Hits: {hits}")

