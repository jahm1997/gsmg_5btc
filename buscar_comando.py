import re
content = open('puzzles/gsmg_5btc/gsmg_home.html', 'r', encoding='utf-8', errors='ignore').read()
commands = re.findall(r'data-command=["\']([^"\']+)["\']', content)
print("Data commands in gsmg_home.html:", commands)

# Also find any other data- attributes
data_attrs = re.findall(r'data-[a-zA-Z0-9_-]+=["\'][^"\']+["\']', content)
print("All data- attributes:", data_attrs)

