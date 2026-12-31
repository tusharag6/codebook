---
sidebar_label: "02 · Limits pick the method"
mdx:
  format: md
---

# Lesson 02 — The limits tell you how fast to be

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Same question, different limits
Two problems ask you to count pairs with a given sum. One says `n <= 2,000`. The other says `n <= 200,000`. Dev solves the first with two loops and copies the code into the second. It fails with Time Limit Exceeded. Where in the statement was the warning?

## 2. Why read limits first?
The author of a problem chooses the limit on `n` on purpose. It is large enough to stop the methods that are meant to fail, and small enough for the intended one to pass. Reading it first tells you what kind of idea to look for.

## 3. From limit to method
Plug the largest `n` into each growth rate and compare with about `10^8` steps per second, the rule of thumb from Lesson 01.

| Largest `n` | What usually passes | Typical shape |
| --- | --- | --- |
| up to 10 | `O(n!)` | every ordering |
| up to 20 | `O(2^n)` | every subset |
| up to 500 | `O(n^3)` | three loops |
| up to 5,000 | `O(n^2)` | two loops |
| up to 200,000 | `O(n log n)` | sorting, then one pass |
| up to 10^7 | `O(n)` | one pass |
| up to 10^18 | `O(log n)` or a formula | halving, arithmetic |

`n!`, read "n factorial", is `n * (n-1) * ... * 1`. These are guides, not rules: they assume a 1 to 2 second limit and cheap steps. Chapter 03 teaches the subset and ordering loops.

## 4. Working it out for two cases
![A limit of two thousand allows two nested loops, while a limit of two hundred thousand makes the same loops take about four hundred seconds and points to sorting.](../figures/01-02-limits-pick-the-method.svg "The limit on n rules methods out before you write them")

```text
n <= 2,000     n^2 = 4,000,000          passes easily
n <= 200,000   n^2 = 4 * 10^10          about 400 s, fails
               n log n = 200,000 * 18   = 3,600,000, passes
```

So the second statement is telling Dev: find an `O(n log n)` or `O(n)` idea.

There is a second number to check. The answer itself can be large. With `200,000` equal values and the right target, the number of pairs is `200,000 * 199,999 / 2`, about `2 * 10^10`. That does not fit in an `int`, as Chapter 00 showed. The same limit line warns about both time and type.

A habit that works:

1. Write down the largest `n`.
2. Write the Big-O of your idea.
3. Multiply it out as a number.
4. If it is above about `10^8`, do not code it yet.

## 5. Trade-offs and misconceptions
- **"Always write the fastest algorithm."** If `n <= 100`, three loops are a million steps. A clever method adds bugs and no benefit.
- **"`n <= 10^18` means a loop to n."** That loop would take centuries. Such a limit asks for a formula or repeated halving.
- **"Memory never matters."** `10^7` integers of 4 bytes are 40 MB, which fits a 256 MB limit. `10^8` are 400 MB and do not.
- **Trade-off:** a method one step faster than needed is safer against a slow judge, but usually takes longer to write.

The table can be wrong near the edges. A tight `O(n^2)` with very cheap steps can pass `n = 20,000`, and a heavy `O(n log n)` can fail at `10^6`.

## 6. Knowledge Check

1. A statement says `n <= 100,000` with a 1 second limit. You have an `O(n^2)` idea. Estimate its running time.
2. A statement says `n <= 18`. Which row of the table is the author pointing you to, and what is the largest count of steps?
3. A problem asks for the sum `1 + 2 + ... + n` with `n <= 10^9`. Would a loop pass? Is there something with fewer steps?

## 7. Micro-exercise

Rank these from fastest to slowest for `n = 1000` by computing each count: `100n`, `n^2`, `10 n log n`, `2^n`. Then redo the ranking for `n = 10`. A good answer shows eight numbers and names which pair changed places.

## 8. Feedback and correction

Send your numbers with `READY`. Your instructor will give only a limit and ask which methods you would rule out. If you compared Big-O names without multiplying, do the multiplication first.
