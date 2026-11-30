# -*- coding: utf-8 -*-
"""Exp 318b - control limpio: cuantas de las 86 blancas tienen un 101010 encima
en los CUATRO recorridos diagonales independientes (los _inv son la misma cadena al reves)."""
import json, sys, random
sys.stdout.reconfigure(encoding='utf-8')
gen=json.load(open('tablero_genesis_14x14.json'))
B=[[1 if ch in 'KB' else 0 for ch in r] for r in gen]
F=(7,4)
blancas=[(r,c) for r in range(14) for c in range(14) if gen[r][c] in 'WF']
def ords(G=None):
    o={}
    o['diag_rc']=sorted([(r,c) for r in range(14) for c in range(14)],key=lambda p:(p[0]-p[1],p[0]))
    o['antidiag']=sorted([(r,c) for r in range(14) for c in range(14)],key=lambda p:(p[0]+p[1],p[0]))
    zz=[]
    for s in range(27):
        d=[(r,s-r) for r in range(14) if 0<=s-r<14]; zz+= d if s%2==0 else d[::-1]
    o['zigzag_jpeg']=zz
    z2=[]
    for d in range(-13,14):
        col=[(r,r-d) for r in range(14) if 0<=r-d<14]; z2+= col if (d+13)%2==0 else col[::-1]
    o['zigzag_rc']=z2
    return o
O=ords()
def score(G,p):
    n=0
    for seq in O.values():
        s=''.join(str(G[r][c]) for r,c in seq); i=seq.index(p)
        if any(s[st:st+6] in ('101010','010101') for st in range(max(0,i-5),min(i,190)+1)): n+=1
    return n
sF=score(B,F)
todos=[(p,score(B,p)) for p in blancas]
print('FEFEFE %s -> %d de 4 recorridos diagonales' % (F,sF))
from collections import Counter
print('reparto de las 86 blancas:',dict(sorted(Counter(s for _,s in todos).items())))
cuatro=[p for p,s in todos if s==4]
print('blancas con 4 de 4: %d  %s' % (len(cuatro),cuatro))
print('-> el FEFEFE esta entre ellas:', F in cuatro, '| p empirica en el tablero real = %d/86 = %.3f'%(len(cuatro),len(cuatro)/86))
random.seed(318); N=5000; hits=0
ones=sum(map(sum,B))
for _ in range(N):
    bits=[1]*ones+[0]*(196-ones); random.shuffle(bits)
    R=[bits[i*14:(i+1)*14] for i in range(14)]
    wh=[(r,c) for r in range(14) for c in range(14) if R[r][c]==0]
    hits+= score(R,random.choice(wh))==4
print('control (%d tableros aleatorios, marca en blanca al azar): P(4 de 4) = %.4f (1 entre %.0f)'%(N,hits/N,N/max(hits,1)))
