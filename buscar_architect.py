import os, re

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
keywords = ['architect', 'lastwords', 'archichoice', 'trinity', 'door to your right', 'door to your left']

results = []
for f in os.listdir(base_dir):
    if f.endswith(('.txt', '.md', '.json', '.js', '.py')):
        p = os.path.join(base_dir, f)
        try:
            with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                content = fp.read()
                for kw in keywords:
                    for m in re.finditer(rf'(.{{0,60}}{kw}.{{0,60}})', content, re.IGNORECASE):
                        results.append((f, kw, m.group(1).replace('\n', ' ')))
        except Exception:
            pass

print(f"Total occurrences: {len(results)}")
for f, kw, snippet in results[:25]:
    print(f"[{f}] ({kw}): {snippet}")

