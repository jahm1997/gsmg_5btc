import json

with open("scratch_oficina/inventario_falla1_scripts_ciegos.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total scripts in inventory: {len(items)}")
for it in items[26:50]:
    print(f"Exp {it.get('exp_id')}: {it.get('filename')}")
