import re

content = open('puzzles/gsmg_5btc/gsmg_home.html', 'r', encoding='utf-8', errors='ignore').read()

# Find shards in HTML
shards = re.findall(r'<[^>]*class=["\'][^"\']*shard[^"\']*["\'][^>]*>', content)
print(f"Elements with class shard: {len(shards)}")
for s in shards:
    print(f"  {s}")

# Find context around shards
shard_block = re.search(r'([^\n]+\n[^\n]*shard[^\n]*\n[^\n]+)', content)
if shard_block:
    print("\nShard block context:")
    print(shard_block.group(0))

# Search for the whole container element having shards
container_match = re.search(r'<([a-zA-Z0-9]+)[^>]*>(?:\s*<div class="shard"[^>]*>.*?</div>\s*)+</\1>', content, re.DOTALL)
if container_match:
    print("\nFull container match:")
    print(container_match.group(0)[:500])

# Also let's extract all CSS rules for .shard
shard_css = re.findall(r'(\.shard[^{]*\{[^}]*\})', content)
print(f"\nAll CSS for .shard ({len(shard_css)}):")
for sc in shard_css:
    print(f"  {sc}")
