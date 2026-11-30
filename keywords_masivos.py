#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Búsqueda masiva de keywords para la sustitución de dbbi (54 tokens -> 26 letras)."""
import json, string, itertools

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
M = dict(zip('abcdefghi','123456789'))
digits=[int(M[c]) for c in dbbi]
S={2,3,5,7}; tokens=[]; i=0
while i<len(digits):
    d=digits[i]
    if d in S and i+1<len(digits): tokens.append(d*10+digits[i+1]); i+=2
    else: tokens.append(d); i+=1
unique=sorted(set(tokens))

def keyed(kw):
    kw=''.join(dict.fromkeys(kw.upper()))
    return kw + ''.join(c for c in string.ascii_uppercase if c not in kw)

def decode(sorted_alpha):
    mp=dict(zip(unique, sorted_alpha))
    return ''.join(mp[t] for t in tokens)

keywords = [
    # temática
    "salvation","salphaseion","salph","salvat","salvator","savior","saved",
    "cosmic","cosmicduality","duality","cosmic duality",
    "yellowblueprimes","matrixsumlist","lastwordsbeforearchichoice","thispassword",
    "yinyang","yingyang","ying yang","yin yang","betterhalf","halfandbetterhalf",
    "half","better","theone","the one","one",
    "lucy","Lucy","lucie","gsmg","GSMG","globallysupportingmygeneration","helpusbuildit",
    "usguysatgsmg","mygeneration","generation",
    # matrix
    "thematrixhasyou","THEMATRIXHASYOU","matrix","matrixreloaded","reloaded",
    "thearchitect","architect","neo","trinity","morpheus","oracle","keymaker",
    "merovingian","persephone","seraph","zion","thesource","source",
    "redpill","bluepill","purplepill","redblue","causality","choice","freewill",
    # frases
    "theprivatekeysbelongtohalfandbetterhalf","theyalsoneedfundstolive",
    "needfundstolive","promised","giveaway","salvationishere","salvationlieswithin",
    "whiterabbit","white rabbit","rabbit","alice","aliceinwonderland",
    "followthewhiterabbit","theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    # misc
    "candyflipping","lsd","psychedelic","mindexpanding","geestverruimend",
    "satoshi","nakamoto","genesis","thegenesisblock","halving","halfing",
    "santo","santa","sanctus","saint","holy","eternal","love","hope","faith","grace",
    "peace","soul","spirit","heaven","god","amen","hallelujah",
]

# probar cada keyword: keyed y reverse, mapeo sorted y mapeo aparición
def order_of_appearance():
    seen=[]; 
    for t in tokens:
        if t not in seen: seen.append(t)
    return seen

best=[]
for kw in keywords:
    for alpha in (keyed(kw), keyed(kw)[::-1]):
        for mp_list in (unique, order_of_appearance()):
            mp=dict(zip(mp_list, alpha))
            txt=''.join(mp[t] for t in tokens)
            low=txt.lower()
            # puntuación: presencia de palabras inglesas frecuentes
            score = sum(1 for w in ['the','and','you','ing','yang','ying','salv','one','key','half','better','are','not','for'] if w in low)
            if score >= 3:
                best.append((score, kw, txt))
                print(f"[{score}] {kw:30} -> {txt}")

best.sort(reverse=True)
print(f"\n--- mejores (score>=3) ---")
for s,kw,txt in best[:20]:
    print(f"[{s}] {kw}: {txt}")
if not best:
    print("Ninguna keyword dio texto con palabras frecuentes.")
