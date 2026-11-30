import re, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

files = [
    os.path.join(BASE_DIR, 'hj_docs_CREATOR-LOG.md'),
    os.path.join(BASE_DIR, 'hj_docs_CREATOR-INTEL.md'),
    os.path.join(BASE_DIR, 'hj_docs_WALKTHROUGH.md'),
    os.path.join(BASE_DIR, 'hj_content_attempts.js')
]

keywords = [
    'yinyang', 'yin', 'yang', 'duality', 'cosmic', 'opposite',
    'balance', 'purple pill', 'couple', 'half', 'better half',
    'rabbit', 'duck', 'h8', 'master hint', 'mirror', 'jastrow',
    'chinese', 'white rabbit', 'nest', 'black and white'
]

results = {}

for fpath in files:
    fname = os.path.basename(fpath)
    if not os.path.exists(fpath): continue
    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
        text = f.read()
    results[fname] = {}
    for kw in keywords:
        matches = list(re.finditer(r'\b' + re.escape(kw) + r'\b', text, re.IGNORECASE))
        if matches:
            results[fname][kw] = len(matches)

print("SUMMARY OF OCCURRENCES:")
for fname, kws in results.items():
    print(f"\n--- {fname} ---")
    for kw, count in sorted(kws.items(), key=lambda x: -x[1]):
        print(f"  {kw}: {count}")

