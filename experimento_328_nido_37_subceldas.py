# -*- coding: utf-8 -*-
"""
Exp 328 - EL NIDO: las 37 subceldas del conejo, extraidas como DATO.

El poema del autor (#1710, 2020-01-14):
   "It might have shown you only one door,
    beware that the rabbits nest may contain a whole lot more."

Verificado por nosotros: la "unica puerta" es la URL, y las 192 celdas estan
determinadas al 100% por ella. Lo que NO esta en la URL es la capa 70x70:
el dibujo del conejo. Nunca se ha leido como dato.

Muestreo por SUBCELDA COMPLETA (mayoria), no por el pixel central.
"""
import collections, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
BASE=os.path.dirname(os.path.abspath(__file__))
im=Image.open(os.path.join(BASE,'puzzle.png')).convert('RGB'); px=im.load()
W,H=im.size; TOP=1047
NEG=(0,0,0); BLA=(255,255,255); AZU=(63,72,204); AMA=(255,242,0); FEF=(254,254,254)

def muestra(x0,y0,x1,y1):
    """color mayoritario de un rectangulo, con margen del 20% para evitar bordes"""
    mx=int((x1-x0)*0.2); my=int((y1-y0)*0.2)
    c=collections.Counter()
    for y in range(y0+my,y1-my):
        for x in range(x0+mx,x1-mx): c[px[x,y]]+=1
    return c.most_common(1)[0][0]

# --- capa 14x14
cw,ch=W/14,TOP/14
CELDA={}
for r in range(14):
    for c in range(14):
        CELDA[(r,c)]=muestra(int(c*cw),int(r*ch),int((c+1)*cw),int((r+1)*ch))
cnt=collections.Counter(CELDA.values())
print('capa 14x14 (muestreo por celda completa):')
for col,n in cnt.most_common(): print('   #%02X%02X%02X x%d'%(col[0],col[1],col[2],n))

# --- capa 70x70 (5x5 subceldas por celda)
sw,sh=cw/5,ch/5
SUB={}
for R in range(14):
    for C in range(14):
        for i in range(5):
            for j in range(5):
                x0=int(C*cw+j*sw); y0=int(R*ch+i*sh)
                x1=int(C*cw+(j+1)*sw); y1=int(R*ch+(i+1)*sh)
                SUB[(R*5+i,C*5+j)]=muestra(x0,y0,x1,y1)
print('\ncapa 70x70:', collections.Counter(SUB.values()).most_common())

# --- el DIBUJO: subceldas cuyo color difiere del color de su celda
dib=[]      # (r70,c70, color_sub, color_celda)
for (r,c),col in sorted(SUB.items()):
    R,C=r//5,c//5
    if col!=CELDA[(R,C)]: dib.append((r,c,col,CELDA[(R,C)]))
print('\n=== EL DIBUJO ===')
print('subceldas que NO coinciden con el color de su celda: %d'%len(dib))
tip=collections.Counter((d[2],d[3]) for d in dib)
for (cs,cc),n in tip.most_common():
    print('   sub #%02X%02X%02X dentro de celda #%02X%02X%02X : %d'%(cs[0],cs[1],cs[2],cc[0],cc[1],cc[2],n))

negras=[(r,c) for r,c,cs,cc in dib if cs==NEG]
otras=[(r,c,cs,cc) for r,c,cs,cc in dib if cs!=NEG]
print('\n  NEGRAS sobre celda no-negra (el conejo): %d'%len(negras))
print('  resto (dibujo inverso u otros colores)  : %d'%len(otras))
if otras: print('   ', otras[:20])

print('\n=== LAS %d SUBCELDAS, COMO DATO ==='%len(negras))
print('coordenadas (fila,col) en la retícula 70x70:')
print('  ',negras)
print('\nindice plano fila-major (r*70+c), 0-based:')
fm=[r*70+c for r,c in negras]
print('  ',fm)
print('\nindice plano columna-major (c*70+r), 0-based:')
cm=sorted(c*70+r for r,c in negras)
print('  ',cm)
print('\ncaja envolvente: filas %d..%d  cols %d..%d  (%dx%d)'%(
    min(r for r,c in negras),max(r for r,c in negras),
    min(c for r,c in negras),max(c for r,c in negras),
    max(r for r,c in negras)-min(r for r,c in negras)+1,
    max(c for r,c in negras)-min(c for r,c in negras)+1))
print('\nceldas 14x14 que toca el dibujo:')
tocadas=sorted({(r//5,c//5) for r,c in negras})
print('  %d celdas: %s'%(len(tocadas),tocadas))
print('  colores de esas celdas:', collections.Counter(CELDA[t] for t in tocadas).most_common())

print('\n=== EL DIBUJO RECORTADO ===')
r0=min(r for r,c in negras); r1=max(r for r,c in negras)
c0=min(c for r,c in negras); c1=max(c for r,c in negras)
S=set(negras)
for r in range(r0,r1+1):
    print('  %2d '%r + ''.join('#' if (r,c) in S else '.' for c in range(c0,c1+1)))
print('\nbits por filas de la caja (# = 1):')
bits=''.join('1' if (r,c) in S else '0' for r in range(r0,r1+1) for c in range(c0,c1+1))
print('  %s  (%d bits)'%(bits,len(bits)))
print('  como entero: %d'%int(bits,2))
json.dump({'subceldas':negras,'filamajor':fm,'colmajor':cm,'bits_caja':bits,
           'caja':[r0,c0,r1,c1],'celdas_tocadas':tocadas},
          open(os.path.join(BASE,'nido_37_subceldas.json'),'w'),indent=1)
print('\nguardado nido_37_subceldas.json')
