# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8', errors='ignore') as f:
    bitacora = f.read()

# Let's search MAPA for all experiments that tested ct_p32_trailing
print("=== EXPERIMENTS ATTACKING ct_p32_trailing.txt IN MAPA_GSMG.html ===")
# Search specifically for sections where ct_p32_trailing is evaluated
# Let's find each experiment header and body
cards = re.split(r'<div class="h">|<div class="card">|<div class="exp">', mapa)
for c in cards:
    if 'ct_p32_trailing' in c or 'p32_trailing' in c:
        # Check if it ran evaluations / attacks
        # Find Exp number
        m_exp = re.search(r'Exp\s*(\d+[a-zA-Z]?)', c, re.IGNORECASE)
        # Check if it mentions hits, evaluations, candidates, or attacks
        if any(term in c for term in ['evalua', 'candidato', 'hits', '0 hits', 'apertura', 'Oráculo', 'oraculo', 'Script:', 'script:']):
            title_m = re.search(r'(?:<span[^>]*>.*?</span>)?\s*([^<\n]+)', c)
            title = title_m.group(1).strip() if title_m else (m_exp.group(0) if m_exp else 'Unknown')
            # Extract script if present
            s_m = re.search(r'<code>([^<]+\.py)</code>', c)
            script = s_m.group(1) if s_m else 'No script tag'
            # Extract result/hits
            hits = re.findall(r'(\d+[\d\.,]*\s*(?:evaluaciones|candidatos|ops|hits)[^<\n\.,]*)', c, re.IGNORECASE)
            print(f"EXP: {m_exp.group(0) if m_exp else 'No Exp'} | Title: {title[:80]} | Script: {script}")
            # print snippet of results
            clean = re.sub(r'<[^>]+>', ' ', c)
            clean = ' '.join(clean.split())
            # find where hits or result is mentioned
            res_m = re.search(r'(?:resultado|oráculo|evalua|0 hits|hits reales)[^.]{0,200}', clean, re.IGNORECASE)
            if res_m:
                print(f"   Details: {res_m.group(0)[:150]}")
            print("-" * 60)
