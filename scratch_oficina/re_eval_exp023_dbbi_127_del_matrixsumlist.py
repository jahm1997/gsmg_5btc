# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 23 (experimento_23_dbbi_127_del_matrixsumlist.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_023_results.json
"""

import sys, os, hashlib, base64, re, json
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles positivos obligatorios
candados = cargar_4_candados(str(BASE_DIR))
candados_activos = {
    "ct_p32_trailing": candados["ct_p32_trailing.txt"],
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"]
}

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# 2. Extracción fiel de candidatos de Exp 23
SOUP_RAW = (
    "d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e "
    "a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a "
    "f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c"
).replace(" ", "")

DBBI = SOUP_RAW[:91]
FAED = SOUP_RAW[91+104:]

chunks13_7 = [DBBI[i*7:(i+1)*7] for i in range(13)]
P_13 = [int("".join("1" if c in "bceg" else "0" for c in chk), 2) for chk in chunks13_7]
C_13 = [int("".join("0" if c in "bceg" else "1" for c in chk), 2) for chk in chunks13_7]

candidatos_exp23 = set()

def add_cand_str(val_str: str):
    if val_str:
        candidatos_exp23.add(val_str)

trans_1_9 = str.maketrans("abcdefghio", "1234567890")
trans_0_8 = str.maketrans("abcdefghi", "012345678")

def add_str_forms(s: str):
    if not s: return
    add_cand_str(s)
    s19 = s.translate(trans_1_9)
    add_cand_str(s19)
    if s19.strip("0") and all(ch.isdigit() for ch in s19):
        try:
            v = int(s19)
            hx = hex(v)[2:]
            if len(hx) % 2: hx = "0" + hx
            add_cand_str(hx)
            add_cand_str(bytes.fromhex(hx).decode("latin1"))
        except Exception:
            pass

dbbi_no_grp5      = "".join(chunks13_7[:4] + chunks13_7[5:])
dbbi_no_grp4_5    = "".join(chunks13_7[:3] + chunks13_7[5:])
dbbi_zero_grp5    = "".join(chunks13_7[:4] + ["ooooooo"] + chunks13_7[5:])
dbbi_no_run13     = DBBI[:23] + DBBI[36:]
dbbi_zero_run13   = DBBI[:23] + ("o"*13) + DBBI[36:]
dbbi_no_3runs     = DBBI[:8] + DBBI[14:23] + DBBI[36:64] + DBBI[73:]
dbbi_zero_3runs   = DBBI[:8] + ("o"*6) + DBBI[14:23] + ("o"*13) + DBBI[36:64] + ("o"*9) + DBBI[73:]
dbbi_only_3runs   = DBBI[8:14] + DBBI[23:36] + DBBI[64:73]

for s in [
    dbbi_no_grp5, dbbi_no_grp4_5, dbbi_zero_grp5,
    dbbi_no_run13, dbbi_zero_run13, dbbi_no_3runs,
    dbbi_zero_3runs, dbbi_only_3runs
]:
    add_str_forms(s)

rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
cols_14 = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
rows_13_no7 = rows_14[:7] + rows_14[8:]
cols_13_no4 = cols_14[:4] + cols_14[5:]

msl_fefefe_cands = [
    "".join(map(str, rows_13_no7)) + "".join(map(str, cols_13_no4)),
    "".join(map(str, cols_13_no4)) + "".join(map(str, rows_13_no7)),
    "".join(map(str, rows_13_no7)),
    "".join(map(str, cols_13_no4)),
    "matrxsumlist",
    "matixsumlist",
]
for mc in msl_fefefe_cands:
    add_cand_str(mc)

for vec in [P_13, C_13]:
    try:
        add_cand_str(bytes(vec).decode("latin1"))
        add_cand_str("".join(map(str, vec)))
    except Exception:
        pass

candidatos_exp23 = sorted(list(set(c for c in candidatos_exp23 if c)))
print(f"[+] Total candidatos extraídos de Exp 23: {len(candidatos_exp23)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 23,
    "script_original": "experimento_23_dbbi_127_del_matrixsumlist.py",
    "total_candidatos": len(candidatos_exp23),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp23:
    b_utf8 = cand_str.encode("utf-8", errors="ignore")
    variants = [
        ("crudo", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest())
    ]
    for vname, pwb in variants:
        for cname, ct in candados_activos.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, pwb, md=md)
                if res:
                    tipo = res.get("tipo")
                    racha = res.get("racha", 0)
                    pkcs7 = res.get("pkcs7_valido", False)
                    
                    if tipo == "SECP256K1_HIT":
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_str[:60],
                            "variante": vname,
                            "md": md,
                            "detalle": res
                        }
                        resultados["hits_secp256k1"].append(hit_info)
                        print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                    elif racha >= 20:
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_str[:60],
                            "variante": vname,
                            "md": md,
                            "racha": racha,
                            "texto": res.get("texto_parcial", "")[:80]
                        }
                        resultados["hits_texto_racha"].append(hit_info)
                        print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                    elif pkcs7:
                        pad_len = res.get("pad_len", 0)
                        resultados["padding_validos"].append({
                            "candado": cname,
                            "candidato": cand_str[:40],
                            "variante": vname,
                            "md": md,
                            "pad_len": pad_len
                        })

resultados["total_evaluaciones"] = total_evals

out_json = respuestas_dir / "exp_023_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 23 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
