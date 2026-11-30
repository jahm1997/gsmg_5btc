import os
import re

os.chdir(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
with open("hj_content_attempts.js", encoding="utf-8") as f:
    txt = f.read()

entries = txt.split('{\n  "id":')
print(f"Total entries: {len(entries)}")

for e in entries:
    if '"outcome": "verified-insight"' in e:
        title = re.search(r'"title":\s*"([^"]+)"', e)
        phase = re.search(r'"phase":\s*"([^"]+)"', e)
        ins = re.search(r'"insight":\s*"([^"]+)"', e)
        if title and phase:
            print(f"[{phase.group(1)}] {title.group(1)[:90]}")
            if ins:
                print(f"   -> {ins.group(1)[:140]}")

