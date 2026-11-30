import os
import re

os.chdir(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
with open("hj_content_attempts.js", encoding="utf-8") as f:
    txt = f.read()

entries = txt.split('{\n  "id":')
print(f"Total entries: {len(entries)}")

for e in entries:
    if '"outcome": "verified-insight"' in e and '"phase": "salphaseion"' in e:
        title = re.search(r'"title":\s*"([^"]+)"', e)
        cat = re.search(r'"category":\s*"([^"]+)"', e)
        ins = re.search(r'"insight":\s*"([^"]+)"', e)
        if title:
            print("========================================")
            print("TITULO:", title.group(1))
            if cat: print("CAT:", cat.group(1))
            if ins: print("INSIGHT:", ins.group(1)[:200])

