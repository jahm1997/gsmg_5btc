import os, glob

# 1. Replace ccbegbih with ccbegbih in all .py files
mutated = 'ccbegbih'
canonical = 'ccbegbih'

py_files = glob.glob('puzzles/gsmg_5btc/*.py')
fixed_files = []

for fpath in py_files:
    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    if mutated in content:
        new_content = content.replace(mutated, canonical)
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        fixed_files.append(fpath)

print(f"Archivos corregidos de ccbegbih -> ccbegbih: {len(fixed_files)}")
for f in fixed_files:
    print("  Corregido:", f)

# 2. Fix experimento_55_cosmic_recipe_addresses.py
exp55_path = 'puzzles/gsmg_5btc/experimento_55_cosmic_recipe_addresses.py'
if os.path.exists(exp55_path):
    with open(exp55_path, 'r', encoding='utf-8', errors='ignore') as f:
        exp55_c = f.read()
    bad_dbbi_55 = 'dbbifagcfdhfgcdchbgagfbgecdhecgaafhfcfiebgcdhaciefhcacgchefccebgfddhbgefcagdbbdeceegafgehca'
    # load canonical dbbi
    import json
    with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
        real_dbbi = json.load(f)['dbbi']
    if bad_dbbi_55 in exp55_c:
        exp55_c = exp55_c.replace(bad_dbbi_55, real_dbbi)
        with open(exp55_path, 'w', encoding='utf-8') as f:
            f.write(exp55_c)
        print("Corregido experimento_55_cosmic_recipe_addresses.py con el dbbi canónico.")
