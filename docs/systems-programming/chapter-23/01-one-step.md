---
sidebar_label: "01 · One step"
mdx:
  format: md
---

# Lesson 01 — Locker 41

> **Chapter 23** · **Phase 1** · **Estimated time**: 20 min

## 1. Forty lockers, forty-one keys

The gym on the ground floor has 40 lockers. Four machines at the entrance give out keys, and each machine is a thread of one program on `web-03`. In the evening all keys come back. After three years, a guest stands there with a key for locker 41. There is no locker 41.

Tomas looks for a lost update, as in Chapter 21. But somebody had thought of that:

```c
static atomic_int left = 40;

bool take_key(void)
{
    if (left > 0) {
        left--;
        return true;
    }
    return false;
}
```

The race detector is silent. Tomas lets the four machines give out all keys as fast as they can, 100,000 days in a row:

```text
40 keys: 99907 days
41 keys: 91 days
42 keys: 2 days
```

**Measured result.** So what does `atomic` promise, and what does it not?

## 2. What the processor can do in one step

In Chapter 21, `inside++` was three steps: read, add, write. Another thread could come between them. For small values the processor has instructions that do all three as one. For everybody else, such a step has either not begun, or it is finished. An operation like this is called **atomic**.

In C you get it with `<stdatomic.h>` and a type such as `atomic_int` or `atomic_long`. These are the lines for a plain `left--` and an atomic one:

```text
	subl	$1, left(%rip)
	lock subl	$1, left(%rip)
```

The first line looks like one step. But inside, `subl` still reads, subtracts and writes, and another core can come between. The word `lock` closes this gap. It is not a mutex. The core keeps the cache line for itself during this one instruction.

Atomic accesses are never a data race. So the detector was silent, and it was right.

## 3. Two correct steps with a gap between them

Now read `take_key` again. `left > 0` is one atomic step. `left--` is another one. Between them stands nothing that keeps the others out. One key is left:

| Step | Machine 1 | Machine 2 | `left` |
| ---: | --- | --- | ---: |
| 1 | looks: 1 | | 1 |
| 2 | | looks: 1 | 1 |
| 3 | takes one | | 0 |
| 4 | | takes one | **-1** |

No update was lost. But the decision of machine 2 was made for a world that no longer existed. Making the variable atomic makes the **steps** safe, not the **thought** that connects them.

What we need is one step that says: "Take one, but only if the number is still the one I looked at."

## 4. Compare and swap

That step exists, and it is called **compare-and-swap**, or CAS. In C:

```c
atomic_compare_exchange_strong(&left, &seen, seen - 1)
```

As one step, it compares `left` with `seen`. If they are equal, it writes `seen - 1` into `left` and returns `true`. If not, it changes nothing in `left`, puts the present value into `seen`, and returns `false`. So after a refusal you know the new number, and decide again:

```c
bool take_key(void)
{
    int seen = left;
    while (seen > 0)
        if (atomic_compare_exchange_strong(&left, &seen, seen - 1))
            return true;
    return false;
}
```

The same moment as before, with the last key:

| Step | Machine 1 | Machine 2 | `left` |
| ---: | --- | --- | ---: |
| 1 | looks: 1 | | 1 |
| 2 | | looks: 1 | 1 |
| 3 | 1 is still there: writes 0 | | 0 |
| 4 | | expects 1, finds 0: refused | 0 |
| 5 | | `seen` is 0, the loop ends | 0 |

![Above, both machines look and see 1, and both take one, so left becomes minus 1. Below, the second machine is refused because left is no longer 1.](../figures/23-01-cas.svg "Above, the look and the taking are two steps. Below, the taking looks again by itself.")

With this function, the program had 100,000 days with 40 keys. **Measured result.**

If a thread is refused, another one has been successful in between. So somebody always gets on. Code with this property is called **lock-free**. It does not mean that each single thread gets on quickly.

## 5. Trade-offs and misconceptions

Fifty million steps by one thread, with nobody else there:

| Way | Time for one |
| --- | ---: |
| plain `++` in memory | 0.2 ns |
| atomic `++` | 1.6 ns |
| compare-and-swap in a loop | 1.9 ns |
| `lock`, `++`, `unlock` | 4.5 ns |

**Measured result.**

- **"Atomic is the fast mutex" is wrong.** It protects one value in one step. If two values belong together, such as `left` and a list of free numbers, you need a critical section.
- **"The type makes my whole line atomic" is wrong.** `left--` and `left += 2` are one step each. `left = left - 1` is one atomic read and one atomic write, and between them there is a gap.
- **A CAS loop is good for a short calculation.** If many threads try at the same time, most of them calculate for nothing and begin again. If the calculation is long, use a mutex.
- **Atomic variables are good for** counters, for a flag such as "stop now", and for a number that everybody gets only once. For nearly everything else, use a mutex.

**Limit.** CAS compares values, not history. If a number goes from 7 to 8 and back to 7 while you calculate, you do not notice it. For a number of keys that does not matter. For an address that was freed and given out again, it does.

## 6. Knowledge Check

1. `left` is 5. Machines 1, 2 and 3 have all read 5, and now they call the CAS from section 4 in this order. Write down the result of each call, the new value of `left`, and the `seen` of each machine. How many further calls are needed until all three have a key?
2. A colleague writes `int number = next; next = number + 1;`. `next` is an `atomic_int`, and each visitor must get a number of their own. Show an order of steps in which two visitors get the same one. Then name an operation from this page that repairs it in one line.
3. The gym also wants to know which locker is free, and keeps `left` and an array `free_number[40]`. Tomas makes `left` atomic and the array too. What can a machine still do wrong? What would you use here?

## 7. Micro-exercise

A sign shows the largest crowd of the day. Each door calls `seen_crowd(int people)` after counting. The code is `if (people > most) most = people;`, and `most` is an `atomic_int`. First make a table like the one in section 3, in which the doors report 80 and 95 and the sign ends with 80. Then write the function with a compare-and-swap, and try both versions with two threads. To make the gap wide, put `usleep(1000)` between looking and writing, and run each version 20 times. A good answer has the table, the number of wrong runs for both versions, and one sentence that says when your loop ends **without** having written anything.

## 8. Feedback and correction

Send your table, code and answers with `READY`. The instructor will change one word in your loop, for example `if` for `while`, and ask what the sign shows then. If you wrote "it is atomic, so it is safe", say which **one** step is meant, and what stands before and after it.
