# Fastest Run-Length Encoder

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/WuYuanJie-211/rle-fast-1220/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/WuYuanJie-211/rle-fast-1220/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

A Python 3.13 entry for the make.fun Fastest Run-Length Encoder bounty.
It reads the single `.in` file in `/input`, run-length encodes one line of
lowercase letters (each maximal run becomes the letter followed by its
decimal length, so `aaabbc` becomes `a3b2c1`), and writes the answer to the
matching `.out` file in `/output`.

## Approach

The encoder avoids a Python-level loop over runs:

- The input bytes are viewed as one little-endian big integer. XORing the
  integer with itself shifted right by eight bits marks every position
  where a letter differs from its successor, i.e. every run end, in a
  single SWAR-style step. A byte translation turns that into a 0/1 mask.
- Two early exits cover the extreme shapes: a single repeated letter, and
  the all-runs-of-length-one case, which is emitted with strided bytearray
  assignment.
- In the general case the mask is split on its markers so each chunk length
  gives a run length minus one; run letters are picked with
  `itertools.compress`, counts come from an integer-keyed precomputed table
  (with a computed fallback for very long runs), and the two streams are
  interleaved by strided list assignment and joined in C-level loops. This
  shape was chosen by benchmarking whole-process timings against
  bytes-keyed counts, `zip`/`chain` interleaving, a bytes pipeline, and
  raw `posix` file I/O variants on Python 3.13.
- Non-ASCII input falls back to a character-wise encoder so multi-byte
  characters still count as single characters.

## Running it

The grader runs `python3 -P -s main.py` with the test file in `/input` and
expects the answer in `/output`. The program uses only the standard
library, reads no stdin, and writes only the output file (mode 0644).
