import re

content = open('puzzles/gsmg_5btc/gsmg_home.html', 'r', encoding='utf-8', errors='ignore').read()
paths = re.findall(r'<path[^>]*d="([^"]+)"', content)
print(f"Total SVG paths: {len(paths)}")

center_x, center_y = 250, 260

all_endpoints = []
all_points = []

for i, p in enumerate(paths):
    # parse numbers
    tokens = p.replace('M', '').replace('L', '').split()
    nums = [int(t) for t in tokens if t.isdigit()]
    points = list(zip(nums[::2], nums[1::2]))
    all_points.append(points)
    start = points[0]
    end = points[-1]
    all_endpoints.append(end)
    print(f"\nPath {i+1} ({len(points)} points):")
    print(f"  Start: {start}, End: {end}")
    print(f"  Raw: {points}")
    # Relative to center
    rel = [(x - center_x, y - center_y) for x, y in points]
    print(f"  Rel: {rel}")

print("\n=== SUMMARY OF ALL 12 ENDPOINTS ===")
for i, (ex, ey) in enumerate(all_endpoints):
    print(f"Path {i+1:2d} End: ({ex:3d}, {ey:3d}) | Vector from center: ({ex - center_x:4d}, {ey - center_y:4d})")

