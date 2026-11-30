# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 12 (experimento_12_toe_y_salph_inner.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_012_results.json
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

# 2. Extracción fiel de candidatos de Exp 12
candidatos_exp12 = set()

S_VALS = ["32"]
H_VALS = ["42", "-42"]
Q_VALS = ["82", "28"]
B_VALS = ["25", "-16", "16", "26", "24", "-24", "36", "-36", "9", "4"]

for s_v, h_v, q_v, b_v in itertools.product(S_VALS, H_VALS, Q_VALS, B_VALS):
    forms = [
        f"# X 2 {s_v} {h_v} 4 Y 0 {q_v} {b_v} 15 #",
        f"#X2{s_v}{h_v}4Y0{q_v}{b_v}15#",
        f"X 2 {s_v} {h_v} 4 Y 0 {q_v} {b_v} 15",
        f"X2{s_v}{h_v}4Y0{q_v}{b_v}15",
        f"2{s_v}{h_v}40{q_v}{b_v}15",
    ]
    for f in forms:
        candidatos_exp12.add(f)
        candidatos_exp12.add(f[::-1])
        candidatos_exp12.add(f.lower())
        candidatos_exp12.add(f[::-1].lower())

coords_and_toe = [
    "# 51 52 28 0 Y 4 24 23 2 X #",
    "#5152280Y424232X#",
    "5152280Y424232X",
    "5152280424232",
    "51°52'28.0\"N 4°24'23.2\"E",
    "51° 52' 28.0\" N, 4° 24' 23.2\" E",
    "# 51 61- 28 0 Y 4 24 23 2 X #",
    "# 51 -16 28 0 Y 4 24 23 2 X #",
    "42",
    "theoryofeverything",
    "thetheoryofeverything",
    "answertoonlythispuzzlebutnothingelse",
    "answertotheultimatequestionoflifetheuniverseandeverything",
    "theanswertotheultimatequestionoflifetheuniverseandeverything",
    "hitchhikersguidetothegalaxy",
    "thehitchhikersguidetothegalaxy",
    "douglasadams",
    "deepthought",
]
for c in coords_and_toe:
    candidatos_exp12.add(c)
    candidatos_exp12.add(c.lower().replace(" ", ""))

P2_BASE = "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
other_door_cands = [
    P2_BASE.replace("0 1", "1 1"),
    "jacquefrescogivetitjustonesecondheisenbergsuncertaintyprinciple",
    "jacquefrescogivetitjustonesecondheisenberguncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenberguncertaintyprinciple",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe\n",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "followthewhiterabbit",
    "hashthetext",
    "HASHTHETEXT",
]
for od in other_door_cands:
    candidatos_exp12.add(od)

FIRST_HINTS = [
    "",
    "followthewhiterabbit",
    "Follow the white rabbit.",
    "Follow the white rabbit",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "asticker",
    "a sticker",
    "givetit",
    "giveit=givetit",
    "giveit = givetit",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhushgoodluck",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "hushhush",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "four first hint is your last command",
    "hashthetext",
    "HASHTHETEXT",
    "salphaseion",
    "SalPhaseIon",
    "salphation",
    "salvation",
    "cosmicduality",
    "CosmicDuality",
    "globallysupportingmygeneration",
    "purplepill",
    "infrared",
]

SOUP_TOKENS = [
    "",
    "thispassword",
    "enter",
    "thispasswordenter",
    "enterthispassword",
    "anstoo",
    "shabef",
    "shabefanstoo",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    "lastwordsbeforearchichoicethispassword",
    "lastwordsbeforearchichoicethispasswordenter",
    "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
    "matrixsumlistlastwordsbeforearchichoicethispasswordenteranstoo",
    "theone",
    "ciaobellao",
    "ciaobella",
]

for fh in FIRST_HINTS:
    candidatos_exp12.add(fh)
    for st in SOUP_TOKENS:
        if fh or st:
            candidatos_exp12.add(fh + st)
            candidatos_exp12.add(st + fh)
            candidatos_exp12.add(f"{fh} {st}".strip())
            candidatos_exp12.add(f"{st} {fh}".strip())

candidatos_exp12 = sorted(list(set(c for c in candidatos_exp12 if c)))
print(f"[+] Total candidatos extraídos de Exp 12: {len(candidatos_exp12)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 12,
    "script_original": "experimento_12_toe_y_salph_inner.py",
    "total_candidatos": len(candidatos_exp12),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp12:
    b_utf8 = cand_str.encode("utf-8", errors="ignore")
    # Exp 12 probó: ascii, sha1_hex, sha2_hex (doble sha256), sha1_raw, sha2_raw
    h1_hex = hashlib.sha256(b_utf8).hexdigest().encode("ascii")
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b_utf8).digest()
    h2_raw = hashlib.sha256(h1_raw).digest()
    variants = [
        ("crudo", b_utf8),
        ("sha256_hex", h1_hex),
        ("sha256_hex2", h2_hex),
        ("sha256_raw", h1_raw),
        ("sha256_raw2", h2_raw),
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

out_json = respuestas_dir / "exp_012_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 12 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
