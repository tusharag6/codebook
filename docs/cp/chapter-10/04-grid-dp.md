---
sidebar_label: "04 · Grid DP"
mdx:
  format: md
---

# Lesson 04 — Paths through a grid

> **Chapter 10** · **Phase 1** · **Estimated time**: 20 min

## 1. The robot and the holes
A robot starts in the top left of a `1,000` by `1,000` floor and moves only right or down. Some tiles are holes. Xan must count the routes to the bottom right. The count of routes is astronomically large. How can they be counted without walking them?

## 2. Why per cell?
Every route into a cell comes from the cell above or the cell to the left. If those two counts are known, this one is their sum. So there are only `10^6` states.

## 3. The recurrence
`ways[r][c]` = number of routes from the start to cell `(r, c)`.

```cpp
for (int r = 0; r < h; r++)
    for (int c = 0; c < w; c++) {
        if (grid[r][c] == '#') { ways[r][c] = 0; continue; }
        if (r == 0 && c == 0) { ways[r][c] = 1; continue; }
        long long up = r > 0 ? ways[r-1][c] : 0;
        long long left = c > 0 ? ways[r][c-1] : 0;
        ways[r][c] = (up + left) % M;
    }
```

`condition ? a : b` means "a if the condition holds, else b". Row by row order guarantees that both sources are ready. Cost `O(h * w)`.

A hole has `0` routes, which also removes every route through it.

## 4. A three by four floor
![Route counts in a three by four grid with one hole, ending at four.](../figures/10-04-grid-dp.svg "Each cell adds the routes from above and from the left")

```text
floor          ways
. . . .        1 1 1 1
. # . .        1 0 1 2
. . . .        1 1 2 4
```

There are `4` routes. Check the middle right cell: `1` from above plus `1` from the left.

The same frame handles other questions on grids:

| Question | Combine |
| --- | --- |
| most coins collected | cell value + max(up, left) |
| cheapest route | cell cost + min(up, left) |
| is there a route | up or left |

For minimum questions, cells outside the grid must count as very large, not `0`.

With no holes, the answer is the `C(r + c, r)` of Chapter 07. Holes break the formula, not the table.

To print one actual route and not only a number, walk backwards from the finish. At each cell, step to whichever neighbour, above or left, supplied the value: for counts, either one with a non-zero count will do, and for best sums, the one with the larger stored value. Collect the moves until the start, then reverse them. The table costs `h * w` memory for this. The walk itself is only `h + w` steps, so it adds nothing to the running time.

## 5. Trade-offs and misconceptions
- **"Use BFS to count routes."** BFS finds shortest distances. Here all routes have the same length and you are counting them.
- **"Moves in all four directions work too."** Then there is no order in which sources are ready, and routes can loop. This method needs one-way moves.
- **"Check only the end for a hole."** A hole at the start gives `0` as well.
- **Trade-off:** one row of length `w` is enough if you only need the final value, since each cell uses the row above and its left neighbour. Keep the full table to reconstruct a route.

Test the edges: a `1 x 1` floor has one route, standing still, unless the tile is a hole.

## 6. Knowledge Check

1. What happens to the example's answer if the top right tile becomes a hole?
2. Fill the table for a `2 x 3` floor with no holes.
3. For "most coins", why is `0` a wrong value outside the grid if coins can be negative?

## 7. Micro-exercise

A grid holds numbers. Find the largest sum along a right and down route, and print the route as `R` and `D`. Test with a case where the greedy choice of the larger neighbour is worse. A good answer shows that grid.

## 8. Feedback and correction

Send code and grid with `READY`. Your instructor will add diagonal moves. If your route prints backwards, say in which direction you traced it.
