---
sidebar_label: "02 · Two dimensional prefix"
mdx:
  format: md
---

# Lesson 02 — Rectangles in one step

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. Trees in a rectangle
A park is an `n` by `n` grid, `n = 1,000`, with a tree in some cells. There are `200,000` questions: how many trees lie in a given rectangle? Counting cell by cell takes up to `2 * 10^11` steps. Can the idea of Lesson 01 work in two directions?

## 2. Why a table?
A **2D prefix sum** stores, for every cell, the count in the rectangle from the top-left corner to that cell. Any other rectangle is then built from four of those.

Building it costs `n * n = 10^6` once. Each question costs four lookups.

## 3. Build and query
`s[r][c]` is the count in rows `1..r` and columns `1..c`. Row 0 and column 0 are zeros.

Shade the rectangle above the current cell in one colour and the rectangle to its left in another. Count how often each region was included before adding the cell itself.

The part above and the part to the left overlap in `s[r-1][c-1]`, so subtract it once.

For rows `r1..r2` and columns `c1..c2`:

Draw the rectangle ending at the bottom right. Cross out rows above the query and columns before it. Which corner was removed twice?

Take the big rectangle, remove the strip above, remove the strip to the left, then add back the corner that was removed twice. This add and subtract pattern is called **inclusion-exclusion**.

## 4. A three by three park
`1` means a tree.

![A three by three tree grid and its cumulative table, with the lower right two by two rectangle counted as three.](../figures/05-02-two-dimensional-prefix.svg "Take the big corner, remove two strips, add the overlap back")

```text
grid          table s
1 0 1         1 1 2
0 1 1         1 2 4
1 1 0         2 4 6
```

Question: rows 2 to 3, columns 2 to 3. The cells are `1 1` and `1 0`, so `3`.

By the formula: `s[3][3] - s[1][3] - s[3][1] + s[1][1] = 6 - 2 - 2 + 1 = 3`.

Without adding back `s[1][1]` you would get `2`: the top-left cell was subtracted with both strips.

For `n = 1,000`, the table has about `10^6` entries, around 4 MB as `int`. Counts fit in `int`, but sums of large values may need `long long`, which doubles the memory.

Draw the four rectangles when you write the formula. The answer you want is the lower right block. The big corner contains it, plus a strip above and a strip to the left. Both strips include the small top-left corner. Removing both therefore removes that corner twice, and adding it once puts the count right. If you can redraw this picture, you never need to memorise the signs or which index gets the `-1`.

## 5. Trade-offs and misconceptions
- **"Row prefixes are enough."** With one prefix per row, a query costs one step per row, up to `1,000`. That gives `2 * 10^8` for our questions: slower and sometimes too slow.
- **"The order of building does not matter."** Each cell needs the one above and to the left first. Row by row does that.
- **"Coordinates start at 0."** Then the `r1-1` lookups go to `-1`. Keep the zero border.
- **Trade-off:** the table answers instantly but cannot absorb changes. A planted tree changes up to `n * n` entries.

Check which coordinate the statement gives first. `(row, column)` and `(x, y)` are often reversed, and a square sample will not reveal it.

## 6. Knowledge Check

1. Using the table above, how many trees are in rows 1 to 2, columns 1 to 3?
2. Why is `s[r1-1][c1-1]` added rather than subtracted?
3. For `n = 5,000`, how many entries does the table have and roughly how many MB as `int`?

## 7. Micro-exercise

Build the table for your own 3 by 4 grid by hand, then write the program and compare. Ask one rectangle that touches row 1 and one that does not. A good answer shows your hand table.

## 8. Feedback and correction

Send both tables with `READY`. Your instructor will ask for the largest count in any `k` by `k` square. If your program differs from your hand table, find the first cell that differs.
