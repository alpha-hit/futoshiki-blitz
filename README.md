# futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/alpha-hit/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/alpha-hit/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki solver in pure Python: queue-driven bitmask domains,
singleton elimination, inequality bound trimming through empty cells,
hidden singles, and MRV branching. Reads a batch of puzzles
(T, then per puzzle `N K`, the grid with 0 for empty, and K
inequalities `r1 c1 r2 c2` meaning grid[r1][c1] < grid[r2][c2]) from
`/input/<id>.in` and writes the solved grids to `/output/<id>.out`;
with no `/input` file it reads stdin and writes stdout.

## Run it

```sh
python3 -P -s main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) — Futoshiki Blitz: Fastest Inequality Grid Solver.</sub>
