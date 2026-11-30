# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 5 (experimento_5_die_88bits.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_005_results.json
"""

import sys, os, hashlib, base64, re, json
from pathlib import Path
from itertools import combinations
from functools import lru_cache

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles positivos obligatorios
candados = cargar_4_candados(str(BASE_DIR))
# Conservar solo los 3 candados reales activos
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

# 2. Reconstrucción fiel de candidatos de Exp 5
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

a_indices = [i for i, ch in enumerate(DBBI) if ch == 'a']
Borrow_rail = [1 if (ord(DBBI[i]) - ord('a')) < (ord(M91[i]) - ord('A')) else 0 for i in range(91)]

triplets_to_drop = [
    ("drop_1_4_21_1based", {0, 3, 20}),
    ("drop_1_4_21_0based", {1, 4, 21}),
    ("drop_1_4_21_from_end", {90, 87, 70}),
    ("drop_three_a_s", set(a_indices)),
    ("drop_first_3", {0, 1, 2}),
    ("drop_last_3", {88, 89, 90}),
]

bit_maps = [
    ("fefefe_101010", lambda ch, i: "0" if ch in "bceg" else "1"),
    ("fefefe_010101", lambda ch, i: "1" if ch in "bceg" else "0"),
    ("parity_odd1", lambda ch, i: str((ord(ch) - ord('a') + 1) % 2)),
    ("parity_even1", lambda ch, i: str((ord(ch) - ord('a')) % 2)),
    ("borrow_1", lambda ch, i: str(Borrow_rail[i])),
    ("borrow_0", lambda ch, i: str(1 - Borrow_rail[i])),
    ("gt5", lambda ch, i: "1" if ch in "fghi" else "0"),
    ("lt5", lambda ch, i: "1" if ch in "abcd" else "0"),
]

T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"

candidatos_exp5 = set()

for tname, drop_set in triplets_to_drop:
    rem_indices = [i for i in range(91) if i not in drop_set]
    rem_str = "".join(DBBI[i] for i in rem_indices)
    candidatos_exp5.add(rem_str)
    for bname, bfunc in bit_maps:
        bits88 = "".join(bfunc(DBBI[i], i) for i in rem_indices)
        for rev_tag, b88 in [("fwd", bits88), ("rev", bits88[::-1])]:
            bytes_msb = bytes(int(b88[k:k+8], 2) for k in range(0, 88, 8))
            bytes_lsb = bytes(int(b88[k:k+8][::-1], 2) for k in range(0, 88, 8))
            for endian, bb in [("msb", bytes_msb), ("lsb", bytes_lsb)]:
                s_lat = bb.decode("latin1")
                candidatos_exp5.add(s_lat)
                candidatos_exp5.add(bb.hex())
                for t4 in ["yinyang", ""]:
                    candidatos_exp5.add(f"{s_lat}{T2}{T3}{t4}")
                    candidatos_exp5.add(f"{bb.hex()}{T2}{T3}{t4}")

# Búsqueda DP de 3 eliminaciones para 11 bytes ASCII
def find_3_deletions_for_ascii(bits91: str):
    valid_bytes = set(range(ord('0'), ord('9')+1)) | set(range(ord('A'), ord('Z')+1)) | set(range(ord('a'), ord('z')+1))
    @lru_cache(None)
    def solve(pos: int, del_left: int, lsb_first: bool):
        rem_bits = (91 - pos) - del_left
        if rem_bits == 0 and pos == 91:
            return [b""]
        if rem_bits <= 0 or rem_bits % 8 != 0 or del_left < 0:
            return []
        res = []
        for d in range(del_left + 1):
            if pos + 8 + d > 91: break
            window = bits91[pos : pos + 8 + d]
            seen_bytes = set()
            for drop_idxs in combinations(range(8 + d), d):
                drop_s = set(drop_idxs)
                b_str = "".join(window[m] for m in range(8 + d) if m not in drop_s)
                if lsb_first: b_str = b_str[::-1]
                b_val = int(b_str, 2)
                if b_val in valid_bytes and b_val not in seen_bytes:
                    seen_bytes.add(b_val)
                    sub = solve(pos + 8 + d, del_left - d, lsb_first)
                    for tail in sub:
                        res.append(bytes([b_val]) + tail)
                        if len(res) > 200: return res
        return res

    encontrados = []
    for lsb in (False, True):
        for rev in (False, True):
            s91 = bits91[::-1] if rev else bits91
            solve.cache_clear()
            ans = solve(0, 3, lsb)
            if ans:
                for a in ans[:50]:
                    encontrados.append(a.decode("ascii", errors="ignore"))
    return encontrados

for bname, bfunc in bit_maps:
    b91 = "".join(bfunc(DBBI[i], i) for i in range(91))
    dp_res = find_3_deletions_for_ascii(b91)
    for c in dp_res:
        candidatos_exp5.add(c)

# Limpiar candidatos vacíos
candidatos_exp5 = sorted(list(set(c for c in candidatos_exp5 if c)))
print(f"[+] Total candidatos extraídos de Exp 5: {len(candidatos_exp5)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 5,
    "script_original": "experimento_5_die_88bits.py",
    "total_candidatos": len(candidatos_exp5),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp5:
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
                        # Registrar padding válido estocástico para estudio
                        pad_len = res.get("pad_len", 0)
                        resultados["padding_validos"].append({
                            "candado": cname,
                            "candidato": cand_str[:40],
                            "variante": vname,
                            "md": md,
                            "pad_len": pad_len
                        })

resultados["total_evaluaciones"] = total_evals

# Guardar informe de respuestas completo
out_json = respuestas_dir / "exp_005_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 5 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
