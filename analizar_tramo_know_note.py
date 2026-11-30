import sys
sys.path.append('puzzles/gsmg_5btc')
from formulas.formula_8_faed_tablero_vic_point_to_yin import parsear_tokens_vic, BOARD_MAPPING, FAED

tokens, positions = parsear_tokens_vic(FAED)

# 1. Localizar exactamente KNOW HINT y NOTE B
text_tokens = [BOARD_MAPPING.get(t, '?') for t in tokens]
full_text = "".join(text_tokens)

idx_know = full_text.find("KNOWHINT")
idx_hint_end = idx_know + len("KNOWHINT")

idx_note = full_text.find("NOTEB", idx_hint_end)

print(f"KNOW HINT at tokens: {idx_know}..{idx_hint_end-1}")
print(f"NOTE B at tokens:    {idx_note}..{idx_note+len('NOTEB')-1}")

# El tramo intermedio
span_tokens = tokens[idx_hint_end:idx_note]
span_text = "".join(text_tokens[idx_hint_end:idx_note])
span_positions = positions[idx_hint_end:idx_note]

print(f"\nLongitud del tramo secreto: {len(span_tokens)} tokens / caracteres")
print(f"Texto mapeado directo:      '{span_text}'")
print("-" * 60)

for i, (tok, ch, (p_start, p_end)) in enumerate(zip(span_tokens, span_text, span_positions)):
    tok_idx = idx_hint_end + i
    print(f"#{tok_idx:03d} (faed chars {p_start:03d}..{p_end:03d}): token '{tok:2s}' -> '{ch}'")

# Analizar las letras del tramo
from collections import Counter
counts = Counter(span_text)
print("-" * 60)
print("Frecuencia de letras en el tramo:", sorted(counts.items()))

