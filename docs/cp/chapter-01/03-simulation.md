---
sidebar_label: "03 · Simulation"
mdx:
  format: md
---

# Lesson 03 — Just do what it says

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. A problem with no trick
The statement says: a water tank starts with `x` litres. Each hour a pump adds water, then a tap removes some. The tank never holds more than its capacity or less than zero. How much is in it at the end? Tara searches for a formula for ten minutes. There is a faster route.

## 2. Why simulate?
Many early problems describe a process. **Simulation** means keeping the current state in variables and performing each step of the process in order, exactly as written.

A formula has to account for every clamp, order and special case at once. A loop only has to get one step right.

It works when the number of steps is small enough to run, which you check with the counting from Lesson 01.

## 3. Three things to write down
1. **State**: the values that change. Here, the litres in the tank.
2. **Step**: what one round does to the state, in order.
3. **Stop**: how many rounds, or which condition ends it.

```cpp
int tank = x;
for (int h = 0; h < hours; h++) {
    int in, out;
    cin >> in >> out;
    tank = min(capacity, tank + in);
    tank = max(0, tank - out);
}
cout << tank << '\n';
```

`min(capacity, ...)` keeps the smaller of two values, so the tank cannot overfill. `max(0, ...)` stops it going below empty.

## 4. The trace that shows why order matters
Capacity `10`, start `6`, three hours with (in, out) pairs `(7, 2)`, `(1, 12)`, `(3, 0)`.

![A tank trace over three hours shows the level after the pump and after the tap, ending at three litres.](../figures/01-03-simulation.svg "Clamp after each half step, in the order the statement gives")

```text
hour   after pump        after tap
1      min(10, 13) = 10  max(0, 8)  = 8
2      min(10, 9)  = 9   max(0, -3) = 0
3      min(10, 3)  = 3   max(0, 3)  = 3
```

The answer is `3`. A formula such as `start + all in - all out` gives `6 + 11 - 14 = 3` here only by luck: in hour 1 three litres were lost to overflow, and in hour 2 three litres of demand could not be met. Change either amount and the formula is wrong.

Swapping the two lines inside the loop also changes the answer on other inputs. The statement's order is part of the state rules.

## 5. Trade-offs and misconceptions
- **"Simulation is the lazy answer."** When it is fast enough, it is the right one.
- **"It always works."** A process repeated `10^18` times cannot be run step by step. Then you look for a cycle or a formula.
- **"I can update several values in any order."** If one new value depends on another old value, save the old one first.

```cpp
int oldA = a;
a = b;
b = oldA;   // swap, using the saved value
```

- **Trade-off:** storing the whole history in a vector makes checking easy and costs memory. Keep only what the next step needs.

Check the types too. A balance that grows each step may pass the range of `int`.

## 6. Knowledge Check

1. With capacity `8`, start `0` and hours `(5, 1)`, `(9, 2)`, what is the final amount? Show both halves of each hour.
2. In the same tank loop, the two update lines are swapped. Which single hour `(in, out)` from a start of `10` with capacity `10` gives different results?
3. A process runs `n <= 10^12` rounds. Why is a plain loop not acceptable, and what would you count to be sure?

## 7. Micro-exercise

A frog starts at position 0 and follows a string of `L` and `R` moves, but cannot go left of 0 or right of `m`. Write and run a program that prints the final position and the number of blocked moves. Test it on your own three strings. A good answer includes one string where a move is blocked at each end.

## 8. Feedback and correction

Send your code and the three runs with `READY`. Your instructor will add a rule, such as a move that happens twice, and ask which line changes. If you tried to count `L` and `R` and subtract, run a string that hits the wall.
