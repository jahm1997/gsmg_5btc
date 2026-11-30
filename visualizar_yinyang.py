#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generar visualización limpia del tablero y analizar geometría del patrón 86/86."""
import numpy as np
from PIL import Image

img = np.array(Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\puzzle.png").convert("RGB"))
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)
rojo = (r>150)&(g<90)&(b<90); fr = np.where(rojo.mean(axis=1)>0.5)[0]
if len(fr): img = img[:fr.min()]
h,w = img.shape[:2]; N=14; ch,cw=h/N,w/N
r,g,b = img[...,0].astype(int), img[...,1].astype(int), img[...,2].astype(int)

BLUE=[(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW=[(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]
negro=(r<30)&(g<30)&(b<30)
def cell_slice(i,j): return (slice(int(i*ch),int((i+1)*ch)), slice(int(j*cw),int((j+1)*cw)))

# generar imagen limpia (S=celda)
S=60
out_bw = np.full((N*S,N*S,3), 255, dtype=np.uint8)   # blanco por defecto
out_full = np.full((N*S,N*S,3), 255, dtype=np.uint8)
for i in range(N):
    for j in range(N):
        y0,y1=i*S,(i+1)*S; x0,x1=j*S,(j+1)*S
        if (i,j) in BLUE:
            out_full[y0:y1,x0:x1]=[63,72,204]; out_bw[y0:y1,x0:x1]=[200,200,200]
        elif (i,j) in YELLOW:
            out_full[y0:y1,x0:x1]=[255,242,0]; out_bw[y0:y1,x0:x1]=[200,200,200]
        elif negro[cell_slice(i,j)].mean()>0.5:
            out_full[y0:y1,x0:x1]=[0,0,0]; out_bw[y0:y1,x0:x1]=[0,0,0]
        else:
            out_full[y0:y1,x0:x1]=[255,255,255]; out_bw[y0:y1,x0:x1]=[255,255,255]
# bordes de celda
for k in range(0,N*S,S):
    out_bw[k,:,:]=[128,128,128]; out_bw[:,k,:]=[128,128,128]
    out_full[k,:,:]=[128,128,128]; out_full[:,k,:]=[128,128,128]

Image.fromarray(out_full).save(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\visual_completa.png")
Image.fromarray(out_bw).save(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\visual_yinyang.png")
print("Imágenes guardadas: visual_completa.png y visual_yinyang.png")

# análisis geométrico del patrón negro/blanco
black_cells=[]; white_cells=[]
for i in range(N):
    for j in range(N):
        if (i,j) in BLUE or (i,j) in YELLOW: continue
        if negro[cell_slice(i,j)].mean()>0.5: black_cells.append((i,j))
        else: white_cells.append((i,j))
def centroid(cells):
    n=len(cells)
    return sum(r for r,c in cells)/n, sum(c for r,c in cells)/n
cb=centroid(black_cells); cw=centroid(white_cells)
print(f"\nCentroide negras: ({cb[0]:.2f},{cb[1]:.2f})")
print(f"Centroide blancas: ({cw[0]:.2f},{cw[1]:.2f})")
print(f"Centro del tablero: (6.5,6.5)")
print(f"Vector negras->blancas: ({cw[0]-cb[0]:.2f},{cw[1]-cb[1]:.2f})")
# distancia radial media (¿circular?)
def radial(cells):
    return np.mean([np.hypot(r-6.5, c-6.5) for r,c in cells])
print(f"\nRadio medio negras: {radial(black_cells):.2f}")
print(f"Radio medio blancas: {radial(white_cells):.2f}")
# filas/columnas con más negras
import collections
rows=collections.Counter(r for r,c in black_cells)
print(f"\nNegras por fila: {[rows.get(i,0) for i in range(14)]}")
