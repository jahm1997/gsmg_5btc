import json

txt26 = 'mzdxatxazzfxgawdteyucfcgoetzvelesdznjbywuddzcaycuudqeeceeuyanzfdcwzfaczlgdymteytbitcaemeuucbrzdjbddgfyezdkvaaadinydfcwscphcvrhubbfundaquocadxbzdxxbdo'
txt25 = 'mydwaswayyfwgavdsextcfcgoesyuelerdynjbxvuddycaxcutdqeeceeuxanyfdcvyfacylgdxmsexsbiscaemettcbrydjbddgfxeydkuaaadinxdfcvrcphcurhubbftndaqtocadwbydwwbdo'

words = ['fund', 'funds', 'btc', 'bitc', 'bitcoin', 'live', 'need', 'half', 'key', 'keys', 'vic', 'jrk', 'desk', 'uwer', 'you', 'won', 'youwon']

print('--- SCAN TXT26 ---')
for w in words:
    pos = txt26.find(w)
    if pos != -1:
        print(f'Found "{w}" at index {pos}: ...{txt26[max(0, pos-5):pos+len(w)+5]}...')

print('\n--- SCAN TXT25 ---')
for w in words:
    pos = txt25.find(w)
    if pos != -1:
        print(f'Found "{w}" at index {pos}: ...{txt25[max(0, pos-5):pos+len(w)+5]}...')
