with open('sopa_salphaseion_cruda.txt', 'r') as f:
    raw = f.read()

# Find faed to z
idx_faed = raw.find("faed")
idx_z = raw.find("z", idx_faed)
faed_block = raw[idx_faed:idx_z]
print("faed_block length:", len(faed_block))
print("Starts with:", faed_block[:20])
print("Ends with:", faed_block[-20:])
