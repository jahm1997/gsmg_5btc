def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(1, 571) if is_prime(i)]

# Check primes in range 152..165 (0-based) -> 153..165 (1-based)
primes_in_range = [p for p in primes_570 if 153 <= p <= 165]
print("Primes in range 153..165:", primes_in_range)
for p in primes_in_range:
    idx_prime = primes_570.index(p) + 1
    print(f"Prime #{idx_prime}: {p}")

