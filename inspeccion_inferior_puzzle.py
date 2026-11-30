from PIL import Image
from collections import Counter

img = Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\puzzle.png")
w, h = img.size
print("Dimensiones:", w, h)

# Analizar colores y ubicaciones en la mitad inferior (y = 1047..1555)
color_bboxes = {}
color_counts = Counter()

for y in range(1045, h):
    for x in range(w):
        rgb = img.getpixel((x, y))[:3]
        hx = "%02x%02x%02x" % rgb
        color_counts[hx] += 1
        if hx not in color_bboxes:
            color_bboxes[hx] = [x, y, x, y, x, y] # minx, miny, maxx, maxy, first_x, first_y
        else:
            b = color_bboxes[hx]
            if x < b[0]: b[0] = x
            if y < b[1]: b[1] = y
            if x > b[2]: b[2] = x
            if y > b[3]: b[3] = y

print("Total colores unicos en y=1045..1555:", len(color_counts))

# Buscar colores raros o anomalias (por ejemplo, pocos pixeles, o en zonas raras)
print("\n--- Colores con pocos pixeles (< 100) en la parte inferior ---")
for hx, cnt in sorted(color_counts.items(), key=lambda kv: kv[1]):
    if cnt < 100:
        b = color_bboxes[hx]
        print(f"#{hx}: {cnt} px | bbox=({b[0]},{b[1]})..({b[2]},{b[3]}) | first=({b[4]},{b[5]})")

print("\n--- Top 30 colores mas frecuentes en la parte inferior ---")
for hx, cnt in color_counts.most_common(30):
    b = color_bboxes[hx]
    print(f"#{hx}: {cnt} px | bbox=({b[0]},{b[1]})..({b[2]},{b[3]}) | first=({b[4]},{b[5]})")

# Revisar especificamente el QR code
# Donde esta el QR code?
print("\n--- Analizando el QR code ---")
# El fondo gris abajo es #f2f2f2? Veamos que color es (500, 1100)
print("Color fondo inferior en (500, 1100):", "%02x%02x%02x" % img.getpixel((500, 1100))[:3])
print("Color en esquina inferior izquierda (20, 1300):", "%02x%02x%02x" % img.getpixel((20, 1300))[:3])

