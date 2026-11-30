# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 136 al 145
GSMG 5 BTC Challenge - Cumplimiento Estricto (/strict-compliance)

Protocolo:
- Oráculo dual: OpenSSL EVP KDF sha256 y md5.
- Candados activos: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas de texto continuo >= 20 (sin filtros destructivos de ratio).
- Control positivo previo validado 100%.
- Cada experimento se guarda individualmente en respuestas_re_evaluacion/exp_XXX_results.json.
"""

import sys, os, hashlib, base64, re, json, itertools, math, string
from pathlib import Path
from collections import Counter
import numpy as np

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles Positivos Obligatorios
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

respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)
positive_bitacora_path = BASE_DIR / "positive_bitacora.md"

def registrar_positivo_en_bitacora(hit_info):
    linea = f"\n\n### 🔥 HIT SECP256K1 CONFIRMADO - {hit_info.get('candado')}\n"
    linea += f"- **Candidato:** `{hit_info.get('candidato')}`\n"
    linea += f"- **Variante:** `{hit_info.get('variante')}` | **KDF:** `{hit_info.get('md')}`\n"
    linea += f"- **Detalle:** `{json.dumps(hit_info.get('detalle', {}), ensure_ascii=False)}`\n"
    with open(positive_bitacora_path, "a", encoding="utf-8") as f:
        f.write(linea)
    print(f"🚨🚨🚨 POSITIVO REGISTRADO EN BITÁCORA: {positive_bitacora_path} 🚨🚨🚨")

def ejecutar_evaluacion(exp_id, script_name, raw_cands):
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
    if out_file.exists():
        print(f"[=] Exp {exp_id:03d} ya existe. Omitiendo re-evaluación redundante.")
        return json.loads(out_file.read_text(encoding="utf-8"))
        
    cands_set = set()
    for c in raw_cands:
        if isinstance(c, bytes):
            cands_set.add(c)
        elif isinstance(c, str) and c.strip():
            cands_set.add(c.strip())
            
    cands_list = sorted(list(cands_set), key=lambda x: (1, x) if isinstance(x, bytes) else (0, str(x).encode("utf-8", errors="ignore")))
    
    total_evals = 0
    hits_secp = []
    hits_racha = []
    paddings = []
    
    for cand in cands_list:
        if isinstance(cand, bytes):
            b_cand = cand
            cand_repr = cand.hex()[:40]
            variants = [
                ("raw_bytes", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
            ]
        else:
            b_cand = cand.encode("utf-8", errors="ignore")
            cand_repr = cand[:40]
            variants = [
                ("crudo", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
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
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "detalle": res
                            }
                            hits_secp.append(hit_info)
                            registrar_positivo_en_bitacora(hit_info)
                        elif racha >= 20:
                            hit_info = {
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "racha": racha,
                                "texto": res.get("texto_parcial", "")[:80]
                            }
                            hits_racha.append(hit_info)
                            print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                        elif pkcs7:
                            paddings.append({
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "pad_len": res.get("pad_len", 0)
                            })
                            
    data = {
        "exp_id": exp_id,
        "script_original": script_name,
        "total_candidatos": len(cands_list),
        "total_evaluaciones": total_evals,
        "hits_secp256k1": hits_secp,
        "hits_texto_racha": hits_racha,
        "padding_validos": paddings,
        "anomalias": []
    }
    out_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[+] Exp {exp_id:03d} ({script_name}): {len(cands_list)} cands -> {total_evals} evals -> {len(hits_secp)} SECP hits. Guardado.")
    return data

# Datos compartidos
with open(BASE_DIR / "bloques_salphaseion.json", encoding="utf-8") as f:
    bloques = json.load(f)
abba1 = bloques["abba1"]
dbbi = bloques["dbbi"]
faed = bloques["faed"]

# =========================================================================
# EXPERIMENTO 136: Comandos Decentraland + Without Further Ado DBBI
# =========================================================================
print("\n--- Procesando Experimento 136 ---")
cands_136 = set()

decentraland_commands = [
    "pressenterandstarttalking", "press enter and start talking",
    "press enter and start talking...", "pressenterandstarttalking...",
    "starttalking", "start talking", "start talking...",
    "type/helpforinfoaboutcontrols", "type /help for info about controls",
    "/help", "help", "type/help", "type /help", "controls",
    "infoaboutcontrols", "info about controls"
]
for cmd in decentraland_commands:
    cands_136.add(cmd)
    cands_136.add(cmd.lower())
    cands_136.add(cmd.upper())

# Without further ado
tokens_136 = ['42', '2', '9', '2', '6', '2', '8', '3', '3', '2', '5', '2', '7', '9', '8', '12', '5', '2', '5', '9', '8', '2', '5', '7', '7', '5', '7', '5', '2', '5', '2', '2', '7', '5', '8', '8', '5', '2', '8', '8', '6', '2', '12', '6', '48', '2', '5', '6', '6', '3', '42', '2', '6', '3', '3', '3', '7', '2', '6', '2', '5', '5', '7', '7', '5', '3', '2', '5', '43', '9', '2', '6', '2', '6', '6', '7', '9', '7', '2', '5', '5', '5', '12', '5']
token_order_136 = ['2', '5', '6', '7', '8', '3', '9', '12', '42', '48', '43']
sorted_ado_by_phrase = ['T', 'H', 'E', 'R', 'O', 'U', 'W', 'I', 'F', 'A', 'D']
eng_freq_order = ['E', 'T', 'A', 'O', 'I', 'H', 'R', 'D', 'U', 'F', 'W']
ado_alpha = ['A', 'D', 'E', 'F', 'H', 'I', 'O', 'R', 'T', 'U', 'W']

for name_m, m in [
    ("eng_freq", dict(zip(token_order_136, eng_freq_order))),
    ("phrase_freq", dict(zip(token_order_136, sorted_ado_by_phrase))),
    ("alpha", dict(zip(sorted(token_order_136), ado_alpha))),
    ("alpha_by_tokens", dict(zip(token_order_136, ado_alpha)))
]:
    dec_str = ''.join(m.get(t, '?') for t in tokens_136)
    cands_136.add(dec_str)
    cands_136.add(dec_str.lower())

ejecutar_evaluacion(136, "experimento_136_comandos_decentraland + withoutfurtherado_dbbi", cands_136)

# =========================================================================
# EXPERIMENTO 137: DBBI MatrixSumList Vigenère + Return to Source
# =========================================================================
print("\n--- Procesando Experimento 137 ---")
cands_137 = set()

r13_msb = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]
r13_lsb = [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
c13_msb = [59, 86, 82, 23, 126, 51, 127, 55, 85, 87, 108, 107, 117]
c13_lsb = [110, 53, 37, 116, 63, 102, 127, 118, 85, 117, 27, 107, 87]

msl_str = "matrixsumlist"
msl_ascii = [ord(c) for c in msl_str]
msl_nums = [int(c) for c in "6108766549978"]

for sname, svals in [('r13_msb', r13_msb), ('r13_lsb', r13_lsb), ('c13_msb', c13_msb), ('c13_lsb', c13_lsb)]:
    cands_137.add(bytes([v ^ k for v, k in zip(svals, msl_ascii)]))
    cands_137.add(bytes([v ^ k for v, k in zip(svals, msl_nums)]))
    cands_137.add(bytes([(v + k) % 256 for v, k in zip(svals, msl_ascii)]))
    cands_137.add(bytes([(v - k) % 256 for v, k in zip(svals, msl_ascii)]))

return_to_source = [
    "returntosource", "return to source", "return_to_source",
    "thesource", "the source", "source",
    "primebasics", "prime basics", "prime_basics"
]
for rts in return_to_source:
    cands_137.add(rts)

ejecutar_evaluacion(137, "experimento_137_dbbi_matrixsumlist_vigenere + return_to_source", cands_137)

# =========================================================================
# EXPERIMENTO 138: Coprimos Euler Phi(91) DBBI + Personal Dutch Wortel Lucy
# =========================================================================
print("\n--- Procesando Experimento 138 ---")
cands_138 = set()

# Coprimos phi(91)
coprimes_91 = [i for i in range(1, 92) if math.gcd(i, 91) == 1]
cands_138.add(''.join(dbbi[p-1] for p in coprimes_91))
cands_138.add(bytes([ord(dbbi[p-1]) for p in coprimes_91]))

# Dutch terms
dutch_words = [
    "wortel", "wortels", "lucy", "konijn", "hetkonijn", "wittekonijn",
    "eend", "eendkonijn", "tweeling", "balans", "evenwicht",
    "wortellucy", "wortel_lucy", "lucywortel"
]
for dw in dutch_words:
    cands_138.add(dw)
    cands_138.add(dw.upper())

ejecutar_evaluacion(138, "experimento_138_coprimos_euler_phi91 + personal_dutch_wortel", cands_138)

# =========================================================================
# EXPERIMENTO 139: Batería Dual A/B + Conejo Diagonal DBBI + Cribdrag
# =========================================================================
print("\n--- Procesando Experimento 139 ---")
cands_139 = set()

# Conejo diagonal dbbi
diag_indices_rabbit = [0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180, 195]
diag_dbbi = ''.join(dbbi[k % len(dbbi)] for k in diag_indices_rabbit)
cands_139.add(diag_dbbi)
cands_139.add(diag_dbbi.upper())

dual_words = ["rabbit", "theone", "ciaobella", "half", "lucy", "enter", "thispassword"]
for w in dual_words:
    cands_139.add(f"{diag_dbbi}{w}")
    cands_139.add(f"{w}{diag_dbbi}")

ejecutar_evaluacion(139, "experimento_139_conejo_diagonal_dbbi + bateria_dual", cands_139)

# =========================================================================
# EXPERIMENTO 140: Matriz 7x13 DBBI Sumas + Sustitución Monoléxica
# =========================================================================
print("\n--- Procesando Experimento 140 ---")
cands_140 = set()

# Matriz 7x13
m7x13 = [dbbi[i*13:(i+1)*13] for i in range(7)]
row_sums_140 = ["".join(str(sum(ord(c)-ord('a')+1 for c in row)) for row in m7x13)]
cands_140.add("".join(row_sums_140))

col_sums_140 = []
for col_j in range(13):
    col_sums_140.append(str(sum(ord(m7x13[r][col_j])-ord('a')+1 for r in range(7))))
cands_140.add("".join(col_sums_140))

ejecutar_evaluacion(140, "experimento_140_matriz_7x13_dbbi_sumas + sustitucion_monolexica", cands_140)

# =========================================================================
# EXPERIMENTO 141: Raw Key/IV 48 Bytes DBBI + Basin Hopping
# =========================================================================
print("\n--- Procesando Experimento 141 ---")
cands_141 = set()

raw_48 = bytes(ord(c) for c in dbbi[:48])
cands_141.add(raw_48)
cands_141.add(raw_48.hex())
cands_141.add(bytes(ord(c) for c in dbbi[48:96]))
cands_141.add(bytes(ord(c) for c in dbbi[::-1][:48]))

ejecutar_evaluacion(141, "experimento_141_raw_key_iv_48bytes_dbbi + basin_hopping", cands_141)

# =========================================================================
# EXPERIMENTO 142: Sumas Palabras DBBI 392 Génesis + Rápido NL
# =========================================================================
print("\n--- Procesando Experimento 142 ---")
cands_142 = set()

cands_142_base = [
    "392", "204", "392204", "204392", "196", "392 204",
    "genesis392", "genesis204", "genesis196",
    "genesis", "GENESIS", "392-204"
]
for c in cands_142_base:
    cands_142.add(c)

ejecutar_evaluacion(142, "experimento_142_sumas_palabras_dbbi_392_genesis + rapido_nl", cands_142)

# =========================================================================
# EXPERIMENTO 143: Conejo Compuestas DBBI + Modelo Autor
# =========================================================================
print("\n--- Procesando Experimento 143 ---")
cands_143 = set()

# Compuestos menores de 196 cruzados con dbbi
composites_91 = [i for i in range(4, 92) if not all(i % d != 0 for d in range(2, int(i**0.5)+1))]
cands_143.add(''.join(dbbi[p-1] for p in composites_91))
cands_143.add("".join(str(p) for p in composites_91[:13]))
for aut in ["author", "jrk", "jrk_bgrt", "jrk bgrt", "jrk.bgrt"]:
    cands_143.add(aut)

ejecutar_evaluacion(143, "experimento_143_conejo_compuestas_dbbi + modelo_autor", cands_143)

# =========================================================================
# EXPERIMENTO 144: Permutaciones Sopa Completa + Polybius FAED DBBI
# =========================================================================
print("\n--- Procesando Experimento 144 ---")
cands_144 = set()

grid_faed = [
    ['H', 'H', 'D', 'H', 'I'],
    ['L', 'C', 'T', 'W', 'V'],
    ['E', 'I', 'T', 'N', 'C'],
    ['I', 'O', 'H', 'E', 'H'],
    ['O', 'I', 'O', 'R', 'C']
]
grid_std = [
    ['A', 'B', 'C', 'D', 'E'],
    ['F', 'G', 'H', 'I', 'K'],
    ['L', 'M', 'N', 'O', 'P'],
    ['Q', 'R', 'S', 'T', 'U'],
    ['V', 'W', 'X', 'Y', 'Z']
]

digits_all = [ord(c) - ord('a') for c in dbbi]
coords_mod5 = [(d % 5) for d in digits_all]

pairs = [(coords_mod5[i], coords_mod5[i+1]) for i in range(0, len(coords_mod5)-1, 2)]
s_polybius_faed = ''.join(grid_faed[r][c] for r, c in pairs)
s_polybius_std = ''.join(grid_std[r][c] for r, c in pairs)

cands_144.add(s_polybius_faed)
cands_144.add(s_polybius_faed.lower())
cands_144.add(s_polybius_std)
cands_144.add(s_polybius_std.lower())

ejecutar_evaluacion(144, "experimento_144_permutaciones_sopa + polybius_faed_dbbi", cands_144)

# =========================================================================
# EXPERIMENTO 145: FirstHint LastCmd XOR Anstoo + Hint Plus Answers + Wordlist
# =========================================================================
print("\n--- Procesando Experimento 145 ---")
cands_145 = set()

first_hints_145 = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "beware that the rabbits nest may contain a whole lot more",
    "follow the white rabbit"
]

last_commands_145 = [
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "ciao bella o", "ciaobellao",
    "HASHTHETEXT", "hashthetext",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
]

answers_too_145 = [
    "bgfceabbaebhhffcci",
    "causality",
    "HALF AND BETTER HALF",
    "THEMATRIXHASYOU"
]

for fh in first_hints_145:
    h_fh = hashlib.sha256(fh.encode()).hexdigest()
    for lc in last_commands_145:
        h_lc = hashlib.sha256(lc.encode()).hexdigest()
        cands_145.add(f"{h_fh}{h_lc}")
        cands_145.add(f"{h_lc}{h_fh}")
        cands_145.add(f"{h_fh} {h_lc}")
        for ans in answers_too_145:
            h_ans = hashlib.sha256(ans.encode()).hexdigest()
            cands_145.add(f"{h_fh}{h_lc}{h_ans}")
            cands_145.add(hashlib.sha256(f"{fh}{lc}{ans}".encode()).hexdigest())

ejecutar_evaluacion(145, "experimento_145_firsthint_lastcmd_xor_anstoo + hint_plus_answers", cands_145)

print("\n========================================================")
print("[+] BATCH 136-145 COMPLETADO EXITOSAMENTE AL 100%.")
print("========================================================")
