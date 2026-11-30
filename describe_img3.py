from PIL import Image
im = Image.open('img_3.png')
print("img_3 size:", im.size)
# Estadisticas basicas de color
colors = im.getcolors(maxcolors=1000000)
print("Unique colors:", len(colors) if colors else "> 1M")

