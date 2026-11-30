import sys, json, os, hashlib
sys.path.insert(0, '.')
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
salph_ct = candados['ct_salphaseion.txt']
p32_ct = candados['ct_p32_trailing.txt']
cosmic_ct = candados['ct_cosmic.txt']

# Catálogo exhaustivo de frases canónicas del creador
# Estilo GSMG demostrado: minúsculas, sin espacios, sin puntuación
core_phrases = [
    # Salvación y nombres de fase
    "salvation", "salphaseion", "salphation", "salvationterminal", "salvationdoor",
    "verlossing", "redding", "salvationcode", "salphinner", "salphaseionterminal",
    
    # Frases de M91 (Arquitecto)
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalf",
    "halfandbetterhalfandtheyalsoneedfundstolive",
    "andtheyalsoneedfundstolive",
    "theyalsoneedfundstolive",
    "needfundstolive",
    "halfandbetterhalf",
    "half",
    "betterhalf",
    "privatekeysbelongtohalfandbetterhalf",
    
    # Citas textuales de pistas del autor
    "itsinfrontofyoureyes",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "verylaststepisatruegiveaway",
    "atruegiveaway",
    "goodlucklittlebunnyhunter",
    "littlebunnyhunter",
    "anotherdoormightbefoundon1421",
    "anotherdoormightbefoundononefourtwentyone",
    "oneforonefourforone",
    "yellowhasanumberandsodoesblue",
    
    # Frases de fases anteriores resueltas
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefresco",
    "jacquefrescogiveitjustonesecond",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "thematrixhasyou",
    "ciaobella",
    "ciaobellao",
    "followthewhiterabbit",
    
    # Dualidad y Tétrada Cósmica
    "cosmicduality",
    "duality",
    "yinyang",
    "yinandyang",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yellowblueprimes",
    
    # Términos emergidos de dbbi y faed
    "youwon",
    "vic",
    "uwerdesk",
    "uwer",
    "desk",
    "jrkfresco",
    "jrk",
    "jrkbgrt",
    "bitcoin",
    "btc",
    "funds",
    
    # Fórmulas de la sopa
    "shabefourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommand",
    "shabefanstoo",
    "thispassword",
    "thispasswordsalph",
    "thispasswordsalphaseion",
]

# Construir combinaciones de 2 términos significativos
two_terms_cands = []
heads = ["salvation", "yinyang", "youwon", "halfandbetterhalf", "theyalsoneedfundstolive", "needfundstolive"]
tails = ["halfandbetterhalf", "yinyang", "salvation", "needfundstolive", "bitcoin", "jrk"]

for h in heads:
    for t in tails:
        if h != t:
            two_terms_cands.append(h + t)
            two_terms_cands.append(h + " " + t)

all_semantic_raw = set(core_phrases + two_terms_cands)
print(f"Total frases semánticas base: {len(all_semantic_raw)}")

# Generar contraseñas bajo la Ley GSMG:
# 1. pass = sha256(phrase).hexdigest()
# 2. pass = phrase (cruda)
# 3. pass = sha256(sha256(phrase))
all_passphrases = set()

for phrase in all_semantic_raw:
    p_clean = phrase.strip()
    # Versión minúscula limpia
    p_low = p_clean.lower()
    p_sha = hashlib.sha256(p_low.encode('utf-8')).hexdigest()
    p_sha_double = hashlib.sha256(p_sha.encode('utf-8')).hexdigest()
    
    all_passphrases.add(p_low)
    all_passphrases.add(p_sha)
    all_passphrases.add(p_sha_double)
    
    # También versión con mayúsculas si aplica
    p_up = p_clean.upper()
    all_passphrases.add(p_up)
    all_passphrases.add(hashlib.sha256(p_up.encode('utf-8')).hexdigest())

print(f"Total passphrases a probar contra los candados: {len(all_passphrases)}")

# Evaluación en el oráculo contra ct_salphaseion.txt y ct_p32_trailing.txt
hits = []
hits_secp = []

for pw in all_passphrases:
    pw_bytes = pw.encode('utf-8')
    # Chequeo SECP256K1
    if len(pw_bytes) >= 32:
        for off in range(len(pw_bytes) - 31):
            k32 = pw_bytes[off:off+32]
            is_hit, w_name = gsmg_oracle.check_secp256k1_privkey(k32)
            if is_hit:
                hits_secp.append((pw[:30], w_name))
    
    # Chequeo AES contra ct_salphaseion.txt y ct_p32_trailing.txt
    for target_name, ct in [('ct_salphaseion.txt', salph_ct), ('ct_p32_trailing.txt', p32_ct)]:
        salt = ct[8:16]
        payload = ct[16:]
        for md in ['sha256', 'md5']:
            k, iv = gsmg_oracle.openssl_kdf(pw_bytes, salt, md)
            pt = gsmg_oracle.decrypt_aes_cbc(payload, k, iv)
            ev = gsmg_oracle.evaluate_plaintext(pt)
            if ev and ev.get('valido'):
                hits.append((target_name, pw, md, ev))

print(f"Evaluación completada.")
print(f"Hits SECP256K1: {len(hits_secp)}")
print(f"Hits AES: {len(hits)}")

if hits or hits_secp:
    print("¡¡¡ACIERTO DEFINITIVO DETECTADO!!!")
    for h in hits:
        print(f"AES HIT: {h}")
    for s in hits_secp:
        print(f"SECP HIT: {s}")
else:
    print("Resultado: 0 hits con el catálogo semántico directo.")
