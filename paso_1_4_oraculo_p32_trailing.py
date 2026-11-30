# -*- coding: utf-8 -*-
"""
Paso 1.4: Evaluación Determinista de Candidatos Canónicos sobre ct_p32_trailing.txt
==================================================================================
Candado: ct_p32_trailing.txt (96 bytes OpenSSL = 8B magic + 8B salt + 80B ciphertext)
Contenido esperado: 64 bytes de claves privadas (HALF y BETTER HALF) + 16 bytes PKCS#7.

Candidatos a probar:
1. Segmentos de la Salchicha (dbbi - M91):
   - diff_91 completo (mayúsculas y minúsculas)
   - tail_64 (mayúsculas y minúsculas)
   - head_21 ("vozijbdtiqbrgveomznbc")
   - youwon ("YOUWON", "youwon")
   - desk ("DESK", "desk")
   - mid_44 (entre YOUWON y DESK)
   - suffix_16 (tras DESK: "UOBXCAMVDJLQTSGA")
   - desk_suffix_20 ("DESKUOBXCAMVDJLQTSGA")
2. Frases canónicas de M91:
   - M91 completo
   - "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
   - "INCASEYOUMANAGETOCRACKTHIS"
   - "HALFANDBETTERHALF"
   - "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
   - "THEYALSONEEDFUNDSTOLIVE"
3. Verso y Palabras Clave:
   - "raisingthestakeswithoutextrachancesofwinning"
   - "afubcdkingandoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen"
   - "sadboard"
4. Combinaciones hash (SHA-256 de cada uno en hex y raw).
"""

import sys, os, hashlib, json, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]

m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head_21 = "VOZIJBDTIQBRGVEOMZNBC"
youwon = "YOUWON"
mid_44 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXY"
desk = "DESK"
suffix_16 = "UOBXCAMVDJLQTSGA"
desk_suffix_20 = "DESKUOBXCAMVDJLQTSGA"

base_strings = [
    head_21 + youwon + tail_64,
    youwon + tail_64,
    tail_64,
    head_21,
    youwon,
    mid_44,
    desk,
    suffix_16,
    desk_suffix_20,
    m91,
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "INCASEYOUMANAGETOCRACKTHIS",
    "HALFANDBETTERHALF",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "THEYALSONEEDFUNDSTOLIVE",
    "raisingthestakeswithoutextrachancesofwinning",
    "afubcdkingandoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "sadboard",
    "sad board",
    "fubcd-king & oracle-queen, thingky mvps",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "FUBCDORALETHINGKYMVPSJQZXW"
]

candidatos_eval = []
for s in base_strings:
    for form in [s, s.lower(), s.upper()]:
        if form not in candidatos_eval:
            candidatos_eval.append(form)

hits = []
log_eval = []

for s in candidatos_eval:
    raw_bytes = s.encode('utf-8')
    sha_hex = hashlib.sha256(raw_bytes).hexdigest().encode('ascii')
    sha_raw = hashlib.sha256(raw_bytes).digest()

    for cand_input, enc_type in [(raw_bytes, "raw_utf8"), (sha_hex, "sha256_hex"), (sha_raw, "sha256_raw")]:
        for md in ["sha256", "md5"]:
            res = evaluar_candidato_aes(ct_p32, cand_input, md=md)
            if res:
                log_entry = {
                    "texto": s,
                    "enc": enc_type,
                    "md": md,
                    "racha": res.get("racha", 0),
                    "secp_match": res.get("secp256k1_match")
                }
                if res.get("secp256k1_match") or res.get("racha", 0) >= 20:
                    hits.append(log_entry)
                    print(f"!!! HIT DETECTADO: {log_entry}")

output_data = {
    "paso": "1.4",
    "descripcion": "Evaluación Determinista sobre ct_p32_trailing.txt",
    "total_candidatos_texto": len(candidatos_eval),
    "total_evaluaciones": len(candidatos_eval) * 3 * 2,
    "hits_encontrados": len(hits),
    "hits_detalle": hits
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_1_4_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 1.4 completado. Total evaluaciones: {len(candidatos_eval)*3*2}")
print(f"[+] Hits encontrados: {len(hits)}")
