import sys
import base64
import hashlib
import itertools
from Crypto.Cipher import AES

COSMIC_B64 = ("U2FsdGVkX18tP2/gbclQ5tNZuD4shoV3axuUd8J8aycGCAMoYfhZK0JecHTDpTFedGJh4SJIP66qRtXvo7PTpvsIjwO8prLiC/sNHthxiGMuqIrKoO224rOisFJZgARic7PaJPne4nab8XCFuV3NbfxGX2BUjNkef5hg7nsoadZx08dNyU2b6eiciWiUvu7DSATSFO7IFBiAMz7dDqIETKuGlTAP4EmMQUZrQNtfbJsURATW6V5VSbtZB5RFk0O+IymhstzrQHsU0Bugjv2nndmOEhCxGi/lqK2rLNdOOLutYGnA6RDDbFJUattggELh2SZx+SBpCdbSGjxOap27l9FOyl02r0HU6UxFdcsbfZ1utTqVEyNs91emQxtpgt+6BPZisil74Jv4EmrpRDC3ufnkmWwR8NfqVPIKhUiGDu5QflYjczT6DrA9vLQZu3kok+/ZurtRYnqqsj49UhwEF9GfUfl7uQYm0UunatW43C3Z1tyFRGAzAHQUFS6jRCd+vZGyoTlOsThjXDDCSAwoX2M+yM+oaEQoVvDwVkIqRhfDNuBmEfi+HpXuJLPBS1PbUjrgoG/Uv7o8IeyST4HBv8+5KLx7IKQS8f1kPZ2YUME+8XJx0caFYs+JS2Jdm0ojJm3JJEcYXdKEzOQvRzi4k+6dNlJ05TRZNTJvn0fPG5cM80aQb/ckUHsLsw9a4WzhHsrzBQRTIhog9sTm+k+LkXzIJiFfSzRgf250pbviFGoQaIFl1CTQPT2w29DLP9006bSiliywwnxXOor03Hn+7MJL27YxeaGQn0sFGgP5X0X4jm3vEBkWvtF4PZl0bXWZLvVL/zTn87+2Zi/u7LA6y6b2yt7YVMkpheeOL0japXaiAf3bSPeUPGz/eu8ZX/NnO3259hG1XwoEVcGdDBV0Nh0A4/phPCR0x5BG04U0OeWAT/5Udc/gGM0TT2FrEzs/AJKtmsnj31OSsqWb9wD+CoduYY2JrkzJYihE3ZcgcvqqffZXqxQkaI/83ro6JZ4Pubml0PUnAnkdmnBCpbClbZMzmo3ELZ0EQwsvkJFDMQmiRhda4nBooUW7zXOIb7WxbE9THrt3cdZP5uAgVfgguUNE4fZMN8ATEDhdSsLklJe2GvihKuZVA6uuSkWAsK6uMGo76xpPwYs3eUdLjtANS83a6/F/fhkX1GXs7zbQjh+Inzk8jhEdEogl9jPs/oDjKjbkUpFlsCWwAZGoeKlmX7c4OGuD5c+FEH+2nYHvYl8y1E/K5SDt9Uocio8XuxbDZOzhw7LMSGkD1MZxpDzsCZY1emkSNd88NFj+9U8VssIDDVMYwKMsHKfjc0x5OlzQ1f6ST0xCkwydDHHGRKKxFC4y6H6fV9sgf9OPK/65z94Rx72+mfvTyizShjxYSRplsH9otU4parl8roD0KsVTfXZoYrYXzK6cXBn1BO/OEqWlu++Dd9MiGaUGKd22fXERqNWoRAKlNn2b6EehD2D8WaAoliPURjkB0Lb/FpP9unI93Twg6NxBXAj734nctukRb3kE08RydJV70eJsvEftF5hbED4HacGx9pzisaSz6t9AKiuSoF6uoCtlTIYatyfZkQA4wg50hAJqTynOQ09ArRHEchtB/7uvWZSBGJ7+zlzRGKx99P3oDZD+Y5D8bmUs3PV6FnAp+IRSlnsQ6hChkwBoQUcngcfGSkBRvmGjsGercCetRRwBOfh9fbX2ruw4mzRYrGnz9eBtepkJXDRjD6yvhNfQMCSkm6l9zMWxKvFbv5g2ae2SLrEt/x3MP2/G")
cosmic = base64.b64decode(COSMIC_B64)
salt = cosmic[8:16]
ct = cosmic[16:]

def evp(pw, salt, md='md5'):
    out = b""
    d = b""
    while len(out) < 48:
        d = hashlib.new(md, d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]

def try_open(pass_str, label=""):
    for md in ('md5', 'sha256'):
        # Try raw pass_str
        k, iv = evp(pass_str.encode('utf-8', errors='ignore'), salt, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt = pt[:-pad]
            pr = sum(1 for x in pt if 32 <= x < 127 or x in (9, 10, 13)) / len(pt)
            if pr > 0.6:
                print(f"\n★★★ ¡CANDADO ABIERTO DIRECTO! [{label} kdf={md}]")
                print(pt.decode('utf-8', 'replace')[:500])
                return True
        # Try sha256 hex of pass_str
        pass_hex = hashlib.sha256(pass_str.encode('utf-8', errors='ignore')).hexdigest()
        k, iv = evp(pass_hex.encode(), salt, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt = pt[:-pad]
            pr = sum(1 for x in pt if 32 <= x < 127 or x in (9, 10, 13)) / len(pt)
            if pr > 0.6:
                print(f"\n★★★ ¡CANDADO ABIERTO (SHA256)! [{label} kdf={md}]")
                print(pt.decode('utf-8', 'replace')[:500])
                return True
    return False

addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

# Ingredients of the cosmic recipe:
yb_list = [
    "yellowblueprimes",
    "72331477179103127151167191",
    "233147127",
    "77179103151167191",
    "23571113171923"
]

ml_list = [
    "610876654997879",
    "8108108736759668",
    "thegreatestvictoryisthatwhichrequiresnostruggle"
]

lw_list = [
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "thearchitect"
]

# Address variations for the 4th slot (and as a whole):
yy_addr = [
    addr1, addr2,
    f"{addr1}{addr2}", f"{addr2}{addr1}",
    f"{addr1} {addr2}", f"{addr2} {addr1}",
    "1GSMG1", "17ucy1",
    "1GSMG117ucy1", "17ucy11GSMG1",
    "GSMG", "7ucy", "Lucy", "lucy",
    "e2915a2d28cb813694f3ff37519595d804a1f432", # XOR hash160
    "a9553269572a317e39f0f518cb87c1a0ee1dbae4", # h160_1
    "4bc468447fe1b048ad030a2f9a125478eabc4ed6"  # h160_2
]

total = 0
found = False

# Test 1: Recipe combinations
for yb, ml, lw, yy in itertools.product(yb_list, ml_list, lw_list, yy_addr):
    for combo in [yb + ml + lw + yy, yb + lw + ml + yy, yy + yb + ml + lw]:
        total += 1
        if try_open(combo, f"recipe:{yy[:10]}"):
            found = True
            break
    if found:
        break

print(f"Tested {total} cosmic recipe combinations with addresses. Found = {found}")

# Test 2: Direct combinations with Phase 3.2 / SalPhaseIon outputs
if not found:
    dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
    
    cross_tests = [
        f"{addr1}_{dbbi}", f"{dbbi}_{addr1}",
        f"{addr2}_{faed}", f"{faed}_{addr2}",
        f"{addr1}_{faed}", f"{addr2}_{dbbi}",
        f"{addr1}_{addr2}_{dbbi}_{faed}",
        f"{dbbi}_{faed}_{addr1}_{addr2}"
    ]
    for ct_cand in cross_tests:
        if try_open(ct_cand, "cross_addr_dbbi_faed"):
            found = True
            break

print(f"Final check completed. Found = {found}")

