# -*- coding: utf-8 -*-
"""
Exp 317 - El codigo fuente de la home (gsmg.io, retiro 2026) leido entero.
 A. inventario de etiquetas, clases, ids, atributos data-*
 B. colores del CSS: cual es unico, donde esta #fefefe
 C. numeros del JS/CSS: sumas y coincidencias con numeros del puzzle, CON CONTROL
 D. el finalGrid contra el tablero Genesis; que valor le da el autor a la celda #FEFEFE
 E. "fefefe is 101010 if you know how the array is indexed": ventanas de 6 que contienen
    la celda F y leen 101010/010101, en 8 recorridos, contra la tasa base de cualquier celda
"""
import re, json, random, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
S = open('gsmg_home.html', encoding='utf-8').read().replace('\r', '')

print('=== A. ETIQUETAS ===')
tags = re.findall(r'<([a-zA-Z][a-zA-Z0-9]*)\b', S)
ct = collections.Counter(t.lower() for t in tags)
print(' etiquetas totales:', len(tags), ' distintas:', len(ct))
print(' ', dict(ct.most_common()))
cls = re.findall(r'class="([^"]+)"', S)
clsw = collections.Counter(w for c in cls for w in c.split())
print(' atributos class:', len(cls), ' clases distintas usadas en HTML:', len(clsw))
print(' ids:', re.findall(r'\bid="([^"]+)"', S))
print(' data-*:', re.findall(r'(data-[a-z]+)="([^"]*)"', S))
print(' aria-hidden="true":', S.count('aria-hidden="true"'))
print(' img src:', collections.Counter(re.findall(r'src="([^"]+)"', S)))
print(' hrefs:', re.findall(r'href="([^"]+)"', S))
print(' comentarios HTML:', re.findall(r'<!--(.*?)-->', S, re.S))

print('\n=== B. COLORES ===')
cols = re.findall(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b', S)
cc = collections.Counter(c.lower() for c in cols)
print(' hex distintos:', len(cc))
for c, n in cc.most_common():
    print('   %-8s x%d' % (c, n))
i = S.lower().find('#fefefe')
sel = S.rfind('}', 0, i); sel = S[sel+1:S.find('{', sel)].strip()
print(' #fefefe aparece', S.lower().count('fefefe'), 'vez/veces; selector:', sel)
print(' blancos puros (#fff/#ffffff) en el CSS:', cc.get('#fff', 0) + cc.get('#ffffff', 0))

print('\n=== C. NUMEROS DEL SCRIPT ===')
js = S[S.find('<script>'):S.find('</script>')]
waits = [int(x) for x in re.findall(r'wait\((\d+)\)', js)]
print(' wait():', waits, ' suma', sum(waits))
print(' setTimeout:', re.findall(r'setTimeout\([^,]+,\s*(\d+)', js))
print(' bucles (<N):', re.findall(r'<\s*(\d+);', js))
gl = re.search(r'glyphs = "([^"]+)"', js).group(1)
print(' glyphs: len', len(gl), '| "01"x', gl.count('01'), '| cola', gl.lstrip('01'), len(gl.lstrip('01')))
css_s = [float(x) for x in re.findall(r'(\d+\.?\d*)s\b', S[:S.find('</style>')])]
print(' tiempos CSS (s):', len(css_s), 'valores; suma %.2f' % sum(css_s))
print(' rotateY 22700deg = %.4f vueltas' % (22700/360))

print('\n=== D. finalGrid vs tablero Genesis ===')
rows = re.findall(r'"((?:[01] ){13}[01])"', js)
G = [r.replace(' ', '') for r in rows]
gen = json.load(open('tablero_genesis_14x14.json'))
B = [''.join('1' if ch in 'KB' else '0' for ch in r) for r in gen]
print(' filas:', len(G), ' bits iguales:', sum(a == b for a, b in zip(''.join(G), ''.join(B))), '/196')
F = [(r, c) for r in range(14) for c in range(14) if gen[r][c] == 'F'][0]
print(' celda #FEFEFE en el Genesis:', F, '-> el autor la imprime como', G[F[0]][F[1]])
print(' amarillas (Y) impresas como:', set(G[r][c] for r in range(14) for c in range(14) if gen[r][c] == 'Y'),
      '| azules (B):', set(G[r][c] for r in range(14) for c in range(14) if gen[r][c] == 'B'))
joined = '\n'.join(rows)
idx = F[0]*28 + F[1]*2
print(' indice de F en la cadena finalGrid.join("\\n"):', idx, '(char %r)' % joined[idx], '| finalGrid[%d][%d]' % (F[0], F[1]*2))

print('\n=== E. "101010" alrededor de la celda F, con control ===')
def orders():
    rm = [(r, c) for r in range(14) for c in range(14)]
    cm = [(r, c) for c in range(14) for r in range(14)]
    sn = [(r, c if r % 2 == 0 else 13-c) for r in range(14) for c in range(14)]
    snc = [(r if c % 2 == 0 else 13-r, c) for c in range(14) for r in range(14)]
    def spiral(cw):
        t, b, l, rr = 0, 13, 0, 13; out = []
        while t <= b and l <= rr:
            if cw:
                out += [(t, c) for c in range(l, rr+1)]; out += [(r, rr) for r in range(t+1, b+1)]
                if t < b: out += [(b, c) for c in range(rr-1, l-1, -1)]
                if l < rr: out += [(r, l) for r in range(b-1, t, -1)]
            else:
                out += [(r, l) for r in range(t, b+1)]; out += [(b, c) for c in range(l+1, rr+1)]
                if l < rr: out += [(r, rr) for r in range(b-1, t-1, -1)]
                if t < b: out += [(t, c) for c in range(rr-1, l, -1)]
            t += 1; b -= 1; l += 1; rr -= 1
        return out
    o = {'filas': rm, 'columnas': cm, 'serpentin': sn, 'serp_col': snc,
         'espiral_h': spiral(True), 'espiral_ah': spiral(False)}
    for k in list(o): o[k+'_inv'] = o[k][::-1]
    return o
def hits_at(seq, pos):
    s = ''.join(G[r][c] for r, c in seq)
    return [st for st in range(max(0, pos-5), min(pos, 190)+1) if s[st:st+6] in ('101010', '010101')]
tot_F = 0; base = []
for name, seq in orders().items():
    assert len(set(seq)) == 196
    p = seq.index(F); h = hits_at(seq, p); tot_F += bool(h)
    frac = sum(bool(hits_at(seq, q)) for q in range(196)) / 196
    base.append(frac)
    print('  %-14s pos F=%3d  ventana 101010 que contiene F: %-5s | tasa base (cualquier celda) %.2f' % (name, p, bool(h), frac))
# 8 direcciones rectas desde F (radio 5)
rect = 0
for dr, dc in [(0,1),(1,0),(1,1),(1,-1)]:
    line = [(F[0]+k*dr, F[1]+k*dc) for k in range(-5, 6) if 0 <= F[0]+k*dr < 14 and 0 <= F[1]+k*dc < 14]
    s = ''.join(G[r][c] for r, c in line); p = line.index(F)
    ok = any(s[st:st+6] in ('101010','010101') for st in range(max(0,p-5), p+1))
    rect += ok
    print('  recta d=(%2d,%2d): %s  contiene-101010: %s' % (dr, dc, s, ok))
print(' recorridos con 101010 sobre F: %d de 12 (esperado por azar %.1f)' % (tot_F, sum(base)))
print(' rectas con 101010 sobre F: %d de 4' % rect)
# Y leyendo F con valor alternativo 1 (f=1,e=0 -> 101010 depende de la paridad del indice)
G2 = [list(r) for r in G]; G2[F[0]][F[1]] = '1'; G = [''.join(r) for r in G2]
alt = sum(bool(hits_at(seq, seq.index(F))) for seq in orders().values())
print(' si F valiera 1 en vez de 0: recorridos con 101010 sobre F = %d de 12' % alt)
