# Divisor-sum sprint (make.fun)

Fast exact sum-of-divisors (sigma) for up to 128 integers up to 2^62-1, in Python 3.13 stdlib only.

Algorithm: trial division by small primes, deterministic Miller-Rabin (< 2^64), Brent's Pollard rho for the rest, with caching of repeated X. Entry point: `main.py` reads `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`) and writes `/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`).
