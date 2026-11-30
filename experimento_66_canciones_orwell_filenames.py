import base64
import hashlib
from Crypto.Cipher import AES

def evp(passphrase_bytes, salt, md='md5'):
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.new(md, prev + passphrase_bytes + salt).digest()
        key_iv += prev
    return key_iv[:32], key_iv[32:48]

def decrypt_openssl(raw_ct, passphrase, md='md5'):
    if len(raw_ct) < 16 or raw_ct[:8] != b'Salted__':
        return None
    salt = raw_ct[8:16]
    ct = raw_ct[16:]
    if isinstance(passphrase, str):
        passphrase_bytes = passphrase.encode('utf-8')
    else:
        passphrase_bytes = passphrase
    key, iv = evp(passphrase_bytes, salt, md)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt[-pad:] == bytes([pad]) * pad:
            return pt[:-pad]
    return None

def printable_ratio(b):
    if not b:
        return 0.0
    return sum(1 for c in b if 32 <= c <= 126 or c in (9, 10, 13)) / len(b)

# Load targets
targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

phrases = set()

# 1. White Rabbit (Jefferson Airplane)
wr_lyrics = [
    "white rabbit", "whiterabbit", "White Rabbit",
    "one pill makes you larger", "one pill makes you small",
    "onepillmakesyoularger", "onepillmakesyousmall",
    "and the ones that mother gives you don't do anything at all",
    "the ones that mother gives you dont do anything at all",
    "go ask alice when she's ten feet tall", "go ask alice when shes ten feet tall",
    "go ask alice", "goaskalice", "when she's ten feet tall", "whenshestenfeettall",
    "when logic and proportion have fallen sloppy dead",
    "and the white knight is talking backwards", "the white knight is talking backwards",
    "and the red queen's off with her head", "red queen off with her head",
    "remember what the dormouse said", "rememberwhatthedormousesaid",
    "dormouse", "the dormouse",
    "feed your head", "feedyourhead", "Feed your head", "Feed Your Head",
    "feed your head feed your head", "feedyourheadfeedyourhead",
    "when the men on the chessboard get up and tell you where to go",
    "when the men on the chessboard", "men on the chessboard",
    "surrealistic pillow", "surrealisticpillow",
    "grace slick", "graceslick"
]
phrases.update(wr_lyrics)

# 2. Lucy in the Sky with Diamonds (The Beatles)
lucy_lyrics = [
    "lucy in the sky with diamonds", "lucyintheskywithdiamonds",
    "Lucy in the Sky with Diamonds", "Lucy in the sky with diamonds",
    "lucy in the sky", "lucyinthesky",
    "picture yourself in a boat on a river", "pictureyourselfinaboatonariver",
    "with tangerine trees and marmalade skies", "tangerine trees and marmalade skies",
    "tangerine trees", "tangerinetrees", "marmalade skies", "marmaladeskies",
    "somebody calls you you answer quite slowly", "you answer quite slowly",
    "a girl with kaleidoscope eyes", "girl with kaleidoscope eyes", "kaleidoscope eyes",
    "kaleidoscopeeyes", "the girl with kaleidoscope eyes",
    "cellophane flowers of yellow and green", "cellophane flowers", "cellophaneflowers",
    "yellow and green", "yellowandgreen",
    "towering over your head", "toweringoveryourhead",
    "look for the girl with the sun in her eyes", "sun in her eyes",
    "and she's gone", "and shes gone",
    "follow her down to a bridge by a fountain", "bridge by a fountain",
    "newspaper taxis appear on the shore", "newspaper taxis", "newspapertaxis",
    "waiting to take you away",
    "climb in the back with your head in the clouds", "head in the clouds",
    "picture yourself on a train in a station", "train in a station",
    "with plasticine porters with looking glass ties", "plasticine porters",
    "looking glass ties", "looking glass", "lookingglass",
    "suddenly someone is there at the turnstile", "someone is there at the turnstile",
    "sgt peppers lonely hearts club band", "sgt pepper", "sgtpepper",
    "john lennon", "paul mccartney", "julian lennon", "lucy odonnell", "lucy vodden",
    "lsd", "LSD"
]
phrases.update(lucy_lyrics)

# 3. George Orwell & 1984
orwell_phrases = [
    "george orwell", "georgeorwell", "George Orwell",
    "eric arthur blair", "ericarthurblair",
    "1984", "nineteen eighty four", "nineteeneightyfour", "nineteen eighty-four",
    "big brother", "bigbrother", "big brother is watching you", "bigbrotheriswatchingyou",
    "room 101", "room101", "Room 101",
    "war is peace", "freedom is slavery", "ignorance is strength",
    "war is peace freedom is slavery ignorance is strength",
    "warispeacefreedomisslaveryignoranceisstrength",
    "2 + 2 = 5", "2+2=5", "two plus two equals five", "twoplustwoequalsfive",
    "winston and julia", "winstonandjulia", "winston smith", "winstonsmith", "julia",
    "animal farm", "animalfarm",
    "all animals are equal but some animals are more equal than others",
    "four legs good two legs bad", "four legs good two legs better"
]
phrases.update(orwell_phrases)

# 4. GSMG Filenames and Commits
filenames_commits = [
    "09837d993c53fe8f424245aa4c77d0296e87fae0",
    "puzzle.png", "puzzle", "theseedisplanted.png", "theseedisplanted",
    "thewarning.png", "thewarning", "phase2.png", "phase2",
    "phase3.png", "phase3", "phase3.2.png", "phase3.2", "phase32",
    "SalPhaselonCosmicDuality.png", "SalPhaselonCosmicDuality",
    "salphaseion", "cosmicduality", "cosmic_decrypted.bin",
    "photo_2020-04-26_09-24-30.jpg",
    "AppleLamps", "AppleLamps/puzle", "AppleLamps/puzle/pull/2"
]
phrases.update(filenames_commits)

# Normalization variants (no punctuation, no spaces)
clean_phrases = set()
for p in phrases:
    clean_phrases.add(p)
    # lowercase no space no punct
    clean = "".join(c for c in p.lower() if c.isalnum())
    clean_phrases.add(clean)

print(f"Total base phrases to test: {len(clean_phrases)}")

full_candidates = []
for p in clean_phrases:
    b = p.encode('utf-8')
    full_candidates.append((p, "raw"))
    full_candidates.append((p.upper(), "upper"))
    
    h1 = hashlib.sha256(b).hexdigest()
    h1_raw = hashlib.sha256(b).digest()
    full_candidates.append((h1, "sha256_hex"))
    full_candidates.append((h1_raw, "sha256_raw"))
    
    h2 = hashlib.sha256(h1_raw).hexdigest()
    h2_raw = hashlib.sha256(h1_raw).digest()
    full_candidates.append((h2, "double_sha256_hex"))
    full_candidates.append((h2_raw, "double_sha256_raw"))

print(f"Total passphrases to evaluate: {len(full_candidates)}")

hits = 0
for pw, label in full_candidates:
    for md in ['md5', 'sha256']:
        for tname, raw_ct in targets.items():
            res = decrypt_openssl(raw_ct, pw, md=md)
            if res is not None:
                pr = printable_ratio(res)
                if pr > 0.6:
                    print(f"\n[★★★ ¡CANDADO ABIERTO! ★★★] Target: {tname} | KDF: {md} | Type: {label}")
                    print(f"Password: {pw}")
                    print(f"Plaintext ({len(res)}B): {res[:500]}")
                    hits += 1

print(f"\nFin de la prueba. Aciertos: {hits}")

