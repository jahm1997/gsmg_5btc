# -*- coding: utf-8 -*-
"""Exp 317b - control de las diagonales alternadas que cruzan el #FEFEFE.
Candidatas = las celdas que el autor PODIA marcar (blancas del tablero, 86 + F)."""
import json, random, sys
sys.stdout.reconfigure(encoding='utf-8')
gen = json.load(open('tablero_genesis_14x14.json'))
G = [[1 if ch in 'KB' else 0 for ch in r] for r in gen]
F = (7, 4)
cands = [(r, c) for r in range(14) for c in range(14) if gen[r][c] in 'WF']
def run_len(G, r, c, dr, dc):
    """longitud del tramo alternado maximo que contiene (r,c) en la direccion dada"""
    n = 1; rr, cc = r, c
    while 0 <= rr+dr < 14 and 0 <= cc+dc < 14 and G[rr+dr][cc+dc] != G[rr][cc]:
        rr += dr; cc += dc; n += 1
    rr, cc = r, c
    while 0 <= rr-dr < 14 and 0 <= cc-dc < 14 and G[rr-dr][cc-dc] != G[rr][cc]:
        rr -= dr; cc -= dc; n += 1
    return n
D = {'fila': (0,1), 'col': (1,0), 'diag': (1,1), 'anti': (1,-1)}
def perfil(G, r, c): return {k: run_len(G, r, c, *d) for k, d in D.items()}
print('F', F, perfil(G, *F))
def stats(G, cands):
    both = [p for p in cands if run_len(G,*p,1,1) >= 6 and run_len(G,*p,1,-1) >= 6]
    anyd = [p for p in cands if max(perfil(G,*p).values()) >= 6]
    two = [p for p in cands if sum(v >= 6 for v in perfil(G,*p).values()) >= 2]
    return both, anyd, two
both, anyd, two = stats(G, cands)
print('candidatas (blancas+F):', len(cands))
print(' con AMBAS diagonales alternadas >=6 :', len(both), both)
print(' con >=2 de las 4 lineas alternadas>=6:', len(two), two)
print(' con alguna linea alternada >=6       :', len(anyd))
print(' suma de tramos de F:', sum(perfil(G,*F).values()), '| rango de F por suma entre candidatas:',
      1 + sum(sum(perfil(G,*p).values()) > sum(perfil(G,*F).values()) for p in cands), 'de', len(cands))
# control: tableros aleatorios con la misma densidad, marca en una blanca al azar
random.seed(317); N = 20000; hit = 0
ones = sum(map(sum, G))
for _ in range(N):
    bits = [1]*ones + [0]*(196-ones); random.shuffle(bits)
    R = [bits[i*14:(i+1)*14] for i in range(14)]
    wh = [(r, c) for r in range(14) for c in range(14) if R[r][c] == 0]
    p = random.choice(wh)
    hit += run_len(R,*p,1,1) >= 6 and run_len(R,*p,1,-1) >= 6
print('azar: P(marca al azar en blanca con ambas diagonales >=6) = %.4f  (1 entre %.0f)' % (hit/N, N/max(hit,1)))
