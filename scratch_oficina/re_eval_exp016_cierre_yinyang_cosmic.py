# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 16 (experimento_16_cierre_yinyang_cosmic.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_016_results.json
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

# 2. Extracción fiel de candidatos de Exp 16
img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
arr = np.array(img)
r_ch, g_ch, b_ch = arr[...,0].astype(int), arr[...,1].astype(int), arr[...,2].astype(int)
rojo = (r_ch > 150) & (g_ch < 90) & (b_ch < 90)
filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
if len(filas_rojas):
    arr = arr[:filas_rojas.min()]
h_img, w_img = arr.shape[:2]
ch_step, cw_step = h_img / 14.0, w_img / 14.0

grid_colors = [[None] * 14 for _ in range(14)]

for r in range(14):
    for c in range(14):
        sub = arr[int(r * ch_step):int((r + 1) * ch_step), int(c * cw_step):int((c + 1) * cw_step)]
        sr, sg, sb = sub[...,0].astype(int), sub[...,1].astype(int), sub[...,2].astype(int)
        if ((sr == 254) & (sg == 254) & (sb == 254)).sum() > 100:
            grid_colors[r][c] = "F"
        elif ((sr > 30) & (sr < 100) & (sg > 40) & (sg < 110) & (sb > 160)).sum() > 2000:
            grid_colors[r][c] = "B"
        elif ((sr > 200) & (sg > 200) & (sb < 100)).sum() > 2000:
            grid_colors[r][c] = "Y"
        elif tuple(int(v) for v in sub[5, 5]) == (0, 0, 0):
            grid_colors[r][c] = "K"
        else:
            grid_colors[r][c] = "W"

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

def cw_spiral(n=14):
    vis = [[False]*n for _ in range(n)]
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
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

ccw_coords = ccw_spiral(14)
cw_coords  = cw_spiral(14)
row_coords = [(r, c) for r in range(14) for c in range(14)]
col_coords = [(r, c) for c in range(14) for r in range(14)]

def get_yinyang_bits(coords, black_is_one=True):
    bits = []
    for r, c in coords:
        col = grid_colors[r][c]
        if col in ("K", "W", "F"):
            if col == "K":
                bits.append("1" if black_is_one else "0")
            else:
                bits.append("0" if black_is_one else "1")
    return "".join(bits)

yy_ccw_1 = get_yinyang_bits(ccw_coords, True)
yy_ccw_0 = get_yinyang_bits(ccw_coords, False)
yy_cw_1  = get_yinyang_bits(cw_coords, True)
yy_row_1 = get_yinyang_bits(row_coords, True)
yy_col_1 = get_yinyang_bits(col_coords, True)

k_rows = "".join(str(sum(1 for c in range(14) if grid_colors[r][c] == "K")) for r in range(14))
k_cols = "".join(str(sum(1 for r in range(14) if grid_colors[r][c] == "K")) for c in range(14))
wf_rows = "".join(str(sum(1 for c in range(14) if grid_colors[r][c] in ("W", "F"))) for r in range(14))
wf_cols = "".join(str(sum(1 for r in range(14) if grid_colors[r][c] in ("W", "F"))) for c in range(14))
w_rows  = "".join(str(sum(1 for c in range(14) if grid_colors[r][c] == "W")) for r in range(14))
w_cols  = "".join(str(sum(1 for r in range(14) if grid_colors[r][c] == "W")) for c in range(14))

YBP_CANDS = list(dict.fromkeys([
    "yellowblueprimes",
    "23571113171923",
    "23571113171923293137414347535961677173798389",
    "51923711131723",
    "23711131723519",
    "519",
    "23711131723",
    "1624405688104136152184",
    "4015216245688104136184",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "72331477179103127151167191",
    "111101110011110110010010",
    "000010001100001001101101",
    "f73d92",
    "F73D92",
    "0xf73d92",
    "0xF73D92",
    "08c26d",
    "16203154",
    "574061",
    "2476",
    "7624",
    "100",
    "143157",
    "157143",
]))

MSL_CANDS = list(dict.fromkeys([
    "matrixsumlist",
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "610876654997879",
    "8108108736759668",
    "846788910557675646467118795886",
    k_rows + k_cols,
    k_cols + k_rows,
    k_rows + wf_rows,
    k_rows + k_cols + wf_rows + wf_cols,
    "75689787857766776109752874888",
]))

LWB_CANDS = list(dict.fromkeys([
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "thispassword",
    "ireallyhopeyouretheoneciaobellao",
    "ireallyhopeyouretheone",
]))

YY_CANDS = list(dict.fromkeys([
    "yinyang",
    "yingyang",
    "taijitu",
    "86",
    "8686",
    "8586",
    "8685",
    "85186",
    "172",
    "42",
    "101010",
    "104",
    "103",
    "163",
    "164",
    "91",
    "92",
    "142",
    "143",
    "fefefe",
    "FEFEFE",
    "#fefefe",
    "#FEFEFE",
    "74",
    "85",
    yy_ccw_1,
    yy_ccw_0,
    yy_cw_1,
    yy_row_1,
    yy_col_1,
    hex(int(yy_ccw_1, 2))[2:],
    hex(int(yy_ccw_0, 2))[2:],
    hex(int(yy_row_1, 2))[2:],
    str(int(yy_ccw_1, 2)),
    str(int(yy_row_1, 2)),
    hashlib.sha256(yy_ccw_1.encode()).hexdigest(),
    k_rows,
    k_cols,
    wf_rows,
    wf_cols,
    k_rows + k_cols,
    wf_rows + wf_cols,
    k_rows + wf_rows,
    k_cols + wf_cols,
    k_rows + k_cols + wf_rows + wf_cols,
    w_rows + w_cols,
]))

candidatos_exp16 = set()

for ybp in YBP_CANDS:
    for msl in MSL_CANDS:
        for lwb in LWB_CANDS:
            for yy in YY_CANDS:
                for sep in ("", " "):
                    s = sep.join([ybp, msl, lwb, yy])
                    candidatos_exp16.add(s)

candidatos_exp16 = sorted(list(set(c for c in candidatos_exp16 if c)))
print(f"[+] Total candidatos extraídos de Exp 16: {len(candidatos_exp16)}")

# 3. Evaluación exhaustiva en paralelo contra los 3 candados
import multiprocessing

def _eval_chunk(chunk):
    local_evals = 0
    hits_secp = []
    hits_racha = []
    paddings = []
    for cand_str in chunk:
        b_utf8 = cand_str.encode("utf-8", errors="ignore")
        variants = [
            ("crudo", b_utf8),
            ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
            ("sha256_raw", hashlib.sha256(b_utf8).digest())
        ]
        for vname, pwb in variants:
            for cname, ct in candados_activos.items():
                for md in ["sha256", "md5"]:
                    local_evals += 1
                    res = evaluar_candidato_aes(ct, pwb, md=md)
                    if res:
                        tipo = res.get("tipo")
                        racha = res.get("racha", 0)
                        pkcs7 = res.get("pkcs7_valido", False)
                        if tipo == "SECP256K1_HIT":
                            hit_info = {
                                "candado": cname, "candidato": cand_str[:60],
                                "variante": vname, "md": md, "detalle": res
                            }
                            hits_secp.append(hit_info)
                            print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                        elif racha >= 20:
                            hit_info = {
                                "candado": cname, "candidato": cand_str[:60],
                                "variante": vname, "md": md, "racha": racha,
                                "texto": res.get("texto_parcial", "")[:80]
                            }
                            hits_racha.append(hit_info)
                            print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                        elif pkcs7:
                            paddings.append({
                                "candado": cname, "candidato": cand_str[:40],
                                "variante": vname, "md": md, "pad_len": res.get("pad_len", 0)
                            })
    return local_evals, hits_secp, hits_racha, paddings

if __name__ == '__main__':
    respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
    respuestas_dir.mkdir(exist_ok=True)

    num_workers = max(1, min(14, os.cpu_count() or 4))
    chunk_size = max(1, len(candidatos_exp16) // (num_workers * 4))
    chunks = [candidatos_exp16[i:i + chunk_size] for i in range(0, len(candidatos_exp16), chunk_size)]
    print(f"[+] Ejecutando en paralelo con {num_workers} procesos sobre {len(chunks)} chunks...")

    with multiprocessing.Pool(num_workers) as pool:
        chunk_results = pool.map(_eval_chunk, chunks)

    total_evals = 0
    all_hits_secp = []
    all_hits_racha = []
    all_paddings = []

    for evs, hs, hr, pads in chunk_results:
        total_evals += evs
        all_hits_secp.extend(hs)
        all_hits_racha.extend(hr)
        all_paddings.extend(pads)

    resultados = {
        "exp_id": 16,
        "script_original": "experimento_16_cierre_yinyang_cosmic.py",
        "total_candidatos": len(candidatos_exp16),
        "total_evaluaciones": total_evals,
        "hits_secp256k1": all_hits_secp,
        "hits_texto_racha": all_hits_racha,
        "padding_validos": all_paddings,
        "anomalias": []
    }

    out_json = respuestas_dir / "exp_016_results.json"
    out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\n[+] Re-evaluación Exp 16 Finalizada:")
    print(f"    - Evaluaciones ejecutadas: {total_evals}")
    print(f"    - Hits SECP256K1: {len(all_hits_secp)}")
    print(f"    - Hits Texto Racha >= 20: {len(all_hits_racha)}")
    print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(all_paddings)}")
    print(f"    - Guardado en: {out_json}")

