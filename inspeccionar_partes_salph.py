import base64

# The two base64 parts from the soup:
part1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
part2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

print("Part 1 len:", len(part1))
print("Part 2 len:", len(part2))

# Notice part1 ends with 'z'!
print("Part 1 last char:", part1[-1])
print("Part 1 without z len:", len(part1[:-1]))

# In OpenSSL base64, each line is usually 64 chars!
# If part1 has 64 chars, and ends with 'z', wait!
# Let's count characters in part1:
print("Part 1 chars:", len(part1))
print("Part 2 chars:", len(part2))

# What is part1[:-1]?
# U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9
# Is 'z' a separator or part of base64?

