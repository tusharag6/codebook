---
sidebar_label: "05 · Stress testing"
mdx:
  format: md
---

# Lesson 05 — Let the computer find your bug

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. Wrong on test 7
Vik's fast solution passes the samples and fails on a hidden test. Vik tries ten inputs by hand and all pass. The bug needs a case Vik would not think of. How do you find an input like that?

## 2. Why compare two programs?
A brute force solution from this Chapter is slow but hard to get wrong. On small inputs, its answer is a reliable reference.

**Stress testing** means generating many small random inputs, running both programs on each, and stopping at the first disagreement.

## 3. The four parts
1. `gen`: prints one random input, chosen by a **seed**, a number that makes the random choices repeatable.
2. `brute`: the simple solution.
3. `sol`: your fast solution.
4. A script that loops over seeds and compares outputs.

The core of a generator:

```cpp
mt19937 rng(stoi(argv[1]));                  // the seed
auto pick = [&](int lo, int hi) {
    return lo + (int)(rng() % (hi - lo + 1));
};
int n = pick(1, 6);
cout << n << '\n';
for (int i = 0; i < n; i++) cout << pick(-5, 5) << ' ';
```

`mt19937` is the library's random number generator. Here `argv[1]` is the first word typed after the program name.

The kit in `chapter-03/stress/` has all four pieces: `bash stress.sh ../src/my.cpp 500` runs 500 seeds. Edit `gen.cpp` and `brute.cpp` to match your problem.

## 4. A found counterexample
Task: largest sum of a non-empty run of neighbouring values. A fast solution starts with `best = 0`.

![A generator feeds the same input to a simple and a fast program, whose outputs are compared, stopping at the first difference.](../figures/03-05-stress-testing.svg "Same input, two programs, stop at the first difference")

```text
(illustration: your seeds will produce other inputs)
seed 1    input 3: 2 -1 4     both print 5
seed 2    input 2: 1 1        both print 2
seed 3    input 2: -4 -2      brute -2, fast 0   STOP
```

The failing input has two numbers, both negative. Now the trace is short: the empty run, sum `0`, was allowed by mistake. Start `best` with the first element.

Keep sizes small. With `n` up to `6` and values from `-5` to `5`, ties, repeats and negatives appear often, and you can trace any failure by hand.

Read the failing case before touching the code. Ask what is special about it: all values negative, a single element, two equal values, or the best answer at the very end. That property usually names the bug. Then fix the program and run the same seeds again, starting from seed 1. The old failure must pass, and nothing that passed before may start failing. Keep the failing input in a file so you can rerun it alone.

## 5. Trade-offs and misconceptions
- **"Random large inputs are stronger tests."** The brute force cannot finish them, and you cannot read them.
- **"No mismatch means the solution is correct."** It means it agrees on the inputs generated. A generator that never makes equal values will never test them.
- **"The brute force can reuse the fast code."** Then both share the bug. Write it independently.
- **Trade-off:** setting this up takes ten minutes. It is for after a contest, or for practice, and rarely for an easy problem.

It does not find speed problems. For those, generate one maximum-size input and time the fast program.

If several answers are valid, as in some construction problems, comparing text is wrong. Write a **checker** that tests whether the printed answer obeys the rules instead.

## 6. Knowledge Check

1. The generator uses `pick(1, 100)` for values. Which kind of bug from this Lesson can it never find?
2. Why should the generator take a seed instead of using the current time?
3. Your brute force and fast solution both print `0` for all-negative input, but the judge says Wrong Answer. What went wrong in the testing?

## 7. Micro-exercise

Run the kit on a deliberately broken program: the largest-run-sum program from this Lesson with `best` starting at `0`, which matches the given `brute.cpp`. Record the first failing seed and input. A good answer gives the input and explains why smaller `n` made it easy to see.

## 8. Feedback and correction

Send the seed and input with `READY`. Your instructor will give a problem and ask what your generator must produce. If your `n` went up to `1000`, lower it to 6 first.
