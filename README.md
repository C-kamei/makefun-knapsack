# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/C-kamei/makefun-knapsack/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/C-kamei/makefun-knapsack/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A single `main.py` (Python 3.13, standard library only) for the
[0/1 Knapsack Blitz](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on make.fun. It reads the batch of cases from the only file in
`/input` and writes one exact optimum per case to `/output`.

## Method

Per case it picks the cheapest exact method for the bound the case meets:

- **All fit** — if the usable items' total weight is within capacity,
  the answer is their total value.
- **Lane-parallel DP over capacities** — the DP table is packed into one
  big integer, one lane per capacity with a guard bit per lane. Shifting
  by an item's weight in lanes and adding its value broadcast to every
  lane forms the candidate table; a SWAR comparison takes the lane-wise
  maximum, so each item updates all capacities in a few C-level
  big-integer operations.
- **Lane-parallel DP over values** — the same packing with one lane per
  total value holding the least weight reaching it, capped at an INF
  above the capacity, with a SWAR lane-wise minimum.
- **Meet in the middle** — for few items with large weights and values,
  both halves are enumerated, the right half is pruned to its Pareto
  frontier, and each left subset is matched by binary search.

When many items share a weight (capacity DP) only the best values that
could ever be taken are kept, and when many share a value (value DP)
only the smallest weights whose prefix fits are kept.

Verified against the public examples, a brute-force fuzz over 3,000
small random cases (each DP forced in turn), and self-generated
batches shaped like each hidden test kind, where it agrees with a
plain textbook-loop solver on two seeds while running the DP-heavy
batches roughly twice as fast.
