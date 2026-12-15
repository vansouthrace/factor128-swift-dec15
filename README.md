# factor128-swift

[![make.fun bounty](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/vansouthrace/factor128-swift-dec15/rank.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/vansouthrace/factor128-swift-dec15/reward.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

The fastest Python factorer I could write for the make.fun bounty
[Crack 128 Big Numbers](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb):
given up to 128 integers, each between 2 and 2^62 − 1, print every prime
factor of each, non-decreasing, with multiplicity, one line per number.

## How it works

Each number runs a three-stage pipeline, cheapest test first:

1. **Small factors out fast.** Powers of two come off with one bit trick,
   then trial division by the 168 primes below 1000 strips the small
   factors that smooth and mixed numbers are full of.
2. **Exact primality.** The seven-base deterministic Miller–Rabin test
   (bases 2, 325, 9375, 28178, 450775, 9780504, 1795265022) decides every
   integer below 2^64, so strong pseudoprimes and Carmichael numbers in
   range are still caught; below 2^32 the bases 2, 7, 61 are already exact
   and the smaller factors skip four powmods. Large primes finish here, in
   microseconds.
3. **Pollard's rho with Brent's cycle search** splits the remaining
   composites, batching 128 steps between gcds and replaying a batch
   step-by-step only when it catches both factors at once. A perfect-square
   check short-circuits prime squares, and duplicate inputs are answered
   from a cache.

The search is fully deterministic — the polynomial constant walks
1, 2, 3, … on an unlucky cycle — so repeated runs write identical bytes.

## Run it

Python 3.13, standard library only, exactly as the grader runs it:

```sh
python3 -P -s main.py
```

It reads the single `.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`) and
writes the matching `.out` file to `/output` (or `$MAKEFUN_OUTPUT_DIR`).
Input: a line `N`, then `N` integers. Output: one line of space-separated
prime factors per integer — `360` becomes `2 2 2 3 3 5`.

## License

MIT — see [LICENSE](LICENSE).
