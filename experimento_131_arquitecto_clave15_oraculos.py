import hashlib
import binascii
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_oracle(fn):
    with open(f"{BASE_DIR}\\{fn}", 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d)

salph_raw = load_oracle("ct_salphaseion.txt")
salt_salph, ct_salph = salph_raw[8:16], salph_raw[16:]

p32_raw = load_oracle("ct_p32_trailing.txt")
salt_p32, ct_p32 = p32_raw[8:16], p32_raw[16:]

cosmic_raw = load_oracle("ct_cosmic.txt")
salt_cosmic, ct_cosmic = cosmic_raw[8:16], cosmic_raw[16:]

def test_key(target_name, salt, ct, key_candidate, desc=""):
    for kdf in ['md5', 'sha256']:
        d = b''
        d_i = b''
        b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
        while len(d) < 48:
            h = hashlib.md5() if kdf == 'md5' else hashlib.sha256()
            h.update(d_i + b_cand + salt)
            d_i = h.digest()
            d += d_i
        k = d[:32]
        iv = d[32:48]
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(ct)
            pt_un = unpad(pt, AES.block_size)
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate[:40]}' | Desc={desc}")
            if ratio > 0.65:
                print(f"*** CRACK REAL EN [{target_name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

# 1. El texto integro del monologo del Arquitecto (Beaufort output)
architect_speech = (
    "yourlifeisthesumofaremainderofanunbalancedequationinherenttotheprogrammingofthispuzzle"
    "youaretheeventualityofananomalywhichdespitemysinceresteffortsihavebeenunabletoeliminate"
    "fromwhatisotherwiseaharmonyofmathematicalprecisionwhileitremainsaburdentosedulouslyavoidit"
    "itisnotunexpectedandthusnotbeyondameasureofcontrolwhichhasledyouinexorablyhereyouhavenocontrol"
    "twentythreecipherssixteenencryptionssevenintertwinedpasswordsbruteforcingmightberequired"
    "whichbringsusatlasttothemomentoftruthwhereinyouwillunderstandthatthesystemisworthhundredfourtyoftheinvestment"
    "ciaobellao"
)

# 2. El texto integro de VIC
vic_speech = (
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
)

candidates = [
    # Clave de 15 caracteres
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "TheMatrixHasYou",
    "THE MATRIX HAS YOU",
    "the matrix has you",
    
    # Frases clave del Arquitecto
    "ciaobella",
    "ciaobellao",
    "ciao bella",
    "ciao bella o",
    "theone",
    "the one",
    "theoneciaobella",
    "theoneciaobellao",
    
    # Numeros y advertencias del Arquitecto
    "twentythreeciphers",
    "sixteenencryptions",
    "sevenintertwinedpasswords",
    "twentythreecipherssixteenencryptionssevenintertwinedpasswords",
    "23ciphers16encryptions7passwords",
    "23167",
    "worthhundredfourtyoftheinvestment",
    "hundredfourty",
    "hundredforty",
    "140",
    "10040",
    "whichbringsusatlasttothemomentoftruth",
    "momentoftruth",
    "themomentsoftruth",
    
    # Texto VIC
    vic_speech,
    vic_speech.lower(),
    "INCASEYOUMANAGETOCRACKTHIS",
    "incaseyoumanagetocrackthis",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "theprivatekeysbelongtohalfandbetterhalf",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "half and better half",
    "THEYALSONEEDFUNDSTOLIVE",
    "theyalsoneedfundstolive",
    "needfundstolive",
    
    # Combinacion de claves
    "THEMATRIXHASYOUciaobella",
    "THEMATRIXHASYOUtheone",
    "THEMATRIXHASYOUHALFANDBETTERHALF",
    "THEMATRIXHASYOU140",
    "thematrixhasyouciaobella",
    "thematrixhasyouhalfandbetterhalf",
]

# Chunks de 64 caracteres del discurso del Arquitecto (igual al tamano de plaintext de salph_inner y p32_trailing!)
for i in range(0, len(architect_speech) - 63, 16):
    chunk = architect_speech[i:i+64]
    candidates.append(chunk)

print(f"Total candidatos de la clave 15 y el Arquitecto: {len(candidates)}")

hits = 0

# Probar contra p32_trailing (su oraculo natural) y salph_inner
for c in candidates:
    if test_key("p32", salt_p32, ct_p32, c, f"raw_{c[:20]}"): hits += 1
    if test_key("salph_inner", salt_salph, ct_salph, c, f"raw_{c[:20]}"): hits += 1
    
    sha_c = hashlib.sha256(c.encode()).hexdigest()
    if test_key("p32", salt_p32, ct_p32, sha_c, f"sha_{c[:20]}"): hits += 1
    if test_key("salph_inner", salt_salph, ct_salph, sha_c, f"sha_{c[:20]}"): hits += 1

print(f"\nAciertos totales en p32_trailing y salph_inner: {hits}")

