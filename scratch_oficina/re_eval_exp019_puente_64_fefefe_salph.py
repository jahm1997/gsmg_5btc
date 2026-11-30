# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 19 (experimento_19_puente_64_fefefe_salph.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_019_results.json
"""

import sys, os, hashlib, base64, re, json
from pathlib import Path
from PIL import Image
import numpy as np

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

# 2. Extracción fiel de candidatos de Exp 19
img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
arr = np.array(img)[:1047, :1048]
ch, cw = 1047 / 14.0, 1048 / 14.0

grid = [["" for _ in range(14)] for _ in range(14)]
for r in range(14):
    for c in range(14):
        sub = arr[int(r*ch)+5:int((r+1)*ch)-5, int(c*cw)+5:int((c+1)*cw)-5]
        sr, sg, sb = sub[...,0].astype(int), sub[...,1].astype(int), sub[...,2].astype(int)
        if ((sr == 254) & (sg == 254) & (sb == 254)).sum() > 100:
            grid[r][c] = "F"
        elif ((sr > 30) & (sr < 100) & (sg > 40) & (sg < 110) & (sb > 160)).sum() > 1500:
            grid[r][c] = "B"
        elif ((sr > 200) & (sg > 200) & (sb < 100)).sum() > 1500:
            grid[r][c] = "Y"
        elif ((sr < 30) & (sg < 30) & (sb < 30)).mean() > 0.5:
            grid[r][c] = "K"
        else:
            grid[r][c] = "W"

col_coords = [(r, c) for c in range(14) for r in range(14)]
row_coords = [(r, c) for r in range(14) for c in range(14)]

def ccw_spiral(n=14):
    vis = [[False]*n for _ in range(n)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    out = []
    for _ in range(n*n):
        out.append((r, c))
        vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < n and 0 <= nc < n and not vis[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

def ulam_ccw(rows=14, cols=14, cr=7, cc=6):
    pos = [(cr, cc)]
    dirs = [(0,1),(-1,0),(0,-1),(1,0)]
    step=1; r,c=cr,cc
    while len(pos)<rows*cols:
        for di in range(4):
            dr,dc=dirs[di]
            for _ in range(step):
                r+=dr; c+=dc
                if 0<=r<rows and 0<=c<cols: pos.append((r,c))
            if di%2==1: step+=1
    return pos

p0_coords = ccw_spiral(14)
ul_coords = ulam_ccw(14, 14, 7, 6)

candidatos_exp19 = set()

def add_cand_str(val_str: str):
    if val_str:
        candidatos_exp19.add(val_str)

for tname, coords in [("col", col_coords), ("row", row_coords), ("p0", p0_coords), ("ulam", ul_coords)]:
    bits196 = "".join("1" if grid[r][c] in ("K", "B") else "0" for r, c in coords)
    idx_f = coords.index((7, 4))
    bits196_flipF = bits196[:idx_f] + "1" + bits196[idx_f+1:]
    bits196_delF  = bits196[:idx_f] + bits196[idx_f+1:]
    b64_first = bits196[:64]
    b64_second = bits196[64:128]
    b64_fromF = bits196[idx_f:idx_f+64]
    b128_first = bits196[:128]

    for bstr in [bits196, bits196_flipF, bits196_delF, b64_first, b64_second, b64_fromF, b128_first]:
        add_cand_str(bstr)
        if len(bstr) % 8 == 0 and len(bstr) > 0:
            raw_b = int(bstr, 2).to_bytes(len(bstr)//8, "big")
            add_cand_str(raw_b.hex())

    xor64 = int(b64_first, 2) ^ int(b64_second, 2)
    add_cand_str(f"{xor64:016x}")
    add_cand_str(f"{xor64:064b}")

    yy_coords = [(r, c) for r, c in coords if grid[r][c] in ("K", "W", "F")]
    idx_f_yy = yy_coords.index((7, 4))
    for pol_name, k_bit in [("K1", "1"), ("K0", "0")]:
        w_bit = "0" if k_bit == "1" else "1"
        yy172 = "".join(k_bit if grid[r][c] == "K" else w_bit for r, c in yy_coords)
        yy171_delF = yy172[:idx_f_yy] + yy172[idx_f_yy+1:]
        yy172_flipF = yy172[:idx_f_yy] + k_bit + yy172[idx_f_yy+1:]
        yy_half1 = yy172[:86]
        yy_half2 = yy172[86:]
        yy_xor86 = int(yy_half1, 2) ^ int(yy_half2, 2)
        yy_64a   = yy172[:64]
        yy_64b   = yy172[64:128]
        yy_xor64 = int(yy_64a, 2) ^ int(yy_64b, 2)

        for s in [
            yy172, yy171_delF, yy172_flipF, yy_half1, yy_half2,
            f"{yy_xor86:086b}", f"{yy_xor86:022x}", str(yy_xor86),
            yy_64a, yy_64b, f"{yy_xor64:016x}"
        ]:
            add_cand_str(s)

    k_pos1 = "".join(str(i+1) for i, (r, c) in enumerate(coords) if grid[r][c] == "K")
    w_pos1 = "".join(str(i+1) for i, (r, c) in enumerate(coords) if grid[r][c] in ("W", "F"))
    add_cand_str(k_pos1)
    add_cand_str(w_pos1)
    add_cand_str(k_pos1 + w_pos1)

base_tokens = [
    "thispassword", "enter", "enterthispassword", "thispasswordenter",
    "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
    "shabefourfirsthintisyourlastcommand", "anstoo", "shabefanstoo",
    "72331477179103127151167191", "23314712777179103151167191",
    "BYYYBBBYBBB", "10001110111", "0x477", "477", "1143",
    "100010011101110011111101", "89DCFD", "0x89DCFD",
    "6108766549978798108108736759668",
    "5876564378776778597535657667",
    "7467768954666564646797774775",
    "58765643787767785975356576677467768954666564646797774775",
    "64", "104", "103", "64104", "10464", "101010", "42", "fefefe", "FEFEFE",
]
for bt in base_tokens:
    add_cand_str(bt)

candidatos_exp19 = sorted(list(set(c for c in candidatos_exp19 if c)))
print(f"[+] Total candidatos extraídos de Exp 19: {len(candidatos_exp19)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 19,
    "script_original": "experimento_19_puente_64_fefefe_salph.py",
    "total_candidatos": len(candidatos_exp19),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp19:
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

out_json = respuestas_dir / "exp_019_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 19 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
