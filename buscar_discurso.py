import glob

target = "Good luck nevertheless, I really hope you're the one. Ciao bella."
for f in glob.glob('puzzles/gsmg_5btc/*.py'):
    try:
        t = open(f, encoding='utf-8', errors='ignore').read()
        if "Good luck nevertheless" in t or "Ciao bella" in t or "ciaobella" in t:
            for l in t.split('\n'):
                if "Good luck nevertheless" in l or "the one" in l:
                    print(f, "-->", l.strip()[:100])
                    break
    except Exception:
        pass

