# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 24 (experimento_24_bateria_cierre_total.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_024_results.json
"""

import sys, os, hashlib, base64, re, json, itertools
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

# 2. Extracción fiel de candidatos de Exp 24
SOUP_RAW = (
    "d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e "
    "a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a "
    "f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c"
).replace(" ", "")

DBBI = SOUP_RAW[:91]
FAED = SOUP_RAW[91+104:]

d1 = [ord(c) - ord("a") + 1 for c in DBBI]
d0 = [ord(c) - ord("a") for c in DBBI]
f1 = [ord(c) - ord("a") + 1 for c in FAED]
f0 = [ord(c) - ord("a") for c in FAED]

candidatos_exp24 = set()

def add_cand_str(val_str: str):
    if val_str:
        candidatos_exp24.add(val_str)

for name, s in [("dbbi", DBBI), ("faed", FAED)]:
    pc = "".join("P" if ch in "bceg" else "C" for ch in s)
    runs = [(k, len(list(g))) for k, g in itertools.groupby(pc)]
    p_lens = [r[1] for r in runs if r[0] == "P"]
    c_lens = [r[1] for r in runs if r[0] == "C"]
    all_lens = [r[1] for r in runs]
    add_cand_str("".join(map(str, all_lens)))
    add_cand_str("".join(map(str, p_lens)))
    add_cand_str("".join(map(str, c_lens)))
    add_cand_str("".join(chr(ord("a") + (x - 1) % 26) for x in all_lens))
    add_cand_str("".join(chr(ord("a") + (x - 1) % 26) for x in p_lens))
    add_cand_str("".join(chr(ord("a") + (x - 1) % 26) for x in c_lens))

    only_P_chars = "".join(ch for ch in s if ch in "bceg")
    only_C_chars = "".join(ch for ch in s if ch not in "bceg")
    add_cand_str(only_P_chars)
    add_cand_str(only_C_chars)

for name, vals0, vals1 in [("dbbi", d0, d1), ("faed", f0, f1)]:
    diff_m9  = [(vals0[i+1] - vals0[i]) % 9 for i in range(len(vals0)-1)]
    diff_m10 = [(vals1[i+1] - vals1[i]) % 10 for i in range(len(vals1)-1)]
    add_cand_str("".join(map(str, diff_m9)))
    add_cand_str("".join(map(str, diff_m10)))

def vic_parse_tokens(digits_1_9: list[int], straddle_set: set[int]) -> list[int]:
    tokens = []
    i = 0
    n = len(digits_1_9)
    while i < n:
        d = digits_1_9[i]
        if d in straddle_set and i + 1 < n:
            tokens.append(d * 10 + digits_1_9[i+1])
            i += 2
        else:
            tokens.append(d)
            i += 1
    return tokens

for name, vals1 in [("dbbi", d1), ("faed", f1)]:
    for sname, sset in [("vic_14", {1, 4}), ("vic_2357", {2, 3, 5, 7}), ("vic_25", {2, 5}), ("vic_37", {3, 7})]:
        toks = vic_parse_tokens(vals1, sset)
        uniq = sorted(set(toks))
        add_cand_str("".join(map(str, toks)))
        vic_alpha_p32 = "FUBCDORA.LETHINGKYMVPS/JQZXW0123456789"
        std_alpha     = "abcdefghijklmnopqrstuvwxyz0123456789._"
        if len(uniq) <= len(std_alpha):
            map_std = {u: std_alpha[idx] for idx, u in enumerate(uniq)}
            map_p32 = {u: vic_alpha_p32[idx].lower() for idx, u in enumerate(uniq)}
            add_cand_str("".join(map_std[t] for t in toks))
            add_cand_str("".join(map_p32[t] for t in toks))

POEM_CLEAN = "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush"
URL_CLEAN  = "gsmg.io/theseedisplanted"
ARCH_CLEAN = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

for tname, txt in [("poem", POEM_CLEAN), ("url", URL_CLEAN), ("arch", ARCH_CLEAN)]:
    L = len(txt)
    for bname, vals1, vals0 in [("dbbi", d1, d0), ("faed", f1, f0)]:
        pos1, pos0 = 0, 0
        out1, out0 = [], []
        for v1, v0 in zip(vals1, vals0):
            pos1 = (pos1 + v1) % L
            out1.append(txt[pos1])
            pos0 = (pos0 + v0) % L
            out0.append(txt[pos0])
        add_cand_str("".join(out1))
        add_cand_str("".join(out0))

add_cand_str(DBBI[64:73])
add_cand_str(DBBI[64:])
add_cand_str(DBBI[:64])
add_cand_str(FAED[:64])
add_cand_str(FAED[64:])
add_cand_str(FAED[64:128])

candidatos_exp24 = sorted(list(set(c for c in candidatos_exp24 if c)))
print(f"[+] Total candidatos extraídos de Exp 24: {len(candidatos_exp24)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 24,
    "script_original": "experimento_24_bateria_cierre_total.py",
    "total_candidatos": len(candidatos_exp24),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp24:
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

out_json = respuestas_dir / "exp_024_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 24 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
