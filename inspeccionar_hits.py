import sys
sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
from experimento_174_harness import hits

print(f"Total elements in hits: {len(hits)}")
for i, (info, clean) in enumerate(hits[:10]):
    print(f"Hit {i}: {info}")
    print(f"  Sample: {clean[:50]!r}")

