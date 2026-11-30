with open('MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

p_dbbi = html.find('id="dbbi"')
p_faed = html.find('id="faed"')
print("=== TARJETA DBBI ===")
print(html[p_dbbi:p_dbbi+800])
print("\n=== TARJETA FAED ===")
print(html[p_faed:p_faed+800])

