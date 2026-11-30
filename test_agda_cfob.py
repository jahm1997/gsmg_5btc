with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
print(f"Total parts split by 'z': {len(parts)}")
for i, p in enumerate(parts):
    print(f"\n--- Part {i} (len {len(p)}) ---")
    print(f"Start: {p[:40]}")
    print(f"End:   {p[-40:]}")

# Check agda in part 1
agda_soup = parts[1]
print(f"\nagda_soup exact len: {len(agda_soup)}")
print(f"agda_soup: {agda_soup}")

# Check cfob in part 2
cfob_soup = parts[2]
print(f"\ncfob_soup exact len: {len(cfob_soup)}")
print(f"cfob_soup: {cfob_soup}")
