with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

pos = text.find("151659431219")
print("STRING AT POS:")
print(text[pos:pos+300])

# Let's search for "144-digit" or other occurrences of VIC
import re
for m in re.finditer(r"151659431219\w*", text):
    print("Match:", m.group())
