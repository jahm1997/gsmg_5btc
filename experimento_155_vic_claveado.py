#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 155: dbbi es un VIC straddling checkerboard (straddles 1,4),
pero con alfabeto claveado DESCONOCIDO. Probar palabras clave del puzzle
para construir el alfabeto y decodificar dbbi -> buscar ingles.
"""
import json, os, string, re

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"].translate(str.maketrans("abcdefghi","123456789"))

# construir alfabeto claveado estandar VIC: keyword + resto del alfabeto
def keyed_alphabet(keyword):
    kw=''.join(dict.fromkeys(keyword.upper()))  # dedupe preserving order
    rest=''.join(c for c in string.ascii_uppercase if c not in kw)
    return kw+rest  # 26 letras

def build_table(alpha):
    # 8 arriba (pos 0,2,3,5,6,7,8,9), 10 bajo '1' (10-19), 10 bajo '4' (40-49)
    # con 2 puntos insertados para llenar 28 posiciones como en FUBCDORA
    # Punto en pos 10 y 44 (los '10' y '44' -> '.')
    t={}
    top=alpha[:8]
    pos=[0,2,3,5,6,7,8,9]
    for p,l in zip(pos,top): t[str(p)]=l
    mid=alpha[8:18]
    for i,l in enumerate(mid): t['1'+str(i)]=l  # 10..19
    bot=alpha[18:28]
    for i,l in enumerate(bot): t['4'+str(i)]=l  # 40..49
    return t

def decode_vic(dstr, table, straddles=('1','4')):
    out=[]; i=0
    while i<len(dstr):
        c=dstr[i]
        if c in straddles and i+1<len(dstr):
            out.append(table.get(dstr[i:i+2],'?')); i+=2
        else:
            out.append(table.get(c,'?')); i+=1
    return ''.join(out)

keywords=["matrixsumlist","thispassword","theone","ciaobella","yinyang","yingyang",
          "salvation","gsmg","betterhalf","lucy","believe","salphaseion","cosmicduality",
          "causality","safenet","luna","giveit","justonesecond","jacquefresco","heisenberg",
          "theflowerblossomsthroughwhatseemstobeaconcretesurface","neo","oracle","architect",
          "thematrixhasyou","followthewhiterabbit","entertherabbithole"]
EN=set("THE AND YOU THIS THAT FOR NOT ARE WITH ONE HAVE WILL YOUR FROM THEY THEN WHAT WHEN MORE SOME JUST ONLY VERY WERE BEEN THEIR WOULD COULD SHOULD RABBIT KEY PASSWORD FIND THINK KNOW MUST GO COME SAY DO SEE THE".split())

best=[]
for kw in keywords:
    alpha=keyed_alphabet(kw)
    t=build_table(alpha)
    out=decode_vic(dbbi, t)
    # puntuar por palabras
    sc=sum(1 for w in EN if w in out)
    letters=len(set(out))
    best.append((sc, kw, out, letters))

best.sort(key=lambda x:-x[0])
print("=== mejores decodificaciones de dbbi (VIC claveado) ===")
for sc,kw,out,letters in best[:12]:
    print(f"  [{sc} palabras] kw={kw:24} letras_unicas={letters:2} -> {out[:50]}")
