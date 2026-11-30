#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probar alfabetos con clave (keyed) derivados de las palabras del puzzle."""
import json, string

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
M = dict(zip('abcdefghi','123456789'))
digits=[int(M[c]) for c in dbbi]
S={2,3,5,7}; tokens=[]; i=0
while i<len(digits):
    d=digits[i]
    if d in S and i+1<len(digits): tokens.append(d*10+digits[i+1]); i+=2
    else: tokens.append(d); i+=1
unique=sorted(set(tokens))

def keyed(keyword):
    kw=''.join(dict.fromkeys(keyword.upper()))
    rest=''.join(c for c in string.ascii_uppercase if c not in kw)
    return kw+rest

def decode(alpha):
    mp=dict(zip(unique, alpha))
    return ''.join(mp[t] for t in tokens)

keywords = ["salvation","salphaseion","salph","yellowblueprimes","matrixsumlist",
            "yinyang","yingyang","lastwordsbeforearchichoice","theone","causality",
            "thearchitect","neo","trinity","morpheus","oracle","keymaker"]
for kw in keywords:
    a = keyed(kw)
    txt = decode(a)
    # mostrar si contiene algo interesante o palabras
    print(f"{kw:28} -> {txt}")

print("\n--- buscando 'ying'/'yang'/'salvat'/'the' en las decodificaciones ---")
for kw in keywords:
    txt = decode(keyed(kw))
    low = txt.lower()
    hits = [w for w in ['ying','yang','salvat','the','neo','key','one','half','better'] if w in low]
    if hits:
        print(f"{kw}: contiene {hits} -> {txt}")
    # reverse
    txt2 = decode(keyed(kw)[::-1])
    low2 = txt2.lower()
    hits2 = [w for w in ['ying','yang','salvat','the','neo','key'] if w in low2]
    if hits2:
        print(f"{kw}(rev): contiene {hits2} -> {txt2}")
