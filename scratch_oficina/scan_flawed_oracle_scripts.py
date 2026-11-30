# -*- coding: utf-8 -*-
"""
Auditoría Estricta (/strict-compliance) de la Falla 1:
Identifica TODOS los scripts de experimentos en el repositorio que evaluaron
candados AES pero utilizaron un oráculo ciego (filtros de ratio imprimible >= 0.6..0.85,
ausencia de validación SECP256K1, descarte de bloques binarios/mixtos).
"""

import os
import re
from pathlib import Path
import json

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

py_files = sorted(list(BASE_DIR.glob("*.py")) + list((BASE_DIR / "scratch_oficina").glob("*.py")))

flawed_scripts = []

# Regex para detectar si el script hace cripto / AES / decrypt
crypto_keywords = [
    r"ct_p32", r"ct_salphaseion", r"ct_cosmic", r"p32_trailing", r"salph_inner",
    r"AES", r"EVP_BytesToKey", r"openssl", r"evaluar_candidato"
]

# Regex para detectar oráculo con ratio o filtro estricto de texto
ratio_patterns = [
    r"printable",
    r"ratio",
    r"0\.[6789]\d*",
    r"is_english",
    r"is_printable",
    r"len\(.*?\)\s*==\s*64",
    r"is_wif",
    r"racha"
]

for p in py_files:
    if p.name.startswith("test_variante_") or p.name in ["gsmg_oracle.py", "gsmg_env.py"]:
        continue # Oráculos ya corregidos de esta sesión
    try:
        content = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    
    # 1. ¿Es un script de prueba contra candados?
    targets_found = []
    for cand in ["ct_p32_trailing", "p32_trailing", "ct_salphaseion", "salph_inner", "ct_cosmic", "cosmic"]:
        if cand in content:
            targets_found.append(cand)
            
    if not targets_found and not any(re.search(kw, content, re.IGNORECASE) for kw in [r"EVP_BytesToKey", r"AES.new"]):
        continue

    # 2. ¿Tiene verificación de SECP256K1 contra 1GSMG1 o 17ucy1?
    has_secp = "1GSMG1" in content or "17ucy1" in content or "secp256k1" in content.lower()
    uses_good_oracle = "evaluar_candidato_aes" in content and "gsmg_oracle" in content

    # 3. Detectar si usa ratio imprimible o umbral
    ratio_matches = []
    for line_num, line in enumerate(content.splitlines(), 1):
        # Buscar patrones de ratio como: sum(1 for c in ... ) / len(...) >= 0.7
        if any(term in line.lower() for term in ["printable", "ratio", "ascii"]) and any(op in line for op in [">=", ">", "=="]):
            if any(num in line for num in ["0.6", "0.65", "0.7", "0.75", "0.8", "0.85", "70", "75", "80", "85"]):
                ratio_matches.append((line_num, line.strip()))
        elif "is_english" in line or "is_printable" in line or "is_wif" in line:
            ratio_matches.append((line_num, line.strip()))

    # Extraer ID del experimento del nombre o contenido
    exp_match = re.search(r"exp(?:erimento)?_?(\d+)", p.name, re.IGNORECASE)
    exp_id = int(exp_match.group(1)) if exp_match else None

    # Si ataca candados y o bien tiene ratio matches, o no tiene chequeo secp/oráculo bueno:
    if ratio_matches or (targets_found and not uses_good_oracle):
        flawed_scripts.append({
            "path": str(p),
            "filename": p.name,
            "exp_id": exp_id,
            "targets": list(set(targets_found)),
            "ratio_matches": ratio_matches[:5],
            "has_secp": has_secp,
            "uses_good_oracle": uses_good_oracle,
            "lines_total": len(content.splitlines())
        })

print(f"Total scripts auditados: {len(py_files)}")
print(f"Total scripts que atacaron candados con oráculo defectuoso/ciego (Falla 1): {len(flawed_scripts)}")

# Guardar informe preliminar
out_file = BASE_DIR / "scratch_oficina" / "inventario_falla1_scripts_ciegos.json"
out_file.write_text(json.dumps(flawed_scripts, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"[+] Inventario guardado en {out_file}")
