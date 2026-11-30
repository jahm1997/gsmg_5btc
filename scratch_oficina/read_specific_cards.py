import json

data = json.load(open('gsmg_timeline_completo.json', encoding='utf-8'))
cards = {c['tarjeta_id']: c for c in data['tarjetas']}

for cid in [6, 17, 31, 34, 50, 52]:
    if cid in cards:
        c = cards[cid]
        print(f"=== CARD {cid} (Exp {c['exp_id']}): {c['titulo']} ===")
        print(f"Subtitulo: {c['subtitulo']}")
        print(f"Detalles: {c['detalles']}")
        print(f"Metricas: {c['metricas']}\n")
