# -*- coding: utf-8 -*-
"""
Exp 318 - "if you know how the array is indexed": el indexado POR DIAGONALES.
 A. la celda #FEFEFE contra la ley de jahm1997 (r-c) = 3 (mod 4)
 B. indices del FEFEFE en 8 recorridos diagonales (incl. zigzag JPEG). Busca 104/103/102.
 C. ventanas de 6 que contienen el FEFEFE en esos recorridos: 101010?
 D. control: lo mismo para las 86 blancas, para saber si el FEFEFE destaca
"""
import json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
gen = json.load(open('tablero_genesis_14x14.json'))
B = [[1 if ch in 'KB' else 0 for ch in r] for r in gen]
F = (7, 4)
color = [(r, c) for r in range(14) for c in range(14) if gen[r][c] in 'BY']
blancas = [(r, c) for r in range(14) for c in range(14) if gen[r][c] in 'WF']

print('=== A. el FEFEFE contra la ley (r-c) = 3 (mod 4) ===')
print(' FEFEFE en', F, ' r-c =', F[0]-F[1], ' -> (r-c) mod 4 =', (F[0]-F[1]) % 4)
print(' las 24 de color cumplen la ley:', sum((r-c) % 4 == 3 for r, c in color), '/24')
dens = collections.Counter(r-c for r, c in color)
print(' reparto de las 24 por diagonal r-c:', dict(sorted(dens.items())))
print(' diagonal del FEFEFE (r-c=%d) tiene %d celdas de color' % (F[0]-F[1], dens[F[0]-F[1]]),
      '<- la mas poblada' if dens[F[0]-F[1]] == max(dens.values()) else '')
ley = [(r, c) for r in range(14) for c in range(14) if (r-c) % 4 == 3]
bl_ley = [p for p in blancas if (p[0]-p[1]) % 4 == 3]
print(' casillas que cumplen la ley: %d/196 | blancas que la cumplen: %d/86 (%.1f%%)'
      % (len(ley), len(bl_ley), 100*len(bl_ley)/86))
print(' -> que el FEFEFE caiga en la ley NO es raro: pasa en %.0f%% de las blancas' % (100*len(bl_ley)/86))

print('\n=== B/C. indexado por diagonales ===')
def ordenes():
    o = {}
    o['diag_rc'] = sorted([(r, c) for r in range(14) for c in range(14)], key=lambda p: (p[0]-p[1], p[0]))
    o['antidiag_rc'] = sorted([(r, c) for r in range(14) for c in range(14)], key=lambda p: (p[0]+p[1], p[0]))
    # zigzag JPEG sobre r+c
    zz = []
    for s in range(27):
        d = [(r, s-r) for r in range(14) if 0 <= s-r < 14]
        zz += d if s % 2 == 0 else d[::-1]
    o['zigzag_jpeg'] = zz
    # zigzag sobre r-c
    zz2 = []
    for d in range(-13, 14):
        col = [(r, r-d) for r in range(14) if 0 <= r-d < 14]
        zz2 += col if (d+13) % 2 == 0 else col[::-1]
    o['zigzag_rc'] = zz2
    for k in list(o):
        o[k+'_inv'] = o[k][::-1]
    return o

def ventana(seq, p, s):
    return [st for st in range(max(0, p-5), min(p, 190)+1) if s[st:st+6] in ('101010', '010101')]

ords = ordenes()
objetivo = {102, 103, 104}
for n, seq in ords.items():
    assert len(set(seq)) == 196
    s = ''.join(str(B[r][c]) for r, c in seq)
    p = seq.index(F)
    idxs = {'0b': p, '1b': p+1}
    hit104 = objetivo & set(idxs.values())
    v = ventana(seq, p, s)
    base = sum(bool(ventana(seq, q, s)) for q in range(196))/196
    print('  %-16s idx 0b=%3d 1b=%3d %-18s | 101010 sobre F: %-5s (tasa base %.2f)'
          % (n, p, p+1, ('<== %s!' % sorted(hit104)) if hit104 else '', bool(v), base))

print('\n=== D. control: destaca el FEFEFE entre las 86 blancas? ===')
for n in ('zigzag_jpeg', 'diag_rc', 'antidiag_rc'):
    seq = ords[n]; s = ''.join(str(B[r][c]) for r, c in seq)
    con = [p for p in blancas if ventana(seq, seq.index(p), s)]
    print('  %-14s blancas con 101010 encima: %2d de 86 | el FEFEFE entre ellas: %s'
          % (n, len(con), F in con))
# cuantas blancas tienen indice 102/103/104 en ALGUN recorrido diagonal
cnt = 0
for p in blancas:
    if any((ords[n].index(p) in objetivo) or (ords[n].index(p)+1 in objetivo) for n in ords):
        cnt += 1
print('  blancas que caen en 102/103/104 en alguno de los 8 recorridos: %d de 86' % cnt)
