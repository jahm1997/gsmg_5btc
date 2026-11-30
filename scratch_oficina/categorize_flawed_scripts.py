# -*- coding: utf-8 -*-
import json
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
data = json.load(open(BASE_DIR / "scratch_oficina" / "inventario_falla1_scripts_ciegos.json", encoding="utf-8"))

print(f"Total scripts en el inventario: {len(data)}")

by_target = defaultdict(list)
by_flaw = defaultdict(list)
with_exp_id = []
without_exp_id = []

for item in data:
    targets = item.get("targets", [])
    if not targets:
        by_target["otro / generico"].append(item)
    else:
        for t in targets:
            by_target[t].append(item)
            
    matches = item.get("ratio_matches", [])
    if matches:
        by_flaw["ratio_o_filtro_explicito"].append(item)
    else:
        by_flaw["sin_oraculo_secp_ni_racha"].append(item)
        
    if item["exp_id"] is not None:
        with_exp_id.append(item)
    else:
        without_exp_id.append(item)

print("\n--- DISTRIBUCIÓN POR CANDADO OBJETIVO ---")
for t, lst in sorted(by_target.items(), key=lambda x: len(x[1]), reverse=True):
    print(f"  * {t}: {len(lst)} scripts")

print("\n--- DISTRIBUCIÓN POR TIPO DE FALLA ---")
print(f"  * Con filtro de ratio / texto estricto explícito: {len(by_flaw['ratio_o_filtro_explicito'])} scripts")
print(f"  * Sin validación de secp256k1 ni racha (oráculo ciego): {len(by_flaw['sin_oraculo_secp_ni_racha'])} scripts")

print(f"\n--- SCRIPTS CON ID DE EXPERIMENTO FORMAL ---")
print(f"  * Con Exp ID: {len(with_exp_id)} scripts")
print(f"  * Sin Exp ID (scripts utilitarios/ad-hoc): {len(without_exp_id)} scripts")

# Muestra de los primeros 10 con Exp ID
print("\nMuestra de los primeros 15 experimentos formales afectados:")
for item in sorted(with_exp_id, key=lambda x: x["exp_id"])[:15]:
    flaw_preview = item["ratio_matches"][0][1] if item["ratio_matches"] else "Sin filtro secp256k1"
    print(f"  - Exp {item['exp_id']:<4} | {item['filename']:<45} | Targets: {item['targets']} | Flaw: {flaw_preview[:40]}")
