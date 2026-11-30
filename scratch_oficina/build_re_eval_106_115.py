# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 106 al 115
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
                            
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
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

ybp_cands = ["BBBYBBBYBBY", "bbbybbbybby", "0x776", "776", "1910", "2476", "915", "23711131723"]
msl_cands = ["6108766549978798108108736759668", "610876654997879 8108108736759668", "matrixsumlist"]
lw_cands = ["ciaobella", "theone", "ciaobellao", "lastwordsbeforearchichoice"]

# =========================================================================
# EXPERIMENTO 106: Segmento Pata Madriguera + Texto Oculto
# =========================================================================
print("\n--- Procesando Experimento 106 ---")
cands_106 = set()

cands_106_base = [
    "00100010", "01000100", "10100010", "0x22", "0x44", "22", "44", "34", "68",
    "001000100", "101000100", "84", "phi196", "phi(196)", "totient84",
    "79163", "79 163", "79-163", "80164", "80 164", "80-164",
    "seedispla", "seedisplan", "eseeedispla", "32b9b2b2b234b9b83630",
    "7,4-7,12", "(7,4)(7,12)", "74712", "0x704070c",
    "rabbithole", "pata", "madriguera", "rabbittoyellow"
]
for c in cands_106_base:
    cands_106.add(c)
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_106.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(106, "experimento_106_segmento_pata_madriguera + texto_oculto", cands_106)

# =========================================================================
# EXPERIMENTO 107: Texto Submuestreado 7x
# =========================================================================
print("\n--- Procesando Experimento 107 ---")
cands_107 = set()
cands_107_base = [
    "7x", "scale7", "period7", "periodo7",
    "Roses are White, Violets are Blue.", "Roses are White, Violets are Blue",
    "Yellow has a number and so does Blue.", "Yellow has a number and so does Blue",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "beware that the rabbits nest may contain a whole lot more",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "rabbits nest may contain a whole lot more",
    "Hush hush.", "Hush hush", "hush hush", "hushhush", "HushHush"
]
for c in cands_107_base:
    cands_107.add(c)
    cands_107.add(c.lower())
    cands_107.add(''.join(ch for ch in c if ch.isalpha()))
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_107.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(107, "experimento_107_texto_7x", cands_107)

# =========================================================================
# EXPERIMENTO 108: Glifos del Texto Oculto
# =========================================================================
print("\n--- Procesando Experimento 108 ---")
cands_108 = set()
cands_108_base = [
    "glifos", "glyphs", "segmentacion", "bands",
    "banda0", "banda1", "banda2",
    "rosesarewhitevioletsareblue",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "door", "onedoor", "onlyonedoor",
    "puzzlepiece", "firstpuzzlepiece"
]
for c in cands_108_base:
    cands_108.add(c)
    cands_108.add(c.upper())
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_108.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(108, "experimento_108_glifos", cands_108)

# =========================================================================
# EXPERIMENTO 109: Extraer Región Oculta (hal_sub_texto, hal_sub_ojo)
# =========================================================================
print("\n--- Procesando Experimento 109 ---")
cands_109 = set()
cands_109_base = [
    "hal_sub_texto", "hal_sub_ojo", "sub_texto", "sub_ojo",
    "region_oculta", "regionoculta", "hidden_region", "hiddenregion",
    "redline", "belowredline", "bajolinearoja", "bajo_linea_roja",
    "y>1061", "y1061", "1061", "1047", "1048",
    "rabbitsnest", "the rabbits nest", "therabbitsnest",
    "whole lot more", "awholelotmore", "a whole lot more"
]
for c in cands_109_base:
    cands_109.add(c)
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_109.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(109, "experimento_109_extraer_region_oculta", cands_109)

# =========================================================================
# EXPERIMENTO 110: Segmento Pata (7,4) -> (7,12)
# =========================================================================
print("\n--- Procesando Experimento 110 ---")
cands_110 = set()

# Coordenadas y derivados exactos del script 110
cands_110_base = [
    "0x44", "44", "D", "0x22", "22", '"', "seedispla", "seedisplanted",
    "es eed ispla", "84", "163", "79", "1812", "0x714", "phi196", "totient84",
    "01000100", "00100010", "010001000", "001000100"
]
for c in cands_110_base:
    cands_110.add(c)
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_110.add(f"{ybp}{msl}{lw}{c}")
                cands_110.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(110, "experimento_110_segmento_pata", cands_110)

# =========================================================================
# EXPERIMENTO 111: Texto Crudo Continuo 1:1
# =========================================================================
print("\n--- Procesando Experimento 111 ---")
cands_111 = set()

cands_111_base = [
    "Roses are White, Violets are Blue. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "Roses are White, Violets are Blue. Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "beware that the rabbits nest may contain a whole lot more",
    "the rabbits nest may contain a whole lot more",
    "Hush hush.", "hush hush", "Hush hush", "hushhush",
    "Roses are White", "Violets are Blue", "Yellow has a number", "and so does Blue",
    "first puzzle piece", "the first puzzle piece"
]
for c in cands_111_base:
    cands_111.add(c)
    cands_111.add(c.lower())
    cands_111.add(''.join(ch for ch in c if ch.isalpha()))
    cands_111.add(''.join(ch for ch in c.lower() if ch.isalpha()))
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_111.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(111, "experimento_111_texto_crudo", cands_111)

# =========================================================================
# EXPERIMENTO 112: Opciones del Conejo
# =========================================================================
print("\n--- Procesando Experimento 112 ---")
cands_112 = set()

row_idx = [90, 91, 104, 105, 106, 107, 118]
col_idx = [6, 20, 34, 48, 62, 76, 90]

def sel_sub(s, idxs):
    return ''.join(s[k % len(s)] for k in idxs)

for name, idxs in [("row0", row_idx), ("col0", col_idx),
                   ("row1", [x+1 for x in row_idx]), ("col1", [x+1 for x in col_idx])]:
    cands_112.add(sel_sub(dbbi, idxs))
    cands_112.add(sel_sub(faed, idxs))

cands_112_base = [
    "4963942", "difcidb", "difc", "104", "714", "0x714", "1812", "21",
    "".join(str(x) for x in row_idx), "".join(str(x+1) for x in row_idx),
    "90,91,104,105,106,107,118", "RABBIT", "00000100"
]
for c in cands_112_base:
    cands_112.add(c)
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                cands_112.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(112, "experimento_112_opciones_conejo", cands_112)

# =========================================================================
# EXPERIMENTO 113: Conejo 130 Bits
# =========================================================================
print("\n--- Procesando Experimento 113 ---")
cands_113 = set()

# Sub-matriz 10x13 del conejo
sub_130 = np.array([
    [0,0,0,0,1,0,0,0,1,0,0,0,0],
    [0,0,0,0,1,1,0,1,1,0,0,0,0],
    [0,0,0,0,1,1,0,1,1,0,0,0,0],
    [0,0,0,1,1,1,1,1,1,1,0,0,0],
    [0,0,1,1,1,1,1,1,1,1,1,0,0],
    [0,1,1,0,1,1,1,1,1,0,1,1,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,1,1,1,1,1,0,0],
    [0,0,0,1,1,0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0,1,1,0,0,0]
])

def bits_to_ascii_113(bits):
    n = len(bits)//8*8
    return ''.join(chr(int(bits[k:k+8], 2)) for k in range(0, n, 8))

row_bits_113 = ''.join(str(v) for v in sub_130.flatten())
col_bits_113 = ''.join(str(v) for v in sub_130.T.flatten())

cands_113.add(row_bits_113)
cands_113.add(col_bits_113)
cands_113.add(bits_to_ascii_113(row_bits_113))
cands_113.add(bits_to_ascii_113(col_bits_113))
cands_113.add(bits_to_ascii_113(row_bits_113[::-1]))
cands_113.add(bits_to_ascii_113(col_bits_113[::-1]))
cands_113.add(hex(int(row_bits_113, 2))[2:])
cands_113.add(hex(int(col_bits_113, 2))[2:])

rowsum_113 = "".join(str(sum(row)) for row in sub_130)
colsum_113 = "".join(str(sum(sub_130[:, j])) for j in range(sub_130.shape[1]))
cands_113.add(rowsum_113)
cands_113.add(colsum_113)

for c in list(cands_113):
    if len(c) < 35:
        for ybp in ybp_cands[:3]:
            for msl in msl_cands[:1]:
                for lw in lw_cands[:2]:
                    cands_113.add(f"{ybp} {msl} {lw} {c}")

ejecutar_evaluacion(113, "experimento_113_conejo_130bits", cands_113)

# =========================================================================
# EXPERIMENTO 114: Carroll Orwell Espejos + Split 'b'
# =========================================================================
print("\n--- Procesando Experimento 114 ---")
cands_114 = set()

# 1) Carroll Orwell Espejos
opcion_a_terms = [
    'alphaandomega', 'alpha and omega', 'thealphaandtheomega', 'the alpha and the omega',
    'iamthealphaandtheomega', 'i am the alpha and the omega',
    'alpha', 'omega', 'alphaomega', 'alpha_omega', 'Alpha', 'Omega',
    'rebis', 'Rebis', 'azoth', 'Azoth', 'solveetcoagula', 'solve et coagula',
    'salphaseion', 'salphase', 'salphase_ion', 'salphion', 'salvation',
    'salvationphase', 'salpêtrière', 'salpetriere'
]
opcion_d_terms = [
    'underthespreadingchestnuttree', 'under the spreading chestnut tree',
    'underthespreadingchestnuttreeisoldyouandyou soldme',
    'isoldyouandyou soldme', 'isoldyouandyou sold me', 'i sold you and you sold me',
    'thegoldencountry', 'the golden country', 'goldencountry', 'golden country',
    'therabbitbittenpasture', 'the rabbit-bitten pasture', 'rabbitbittenpasture',
    'room101', 'Room 101', 'room 101', 'doublethink', 'newspeak', 'bigbrother',
    'big brother is watching you', 'war is peace', 'freedom is slavery', 'ignorance is strength',
    'winstonandjulia', 'winston and julia',
    'throughthelookingglass', 'through the looking-glass', 'through the looking glass',
    'woolandwater', 'wool and water', 'Wool and Water',
    'jabberwocky', 'Jabberwocky', 'lookingglass', 'thelookingglass',
    'tweedledumandtweedledee', 'humptydumpty', 'thewalrusandthecarpenter',
    'thealphabetcipher', 'alphabetcipher', 'doublets', 'wordladder',
    'follow_the_white_rabbit', 'follow_the_white_rabbit.png',
    'lucyintheskywithdiamonds', 'lucy in the sky with diamonds'
]
for term in opcion_a_terms + opcion_d_terms:
    cands_114.add(term)
    for ybp in ybp_cands[:3]:
        for msl in msl_cands[:1]:
            for lw in lw_cands[:2]:
                for sep in ['', ' ']:
                    cands_114.add(f"{ybp}{sep}{msl}{sep}{lw}{sep}{term}")

# 2) Split 'b'
parts_114 = dbbi.split('b')
def val_114(p):
    if not p: return 0
    return int(''.join(str('abcdefghi'.index(c)+1) for c in p))
vals_114 = [val_114(p) for p in parts_114]
order_rank = sorted(range(26), key=lambda i: (len(parts_114[i]), vals_114[i]))
alpha_rank = ''.join(string.ascii_uppercase[i] for i in order_rank)
order_val = sorted(range(26), key=lambda i: vals_114[i])
alpha_val = ''.join(string.ascii_uppercase[i] for i in order_val)

cands_114.add(''.join(parts_114))
cands_114.add(''.join(str(v) for v in vals_114))
cands_114.add(''.join(str(len(p)) for p in parts_114))
cands_114.add(alpha_rank)
cands_114.add(alpha_val)

M_114 = dict(zip('abcdefghi','123456789'))
digs_114 = [int(M_114[c]) for c in dbbi]
S_114 = {2, 3, 5, 7}
toks_114 = []
i_114 = 0
while i_114 < len(digs_114):
    dd = digs_114[i_114]
    if dd in S_114 and i_114 + 1 < len(digs_114):
        toks_114.append(dd * 10 + digs_114[i_114 + 1])
        i_114 += 2
    else:
        toks_114.append(dd)
        i_114 += 1
uniq_114 = sorted(set(toks_114))
def dec_114(alpha):
    mp = dict(zip(uniq_114, alpha))
    return ''.join(mp[t] for t in toks_114)

cands_114.add(dec_114(alpha_rank))
cands_114.add(dec_114(alpha_val))

ejecutar_evaluacion(114, "experimento_114_carroll_orwell_espejos + split_b", cands_114)

# =========================================================================
# EXPERIMENTO 115: Asalto Total Salph Inner + Las 3 Vías del Split 'b'
# =========================================================================
print("\n--- Procesando Experimento 115 ---")
cands_115 = set()

# 1) Frente 1: first hints y last commands
first_hints = [
    "theseedisplanted", "the seed is planted", "The seed is planted", "The seed is planted.",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "Roses are White, Violets are Blue. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "Roses are White, Violets are Blue.", "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "beware that the rabbits nest may contain a whole lot more",
    "the rabbits nest may contain a whole lot more",
    "rabbits nest may contain a whole lot more",
    "rabbitsnest", "the rabbits nest", "therabbitsnest",
    "Hush hush.", "Hush hush", "hush hush", "hushhush",
    "firstpuzzlepiece", "thefirstpuzzlepiece", "puzzlepiece"
]
last_commands = [
    "hashthetext", "HASH THE TEXT", "HASHTHETEXT", "hash the text",
    "sha256", "sha256sum", "openssl", "enter", "ENTER",
    "gobacktothefirstpuzzlepiece", "go back to the first puzzle piece",
    "beware", "BEWARE", "hushhush", "Hush hush"
]
for fh in first_hints:
    cands_115.add(fh)
    cands_115.add(hashlib.sha256(fh.encode('utf-8')).hexdigest())
    for lc in last_commands:
        cands_115.add(f"{fh}{lc}")
        cands_115.add(f"{fh} {lc}")
        cands_115.add(f"{lc}{fh}")
        cands_115.add(f"{lc} {fh}")

# 2) Frente 2: previous answers
prev_answers = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "the private keys belong to half and better half and they also need funds to live",
    "HALF AND BETTER HALF", "half and better half", "halfandbetterhalf",
    "BETTER HALF", "better half", "betterhalf",
    "CIAOBELLAO", "ciaobellao", "CIAOBELLA", "ciaobella",
    "THEONE", "theone", "THEMATRIXHASYOU", "thematrixhasyou",
    "THIS PASSWORD", "this password", "THISPASSWORD", "thispassword",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "causality", "Causality", "CAUSALITY"
]
for pa in prev_answers:
    cands_115.add(pa)

# 3) Split 'b' 3 vías
lens_115 = [len(p) for p in parts_114]
cands_115.add(''.join(str(x) for x in lens_115))
cands_115.add(''.join(chr(64+x) if 1<=x<=26 else '?' for x in lens_115))

acc_115 = []
t_115 = 0
for x in lens_115:
    t_115 += x
    acc_115.append(t_115)
cands_115.add(''.join(str(x) for x in acc_115))
cands_115.add(''.join(chr(65+(x%26)) for x in acc_115))
cands_115.add(''.join(chr(65+x) for x in lens_115))
cands_115.add(''.join(string.ascii_uppercase[i] for i in sorted(range(26), key=lambda i: (lens_115[i], i))))

cands_115.add("BLR")
cands_115.add("21218")
cands_115.add("2,12,18")
cands_115.add("194184178")
cands_115.add(''.join(str(v) for v in vals_114))
cands_115.add(''.join(chr(65+(v%26)) for v in vals_114))
cands_115.add(''.join(parts_114))
cands_115.add(''.join(p if len(p)==1 else '?' for p in parts_114))
cands_115.add(''.join(p[0] if p else '?' for p in parts_114))

ejecutar_evaluacion(115, "experimento_115_asalto_total_salph_inner + tres_vias", cands_115)

print("\n========================================================")
print("[+] BATCH 106-115 COMPLETADO EXITOSAMENTE AL 100%.")
print("========================================================")
