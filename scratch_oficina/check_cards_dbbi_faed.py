import json

data = json.load(open('gsmg_timeline_completo.json', encoding='utf-8'))
cards = data['tarjetas']
matches = [c for c in cards if any(k in (c['titulo'] + c['subtitulo'] + c['detalles']).lower() for k in ['dbbi', 'faed', 'youwon'])]
print(f"Total cards matching dbbi/faed/youwon: {len(matches)}")
for c in matches:
    print(f"Card {c['tarjeta_id']} | Exp {c['exp_id']} | {c['titulo'][:45]} | {c['subtitulo'][:50]}")
