#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experimento 109: extraer la region oculta bajo la linea roja de puzzle.png
como imagenes legibles (crop + upscale)."""
import numpy as np, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
src = os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")
img = Image.open(src).convert("RGB")
arr = np.array(img)
h,w = arr.shape[:2]
r,g,b = arr[...,0].astype(int), arr[...,1].astype(int), arr[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90)
filas=np.where(rojo.mean(axis=1)>0.5)[0]
start=(filas.max()+1) if len(filas) else 1047
print("region oculta: y",start,"..",h-1, " (",w,"x",h-start,")")

region = img.crop((0,start,w,h))
region.save(os.path.join(BASE_DIR,"hal_sub_region_completa.png"))

# detectar el bloque de texto (filas con pixeles oscuros, en la mitad derecha/izquierda)
gray = np.array(region.convert("L"))
dark = gray<128
rows = dark.sum(axis=1)
ys = np.where(rows>2)[0]
# partir en dos bloques: el ojo (arriba) y el texto (abajo)
gaps=[]
for i in range(1,len(ys)):
    if ys[i]-ys[i-1] > 10:
        gaps.append((ys[i-1],ys[i]))
print("gaps:",gaps)
if gaps:
    ytxt0 = gaps[-1][1]
else:
    ytxt0 = 0
txt = region.crop((0,ytxt0,w,region.height))
txt = txt.resize((txt.width*2, txt.height*2), Image.LANCZOS)
txt.save(os.path.join(BASE_DIR,"hal_sub_texto.png"))
print("texto guardado: hal_sub_texto.png", txt.size)

# recorte del ojo
if gaps:
    eye = region.crop((0,0,w,gaps[0][1]))
    eye.save(os.path.join(BASE_DIR,"hal_sub_ojo.png"))
    print("ojo guardado: hal_sub_ojo.png", eye.size)

# tambien el texto del bloque izquierdo de la banda 0 (si existe)
full = img.crop((0,start,w,h))
print("listo")
