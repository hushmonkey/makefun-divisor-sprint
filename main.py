import sys, os
from math import gcd, isqrt

# deterministic Miller-Rabin bases valid for all n < 2^64
_MR = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

def _sieve(limit):
    s = bytearray(b'\x01') * (limit + 1)
    s[0] = 0
    s[1] = 0
    r = isqrt(limit)
    for i in range(2, r + 1):
        if s[i]:
            start = i * i
            step = i
            s[start:limit + 1:step] = b'\x00' * (((limit - start) // step) + 1)
    out = []
    for i in range(limit + 1):
        if s[i]:
            out.append(i)
    return out

_SMALL = _sieve(2000)

def is_prime(n):
    if n < 2:
        return False
    for p in _SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while (d & 1) == 0:
        d >>= 1
        r += 1
    for a in _MR:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True

_cache = {}

def factor(n):
    """Return dict {prime: exponent} for n >= 2."""
    if n == 1:
        return {}
    cached = _cache.get(n)
    if cached is not None:
        return dict(cached)
    res = {}
    _factor_into(n, res)
    _cache[n] = dict(res)
    return res

def _factor_into(n, res):
    m = n
    for p in _SMALL:
        pp = p * p
        if pp > m:
            break
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            res[p] = res.get(p, 0) + e
    if m == 1:
        return
    if is_prime(m):
        res[m] = res.get(m, 0) + 1
        return
    s = isqrt(m)
    if s * s == m:
        sub = factor(s)
        for p, e in sub.items():
            res[p] = res.get(p, 0) + 2 * e
        return
    d = _rho(m)
    _merge(res, factor(d))
    _merge(res, factor(m // d))

def _merge(res, sub):
    for p, e in sub.items():
        res[p] = res.get(p, 0) + e

def _rho(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    m = 128
    c = 1
    while True:
        y = 2
        g = r = q = 1
        x = 2
        ys = 2
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                upto = m if r - k >= m else r - k
                for _ in range(upto):
                    y = (y * y + c) % n
                    diff = x - y
                    if diff < 0:
                        diff = -diff
                    q = (q * diff) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                diff = x - ys
                if diff < 0:
                    diff = -diff
                g = gcd(diff, n)
        if g != n:
            return g
        c += 1

def sigma(n):
    f = factor(n)
    total = 1
    for p, e in f.items():
        total *= (p ** (e + 1) - 1) // (p - 1)
    return total

def solve(data):
    lines = data.split()
    if not lines:
        return ''
    n = int(lines[0])
    out = []
    for i in range(1, n + 1):
        x = int(lines[i])
        out.append(str(sigma(x)))
    return '\n'.join(out) + '\n'

def _find_input():
    indir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    if os.path.isdir(indir):
        try:
            names = sorted(os.listdir(indir))
        except OSError:
            names = []
        for nm in names:
            if nm.endswith('.in'):
                return indir + '/' + nm, outdir + '/' + nm[:-3] + '.out'
    return None, None

def main():
    inp, outp = _find_input()
    if inp is not None:
        with open(inp, 'r') as f:
            data = f.read()
        res = solve(data)
        os.makedirs(os.path.dirname(outp), exist_ok=True)
        with open(outp, 'w') as f:
            f.write(res)
        return
    # fallback: argv or stdin/stdout (local testing)
    if len(sys.argv) >= 3:
        with open(sys.argv[1], 'r') as f:
            data = f.read()
        res = solve(data)
        with open(sys.argv[2], 'w') as f:
            f.write(res)
    else:
        data = sys.stdin.read()
        sys.stdout.write(solve(data))

if __name__ == '__main__':
    main()
