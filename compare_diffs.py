dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
lower_col_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgegbieeabe"

print("dbbi len:     ", len(dbbi))
print("lower_col len:", len(lower_col_str))
diffs = []
for i, (c1, c2) in enumerate(zip(dbbi, lower_col_str)):
    if c1 != c2:
        diffs.append((i, c1, c2))
print("Differences:", diffs)
