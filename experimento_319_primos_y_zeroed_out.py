# -*- coding: utf-8 -*-
"""
Exp 319 - "prime numbers required" + "some characters need to be 'zeroed out'" (#8000, del AUTOR).
 A. AUDITORIA: el walkthrough dice que las posiciones de espiral de las 24 celdas de color
    "son todas miembros de A007522" (primos = 7 mod 8). Se comprueba una por una.
 B. Si no todas son primas: ESO es literalmente "algunos caracteres se ponen a cero".
    Cuantos sobreviven, cuantos se anulan, y que dicen.
 C. Controles: el reparto primo/no-primo no puede ser trivial.
"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
gen = json.load(open('tablero_genesis_14x14.json'))
URL = 'gsmg.io/theseedisplanted'

def espiral_ccw():
    t, b, l, r = 0, 13, 0, 13; out = []
    while t <= b and l <= r:
        out += [(rr, l) for rr in range(t, b+1)]
        out += [(b, c) for c in range(l+1, r+1)]
        if l < r: out += [(rr, r) for rr in range(b-1, t-1, -1)]
        if t < b: out += [(t, c) for c in range(r-1, l, -1)]
        t += 1; b -= 1; l += 1; r -= 1
    return out

def primo(n):
    if n < 2: return False
    i = 2
    while i*i <= n:
        if n % i == 0: return False
        i += 1
    return True

sp = espiral_ccw()
# las 192 celdas de la URL = la espiral menos el nucleo 2x2
nucleo = {(6,6),(6,7),(7,6),(7,7)}
sp192 = [p for p in sp if p not in nucleo]
print('espiral: %d celdas | sin el nucleo 2x2: %d' % (len(sp), len(sp192)))

color = [(i, p) for i, p in enumerate(sp192) if gen[p[0]][p[1]] in 'BY']
print('celdas de color encontradas: %d' % len(color))

print('\n=== A. AUDITORIA de "todas son A007522 (primos = 7 mod 8)" ===')
print(' idx0  celda   color  ?=7mod8  ?primo   caracter de la URL')
pos0 = []; esprimo = []
for i, p in color:
    ch = URL[i//8] if i//8 < len(URL) else '?'
    pr = primo(i); m7 = (i % 8 == 7)
    pos0.append(i); esprimo.append(pr)
    print('  %3d  (%2d,%2d)  %s     %-5s   %-5s   %s (car %d)' %
          (i, p[0], p[1], gen[p[0]][p[1]], m7, pr, ch, i//8))
print('\n  == 7 mod 8: %d/24' % sum((i % 8 == 7) for i in pos0))
print('  == PRIMOS : %d/24  <-- la afirmacion del walkthrough exige 24/24' % sum(esprimo))
print('  VEREDICTO: %s' % ('CORRECTA' if all(esprimo) else 'FALSA — no todas son primas'))
print('  primos  :', [i for i, pr in zip(pos0, esprimo) if pr])
print('  NO primos:', [i for i, pr in zip(pos0, esprimo) if not pr])

print('\n=== B. "some characters need to be zeroed out", leido literal ===')
print(' Si la regla es: de las 24 celdas de color, sobreviven las de posicion PRIMA')
print(' y el resto se pone a 0, entonces:')
viven = [(i, p) for (i, p), pr in zip(color, esprimo) if pr]
mueren = [(i, p) for (i, p), pr in zip(color, esprimo) if not pr]
print('   sobreviven: %d   se anulan: %d' % (len(viven), len(mueren)))
def desc(lst, nom):
    az = sum(1 for i, p in lst if gen[p[0]][p[1]] == 'B')
    am = sum(1 for i, p in lst if gen[p[0]][p[1]] == 'Y')
    chars = ''.join(URL[i//8] for i, p in lst)
    print('   %-12s azules %2d  amarillas %2d  | caracteres URL: %s' % (nom, az, am, chars))
    return az, am
desc(color, 'las 24'); a1, y1 = desc(viven, 'sobreviven'); a2, y2 = desc(mueren, 'se anulan')
print('\n   el bit 8 (color) de cada caracter: azul=1 amarillo=0')
bits_v = ''.join('1' if gen[p[0]][p[1]] == 'B' else '0' for i, p in viven)
bits_m = ''.join('1' if gen[p[0]][p[1]] == 'B' else '0' for i, p in mueren)
print('   sobreviven -> %s  (%d bits, valor %d)' % (bits_v, len(bits_v), int(bits_v, 2)))
print('   se anulan  -> %s  (%d bits, valor %d)' % (bits_m, len(bits_m), int(bits_m, 2)))

print('\n=== C. CONTROL: es trivial este reparto? ===')
m7 = [i for i in range(192) if i % 8 == 7]
pr7 = [i for i in m7 if primo(i)]
print(' posiciones 0-based == 7 mod 8 en 0..191: %d  -> primas: %d (%s)' % (len(m7), len(pr7), pr7))
print(' => el reparto 11/13 es FORZADO por la aritmetica: no depende del tablero.')
print('    cualquier tablero con las 24 de color en 7 mod 8 da exactamente estas 11.')
# y 1-based
pr1 = [i for i in m7 if primo(i+1)]
print(' en 1-based (pos = 8k): primas %d  -> %s' % (len(pr1), pr1))
print('    (ninguna, los multiplos de 8 nunca son primos)')
