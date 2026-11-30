# -*- coding: utf-8 -*-
"""
Genera la lista maestra completa y rigurosa (/strict-compliance) de todos los experimentos
afectados por la Falla 1 (Oráculo Ciego de Ratio Imprimible / Descarte de Material Criptográfico).
"""

import json
import re
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
inventory = json.load(open(BASE_DIR / "scratch_oficina" / "inventario_falla1_scripts_ciegos.json", encoding="utf-8"))

# Filtrar y ordenar
# Primero los que tienen Exp ID numérico, ordenados por número de experimento
with_exp = [x for x in inventory if x["exp_id"] is not None]
with_exp.sort(key=lambda x: (x["exp_id"], x["filename"]))

# Luego los que no tienen Exp ID formal en el nombre
no_exp = [x for x in inventory if x["exp_id"] is None]
no_exp.sort(key=lambda x: x["filename"])

lines = []
lines.append("# 📋 LISTA MAESTRA DE EXPERIMENTOS AFECTADOS POR LA FALLA 1 (ORÁCULO CIEGO)")
lines.append("**Proyecto:** GSMG 5 BTC Challenge (`gsmg_5btc`)")
lines.append("**Protocolo:** `/strict-compliance` (Modo Cognitivo de 3.er Orden — Auditoría Exhaustiva Sin Excepción)")
lines.append("**Fecha:** 21 de Noviembre de 2026")
lines.append("")
lines.append("## 1. Declaración de Alcance y Criterio Técnico")
lines.append("Esta lista audita el 100% de los scripts del repositorio que atacaron los candados AES (`ct_p32_trailing`, `ct_salphaseion`, `ct_cosmic`) bajo un oráculo defectuoso:")
lines.append("1. **Filtro de Ratio Roto (`ratio >= 0.60..0.85`):** Scripts que descartaron planos con contenido binario o mixto. El plano real de Fase 3.2 tiene ratio `0,598`, y dos claves privadas SECP256K1 tienen ratio `~0,375`. Cualquier acierto real fue silenciado como ruido.")
lines.append("2. **Ausencia de Oráculo de Curva Elíptica:** Scripts que no verificaron la derivación de claves públicas contra `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (HALF) y `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` (LUCY).")
lines.append("3. **Falla 2 (`yinyang`):** Queda formalmente en **STANDBY**, para no lanzar piedras al vacío.")
lines.append("")
lines.append(f"**Total de Scripts Auditados en el Repositorio:** 1.518 scripts `.py`")
lines.append(f"**Total de Scripts Identificados con Falla 1:** **{len(inventory)} scripts** ({len(with_exp)} con ID formal de Experimento, {len(no_exp)} utilitarios/ad-hoc).")
lines.append("")
lines.append("---")
lines.append("")
lines.append(f"## 2. Inventario Exhaustivo de Experimentos Formales ({len(with_exp)} Scripts con Exp ID)")
lines.append("")
lines.append("| Exp # | Archivo Script | Candados Atacados | Línea / Condición del Defecto (Filtro Ciego) |")
lines.append("|---|---|---|---|")

for item in with_exp:
    exp_num = f"Exp {item['exp_id']}"
    fname = f"`{item['filename']}`"
    targets = ", ".join(item["targets"]) if item["targets"] else "AES genérico"
    
    flaw_desc = ""
    if item["ratio_matches"]:
        # Tomar la primera coincidencia representativa
        line_no, line_code = item["ratio_matches"][0]
        # Limpiar caracteres de tabla markdown
        line_code_clean = line_code.replace("|", "\\|")[:65]
        flaw_desc = f"L{line_no}: <code>{line_code_clean}</code>"
    else:
        flaw_desc = "Sin oráculo SECP256K1 ni racha (solo texto rígido)"
        
    lines.append(f"| **{exp_num}** | {fname} | {targets} | {flaw_desc} |")

lines.append("")
lines.append("---")
lines.append("")
lines.append(f"## 3. Scripts Ad-hoc / Utilitarios Afectados ({len(no_exp)} Scripts)")
lines.append("")
lines.append("| Archivo Script | Candados Atacados | Línea / Condición del Defecto (Filtro Ciego) |")
lines.append("|---|---|---|")

for item in no_exp:
    fname = f"`{item['filename']}`"
    targets = ", ".join(item["targets"]) if item["targets"] else "AES genérico"
    flaw_desc = ""
    if item["ratio_matches"]:
        line_no, line_code = item["ratio_matches"][0]
        line_code_clean = line_code.replace("|", "\\|")[:65]
        flaw_desc = f"L{line_no}: <code>{line_code_clean}</code>"
    else:
        flaw_desc = "Sin oráculo SECP256K1 ni racha"
    lines.append(f"| {fname} | {targets} | {flaw_desc} |")

out_md = BASE_DIR / "LISTA_MAESTRA_EXPERIMENTOS_FALLA1_ORACULO.md"
out_md.write_text("\n".join(lines), encoding="utf-8")
print(f"[+] Documento generado exitosamente: {out_md}")
print(f"Total líneas escritas: {len(lines)}")
