"""Factor up to 128 integers below 2^62, as fast as Python allows.

Pipeline per number: strip small prime factors by trial division, decide
primality with the seven-base deterministic Miller-Rabin test that is exact
below 2^64, and split stubborn composites with Pollard's rho using Brent's
cycle search and batched gcds. Duplicate inputs are answered from a cache.
Reads the single .in file in the input directory and writes the matching
.out file: prime factors in non-decreasing order, space separated, one
line per input number.
"""

import os
from math import gcd, isqrt


def _small_primes(limit):
    """All primes below limit, by a plain sieve of Eratosthenes."""
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start:limit:step] = b"\x00" * ((limit - 1 - start) // step + 1)
    return [i for i in range(limit) if sieve[i]]


_SMALL = _small_primes(1000)

# Jim Sinclair's seven bases: testing these decides primality for every
# integer below 2^64, so no strong pseudoprime in range can slip through.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _is_prime(n):
    """Exact primality for n < 2^64 (n odd, no small factor, n > 2)."""
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    # Below 2^32 the bases 2, 7, 61 are already exact, so the smaller
    # factors rho hands back skip four of the seven powmods.
    bases = (2, 7, 61) if n < 4294967296 else _MR_BASES
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_brent(n):
    """A nontrivial factor of composite n via Brent's rho, gcd every 128 steps.

    The polynomial constant walks 1, 2, 3, ... on the rare unlucky cycle, so
    the search is fully deterministic: same input, same steps, same bytes.
    """
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                take = r - k
                if take > 128:
                    take = 128
                for _ in range(take):
                    y = (y * y + c) % n
                    q = (q * (x - y)) % n
                g = gcd(q, n)
                k += take
            r <<= 1
        if g == n:
            # The batch caught both factors at once: replay it step by step.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _factor_into(n, out):
    """Append the prime factors of n (n > 1, no small factor) to out."""
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        root = isqrt(m)
        if root * root == m:
            stack.append(root)
            stack.append(root)
            continue
        if _is_prime(m):
            out.append(m)
            continue
        d = _pollard_brent(m)
        stack.append(d)
        stack.append(m // d)


def factor_line(x, cache):
    """The answer line for x, memoised so repeats cost one dict lookup."""
    line = cache.get(x)
    if line is not None:
        return line
    n = x
    factors = []
    # Powers of two first: one bit trick instead of a division loop.
    twos = (n & -n).bit_length() - 1
    if twos:
        factors.extend([2] * twos)
        n >>= twos
    if n > 1:
        for p in _SMALL:
            if p == 2:
                continue
            if p * p > n:
                break
            while n % p == 0:
                factors.append(p)
                n //= p
            if n == 1:
                break
    if n > 1:
        _factor_into(n, factors)
    factors.sort()
    line = " ".join(map(str, factors))
    cache[x] = line
    return line


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(name for name in os.listdir(input_dir) if name.endswith(".in"))
    name = names[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    count = numbers[0]
    cache = {}
    lines = [factor_line(x, cache) for x in numbers[1:1 + count]]
    os.makedirs(output_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(lines))
        handle.write("\n")


if __name__ == "__main__":
    main()
