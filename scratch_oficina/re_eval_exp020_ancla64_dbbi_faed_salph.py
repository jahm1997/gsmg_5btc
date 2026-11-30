# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 20 (experimento_20_ancla64_dbbi_faed_salph.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_020_results.json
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

# 2. Extracción fiel de candidatos de Exp 20
SOUP_RAW = (
    "d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e "
    "a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a "
    "f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c"
).replace(" ", "")

DBBI = SOUP_RAW[:91]
FAED = SOUP_RAW[91+104:]

def is_prime(n: int) -> bool:
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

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

def ccw_spiral(r_tot, c_tot):
    vis = [[False]*c_tot for _ in range(r_tot)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    out = []
    for _ in range(r_tot*c_tot):
        out.append((r, c))
        vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < r_tot and 0 <= nc < c_tot and not vis[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

candidatos_exp20 = set()

def add_cand_str(val_str: str):
    if val_str:
        candidatos_exp20.add(val_str)

def generate_block_variants(name: str, block: str):
    n = len(block)
    orderings = [("lin", block), ("rev", block[::-1])]
    if n == 91:
        for R, C in [(7, 13), (13, 7)]:
            mat = [list(block[r*C:(r+1)*C]) for r in range(R)]
            col_read = "".join(mat[r][c] for c in range(C) for r in range(R))
            sp_read  = "".join(mat[r][c] for r, c in ccw_spiral(R, C))
            orderings.append((f"col_{R}x{C}", col_read))
            orderings.append((f"sp_{R}x{C}", sp_read))
    elif n == 570:
        for R, C in [(19, 30), (30, 19), (15, 38), (10, 57)]:
            mat = [list(block[r*C:(r+1)*C]) for r in range(R)]
            col_read = "".join(mat[r][c] for c in range(C) for r in range(R))
            sp_read  = "".join(mat[r][c] for r, c in ccw_spiral(R, C))
            orderings.append((f"col_{R}x{C}", col_read))
            orderings.append((f"sp_{R}x{C}", sp_read))

    pos_sets = {
        "none": set(),
        "pos64": {64},
        "pos104": {104},
        "pos103": {103},
        "pos64_104": {64, 104},
        "mult64": {k for k in range(64, n+1, 64)},
        "mult8": {k for k in range(8, n+1, 8)},
        "primes_8k7": {8*k + 7 for k in range(n) if 8*k + 7 <= n and is_prime(8*k + 7)},
        "primes_all_1b": {k for k in range(1, n+1) if is_prime(k)},
    }

    trans_1_9 = str.maketrans("abcdefghio", "1234567890")
    trans_0_8 = str.maketrans("abcdefghi", "012345678")

    for oname, seq in orderings:
        for cut in (64, 103, 104):
            if cut < len(seq):
                s_cut = seq[:cut]
                num_c = int(s_cut.translate(trans_1_9))
                hx_c  = hex(num_c)[2:]
                if len(hx_c) % 2: hx_c = "0" + hx_c
                add_cand_str(hx_c)
                try:
                    add_cand_str(bytes.fromhex(hx_c).decode("latin1"))
                except Exception:
                    pass

        for pname, pset in pos_sets.items():
            chars_zero = ["o" if (i+1) in pset else ch for i, ch in enumerate(seq)]
            s_zero = "".join(chars_zero).translate(trans_1_9)
            if s_zero.strip("0"):
                val = int(s_zero)
                hx = hex(val)[2:]
                if len(hx) % 2: hx = "0" + hx
                add_cand_str(hx)
                try:
                    add_cand_str(bytes.fromhex(hx).decode("latin1"))
                except Exception:
                    pass

            chars_del = [ch for i, ch in enumerate(seq) if (i+1) not in pset]
            if chars_del:
                s_del = "".join(chars_del).translate(trans_1_9)
                val_d = int(s_del)
                hx_d = hex(val_d)[2:]
                if len(hx_d) % 2: hx_d = "0" + hx_d
                add_cand_str(hx_d)
                try:
                    add_cand_str(bytes.fromhex(hx_d).decode("latin1"))
                except Exception:
                    pass

generate_block_variants("dbbi", DBBI)
generate_block_variants("faed", FAED)

point1_pieces = [
    "5876564378776778597535657667",
    "7467768954666564646797774775",
    "72331477179103127151167191",
    "BYYYBBBYBBB",
    "89DCFD",
    "64", "104", "103", "101010", "42",
]

soup_commands = [
    "",
    "thispassword",
    "enter",
    "enterthispassword",
    "thispasswordenter",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "anstoo",
]

for p1_val in point1_pieces:
    for cmd in soup_commands:
        for sep in ("", " "):
            s_a = (p1_val + sep + cmd) if cmd else p1_val
            s_b = (cmd + sep + p1_val) if cmd else p1_val
            add_cand_str(s_a)
            add_cand_str(s_b)

candidatos_exp20 = sorted(list(set(c for c in candidatos_exp20 if c)))
print(f"[+] Total candidatos extraídos de Exp 20: {len(candidatos_exp20)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 20,
    "script_original": "experimento_20_ancla64_dbbi_faed_salph.py",
    "total_candidatos": len(candidatos_exp20),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp20:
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

out_json = respuestas_dir / "exp_020_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 20 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
