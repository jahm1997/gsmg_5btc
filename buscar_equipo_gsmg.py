import os, re

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
keywords = ['team', 'founder', 'creator', 'jeroen', 'bgrt', 'colleague', 'employee', 'partner', 'company', 'kvk']

results = []
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith(('.txt', '.md', '.json', '.js', '.py')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                    content = fp.read()
                    for kw in keywords:
                        for m in re.finditer(rf'(.{{0,50}}{kw}.{{0,50}})', content, re.IGNORECASE):
                            results.append((f, kw, m.group(1).replace('\n', ' ')))
            except Exception:
                pass

print(f"Total occurrences: {len(results)}")
for f, kw, snippet in results[:30]:
    print(f"[{f}] ({kw}): {snippet}")

