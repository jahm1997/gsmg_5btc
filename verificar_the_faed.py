import json

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

markers = ('g', 'i')
tokens = []
i = 0
while i < len(faed):
    ch = faed[i]
    if ch not in markers:
        tokens.append(ch)
        i += 1
    else:
        tokens.append(faed[i:i+2])
        i += 2

the_indices = []
for idx in range(len(tokens) - 2):
    if tokens[idx] == 'b' and tokens[idx+1] == 'e' and tokens[idx+2] == 'h':
        the_indices.append(idx)

print(f"La secuencia ['b', 'e', 'h'] (THE) aparece {len(the_indices)} veces!")
print("Índices:", the_indices)

# What about other common words?
# 'AND': if A='ii', N='c', D='ig' -> ['ii', 'c', 'ig']
and_indices = []
for idx in range(len(tokens) - 2):
    if tokens[idx] == 'ii' and tokens[idx+1] == 'c' and tokens[idx+2] == 'ig':
        and_indices.append(idx)
print(f"La secuencia ['ii', 'c', 'ig'] (AND) aparece {len(and_indices)} veces en:", and_indices)

# 'THAT': T='b', H='e', A='ii', T='b' -> ['b', 'e', 'ii', 'b']
that_indices = []
for idx in range(len(tokens) - 3):
    if tokens[idx] == 'b' and tokens[idx+1] == 'e' and tokens[idx+2] == 'ii' and tokens[idx+3] == 'b':
        that_indices.append(idx)
print(f"La secuencia ['b', 'e', 'ii', 'b'] (THAT) aparece {len(that_indices)} veces en:", that_indices)

# 'IN': I='f', N='c' -> ['f', 'c']
in_indices = []
for idx in range(len(tokens) - 1):
    if tokens[idx] == 'f' and tokens[idx+1] == 'c':
        in_indices.append(idx)
print(f"La secuencia ['f', 'c'] (IN) aparece {len(in_indices)} veces en:", in_indices)

