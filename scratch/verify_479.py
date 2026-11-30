len_faed = 570
len_dbbi = 91

diff = len_faed - len_dbbi
print(f"570 - 91 = {diff}")

# Yellow primes in Genesis grid:
# In previous experiments, what were the 9 yellow prime numbers?
# Let's inspect candidatos_yellowblueprimes.json or script that calculated 479 and 484!
with open('candidatos_yellowblueprimes.json', 'r') as f:
    import json
    data = json.load(f)

for item in data:
    if "479" in str(item):
        print("Found item with 479:", item)
