---
sidebar_label: "02 · Recursion for search"
mdx:
  format: md
---

# Lesson 02 — A function that solves a smaller copy

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. How many loops?
A lock has `n` digits, each from `0` to `2`. Sana must list all codes. With `n = 3` that is three nested loops. With `n` read from the input, you cannot type `n` loops. What replaces them?

## 2. Why recursion here?
You know **recursion**: a function that calls itself on a smaller problem until a base case. In search, it gives you one level of loop per call, as deep as needed.

Each call decides one position. The next call decides the rest.

## 3. The shape of a search
```cpp
void build(string& code, int n) {
    if ((int)code.size() == n) {      // base case: complete
        cout << code << '\n';
        return;
    }
    for (char d = '0'; d <= '2'; d++) {
        code.push_back(d);            // choose
        build(code, n);               // solve the rest
        code.pop_back();              // undo
    }
}
```

The three lines **choose, recurse, undo** are the pattern. After the undo, the string is exactly as it was before the choice, so the next choice starts clean.

`string&` passes the same string to every call. Without `&`, each call would get a copy, which is slower but needs no undo.

## 4. The call tree for two digits
Each node is a call. Leaves are complete codes.

![A call tree where the empty code branches into three first digits and each of those into three second digits.](../figures/03-02-recursion-for-search.svg "Each level of calls decides one position")

```text
""
  "0" -> "00" "01" "02"
  "1" -> "10" "11" "12"
  "2" -> "20" "21" "22"
```

With `3` choices and depth `n` there are `3^n` leaves. For `n = 2` that is `9`. For `n = 15` it is about `1.4 * 10^7`, near the limit. For `n = 30` it is about `2 * 10^14`, out of reach.

The leaves come out in lexicographic order because the loop tries digits from small to large. That is often required, and costs nothing.

The depth of calls is `n`. Each call uses a little memory on the **stack**, the area that tracks unfinished calls. Depth in the thousands is fine. Depth in the millions can crash.

Trace the first few steps yourself before running a search. The call with `""` chooses `0` and calls itself. That call chooses `0` again and calls itself. Now the string has two characters, so it prints `00` and returns. The undo removes the last `0`, and the loop moves to `1`, printing `01`. This order, going as deep as possible before trying the next choice, is called depth first, and you will meet it again with graphs.

## 5. Trade-offs and misconceptions
- **"Recursion is slower than loops."** A call has a small cost. In a search the number of candidates decides the time, not the calls.
- **"The base case can come last."** It must be tested before making more calls, or the function never stops.
- **"I do not need the undo."** Without it the string keeps growing and later codes are wrong.
- **Trade-off:** returning early when a partial choice already breaks a rule, called pruning, can skip huge parts of the tree. The rule must be one that no later choice can repair.

For example, if codes may not repeat a digit twice in a row, test it before the recursive call, not at the leaf.

## 6. Knowledge Check

1. How many codes does `build` print for `n = 4`?
2. If the line `code.pop_back()` is removed and `n = 2`, what is printed first, and what goes wrong right after it?
3. Codes must not have two equal neighbouring digits. Where do you add the test, and how many codes of length 3 remain?

## 7. Micro-exercise

Change the function to list all strings of length `n` over `a` and `b` that do not contain `bb`. Print the count for `n = 1` to `6`. A good answer lists the six counts and describes the pattern you see.

## 8. Feedback and correction

Send the counts and code with `READY`. Your instructor will forbid a different substring and ask where the check goes. If you filtered at the leaves, move the test earlier and compare the number of calls.
