---
sidebar_label: "01 · States and transitions"
mdx:
  format: md
---

# Lesson 01 — Remember the answers

> **Chapter 10** · **Phase 1** · **Estimated time**: 25 min

## 1. Forty stairs
Uma climbs a staircase taking 1 or 2 steps at a time and wants the number of ways up 40 stairs. A recursive function is correct and runs for a very long time. It is asked the same question millions of times. How can it be asked once?

## 2. Why dynamic programming?
**Dynamic programming** (DP) solves each smaller question once, stores the answer, and reuses it. It applies when the same subquestions come up again and again.

## 3. Three decisions
1. **State**: what a stored entry means. `dp[i]` = number of ways to reach stair `i`.
2. **Transition**: how an entry follows from earlier ones. The last step was from `i-1` or `i-2`, so `dp[i] = dp[i-1] + dp[i-2]`.
3. **Base case**: `dp[0] = 1`, one way to be at the start: do nothing.

Then fill in an order where everything used is already filled.

```cpp
vector<long long> dp(n + 1, 0);
dp[0] = 1;
for (int i = 1; i <= n; i++) {
    dp[i] = dp[i - 1];
    if (i >= 2) dp[i] += dp[i - 2];
}
```

`O(n)` instead of exponential. For `n = 40` the value is `165,580,141`; larger `n` overflows, so statements ask for a remainder.

## 4. The first stairs
![A table of stair counts where each entry is the sum of the two before it.](../figures/10-01-states-and-transitions.svg "Each entry is built once from entries already filled")

```text
i        0   1   2   3   4   5
dp[i]    1   1   2   3   5   8
```

Check `i = 3`: `111`, `12`, `21`. Three ways.

The two cases, last step 1 and last step 2, cover every way and share none. That is the test for a transition: **complete** and **no double counting**.

**Memoisation** is the same idea written as recursion: before computing, look up whether the answer is stored. It computes only the states that are reached. The loop version is faster and has no depth limit.

For a "fewest" question, combine with `min` instead of `+`, and start unreached states at a value larger than any real answer.

Count the work to see the gain. The plain recursive function calls itself twice per stair, and for 40 stairs that is over `300` million calls. The table computes 41 entries, each from at most two others, so under 100 basic steps. Nothing about the answer changed: the same additions are done, each only once. The recursion tree was large because `ways(20)`, for example, was computed again inside thousands of different branches. A stored answer cuts off every repeated branch.

## 5. Trade-offs and misconceptions
- **"DP is a special algorithm to memorise."** It is a way of writing a recursion without repeating work.
- **"The state can be vague."** Write it as a sentence before any code. Most DP bugs are a state that means two things.
- **"More state is safer."** Each extra dimension multiplies time and memory.
- **Trade-off:** keeping only the last two values saves memory here and gives up the ability to look further back.

Find the running time as number of states times work per state. `200,000` states with 6 choices each is `1.2 * 10^6`: fast.

If a greedy rule fails, as with coins `4, 3, 1` in Chapter 04, DP is usually what works: it tries every last choice.

## 6. Knowledge Check

1. With steps of 1, 2 or 3, fill the table up to stair 4.
2. Stair 3 is broken and cannot be stood on. What is `dp[5]` for steps 1 and 2?
3. Coins `4, 3, 1`: what are the fewest coins for amounts 0 to 6?

## 7. Micro-exercise

Count strings of length `n` over `0` and `1` with no two `1`s in a row. Give state, transition and base case, then print values for `n = 1` to `8` and check `n = 3` by listing. A good answer includes the list.

## 8. Feedback and correction

Send the three decisions and values with `READY`. Your instructor will forbid three in a row instead. If your state does not record the last character, explain how you know it.
