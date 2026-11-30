dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
parts = dbbi.split('b')
print('len(parts):', len(parts))
for i, p in enumerate(parts):
    letter = chr(ord('A') + i)
    print(f"{letter} ({i+1:2d}): '{p}' (len {len(p)})")

