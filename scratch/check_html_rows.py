with open('MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Total lines:", len(lines))
print("First 20 lines:")
for l in lines[:20]:
    print(l, end="")
print("\nLast 30 lines:")
for l in lines[-30:]:
    print(l, end="")
