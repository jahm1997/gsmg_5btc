with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

for i in ["final-blocks-are-not-a-picture-read-off-a-grid", "mod9-combines-can-only-blur-never-sharpen", "gsmg-rabbits-nest-is-the-spiral-pad-and-it-is-empty", "gsmg-creator-lexicon-referent-supply-closed"]:
    pos = text.find(f'"{i}"')
    if pos != -1:
        print(f"=== {i} ===")
        print(text[pos:min(len(text), pos+4500)])
        print("=" * 60)

