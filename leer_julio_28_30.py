import re

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

ids = [
    "gsmg-the-two-final-blocks-are-lists-not-numbers",
    "gsmg-seven-intertwined-passwords-cannot-fit-in-the-longer-block",
    "gsmg-format-marker-hunt-three-markers-closed",
    "gsmg-enter-token-is-the-openssl-line-break",
    "gsmg-rabbits-nest-is-the-spiral-pad-and-it-is-empty",
    "gsmg-dbbi-is-too-small-to-hold-a-bitcoin-key-format",
    "salphaseion-final-blocks-never-use-the-authors-own-zero",
    "mod9-combines-can-only-blur-never-sharpen",
    "final-blocks-are-not-a-picture-read-off-a-grid",
    "community-dbbi-faed-661-prime-11x11"
]

for i in ids:
    pos = text.find(f'"{i}"')
    if pos != -1:
        print(f"=== {i} ===")
        print(text[pos:min(len(text), pos+2500)])
        print("=" * 60)

