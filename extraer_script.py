content = open('puzzles/gsmg_5btc/gsmg_home.html', 'r', encoding='utf-8', errors='ignore').read()
import re
scripts = re.findall(r'<script[^>]*>(.*?)</script>', content, flags=re.DOTALL)
if scripts:
    with open('puzzles/gsmg_5btc/script1_gsmg_home.js', 'w', encoding='utf-8') as f:
        f.write(scripts[0])
    print(f"Saved script1_gsmg_home.js ({len(scripts[0])} bytes)")

