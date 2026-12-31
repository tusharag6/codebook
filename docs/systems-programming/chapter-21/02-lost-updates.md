---
sidebar_label: "02 · Lost updates"
mdx:
  format: md
---

# Lesson 02 — Minus 63,967 visitors

> **Chapter 21** · **Phase 1** · **Estimated time**: 20 min

## 1. The hall is empty, says Ines. The screen disagrees

The fair has a limit for the fire service, so the screen now shows one number: how many people are in the hall. The thread of the west door adds 1 for everybody who comes in. The thread of the east door takes 1 away for everybody who leaves. On the first evening the last visitor goes home, and the screen says:

```text
inside: -12
```

Tomas writes a small program to test it. One million people come in, one million go out. He runs it six times:

```text
inside: -63967
inside: -250025
inside: -674419
inside: -63591
inside: -205027
inside: 0
```

Both threads are correct. Each one did exactly one million rounds.

## 2. One line that is three steps

This is all that the threads do:

```c
long inside = 0;

/* west door */  for (int i = 0; i < 1000000; i++) inside++;
/* east door */  for (int i = 0; i < 1000000; i++) inside--;
```

`inside++` looks like one action. The processor sees three. `objdump -d` shows the instructions (Chapter 17) of a finished program:

```text
mov    0x2e53(%rip),%rax        # 4018 <inside>     read from memory
add    $0x1,%rax                                    add, inside the processor
mov    %rax,0x2e48(%rip)        # 4018 <inside>     write to memory
```

Between the first and the third step, the new value exists only inside one processor. In memory there is still the old one, and everybody who looks there believes it.

## 3. Somebody else in the gap

Now both threads run on two processors at the same moment. Each one has its own `%rax`. If the second thread reads after the first one has read, and before it has written, then both calculate from the same old value. Both write. The later one wins, and the work of the other is gone. This is a **lost update**.

Two names belong to this. They are often mixed up, so look at them one at a time.

- A **race condition** is an error whose result depends on who is faster. The word is about the **result**: some orders are right, some are wrong.
- A **data race** is something more exact. Two threads use the same place in memory, at least one of them **writes**, and nothing makes one happen before the other. The word is about the **accesses**, whatever the result is.

For C, a data race is **undefined behaviour**, like a read behind the end of an array. So "it is only a counter, a small error does not matter" is not an argument. The compiler may assume that no data race exists, and build your program on that.

One computer with one processor is not safe either. The kernel can stop a thread after its first step, let the other one work for some milliseconds, and then continue. In five runs with `taskset -c 0`, which allows only one processor, the test program ended with 0, 0, 18,414, -110,336 and -794,642.

## 4. One person too few

Follow one unlucky moment. There are 57 people in the hall. One comes in and one goes out, so 57 is right afterwards, too.

| Step | West door, `%rax` | East door, `%rax` | `inside` in memory |
| ---: | ---: | ---: | ---: |
| 1 West reads | 57 | | 57 |
| 2 East reads | 57 | 57 | 57 |
| 3 West adds | 58 | 57 | 57 |
| 4 East subtracts | 58 | 56 | 57 |
| 5 West writes | 58 | 56 | 58 |
| 6 East writes | 58 | 56 | **56** |

![Three columns: west door, the variable inside, east door. Both doors read 57. West writes 58, then east writes 56.](../figures/21-02-lost.svg "East writes a result that was calculated before west had written.")

The visitor who came in has disappeared from the count. If steps 5 and 6 change places, the memory ends with 58, and the person who left is still counted. That is why Tomas's results could go in both directions.

One such moment is an error of 1. In the third run above, 674,419 more people had been lost at the west door than at the east door.

## 5. Trade-offs and misconceptions

- **"Use `inside += 1`, that is one step."** It is the same three steps. So is `inside = inside + 1`. What counts is what the processor does, not how short the line is.
- **`volatile` does not help.** This keyword forces the compiler to read and write the memory each time. It does not close the gap between the two. With `volatile` the test program ended with 0, 998,992 and 19,607.
- **"With `-O2` it is correct."** Five runs with `-O2` printed 0 each time. The compiler had turned the whole loop into a single addition of 1,000,000. The gap is still there, only you pass it once instead of a million times. The next change of the program, or of the compiler, can bring the error back.
- **Reading alone is harmless.** Threads that only read the same data need no protection, as long as nobody writes at the same time.
- **A place of its own is harmless, too.** `seen[0]` and `seen[1]` in Lesson 01 were two places.

**Why did nobody notice it during the test?** Between two visitors there are seconds, and the gap usually lasts less than a millionth of a second. A test with ten people nearly always passes. But at the fair the network stood still for some minutes. Then thousands of messages were waiting at both doors, and the two threads worked them off at full speed, at the same moment. That is close to Tomas's test, and there the gaps meet.

**Limit.** The table assumes that every thread sees every write in one common order. Real processors are more complicated, and compilers move accesses around. Chapter 23 looks at that. For now one rule is enough: if there is a data race, no table can tell you what may happen.

## 6. Knowledge Check

1. `inside` is 10. Three threads each execute `inside++` once. Which values can be there at the end? For the smallest one, write down an order of the reads and writes.
2. Two threads start with `inside = 0`, and each executes `inside++` **twice**. The first one reads 0 and is then stopped. Continue the story so that the result is 1 less than it should be, and then so that it is 2 less.
3. Is there a data race? (a) Two threads read a table that `main` filled before it started them. (b) One thread writes `limit`, another one reads it in a loop. (c) Ten threads each write into another element of one array.

## 7. Micro-exercise

Take one round of each door. There are four accesses: west reads (R1), west writes (W1), east reads (R2), east writes (W2). R1 always comes before W1, and R2 before W2. Write down all possible orders of the four, starting from 57, with the final value for each. How many orders are there, and how many are right? Then answer: why does this fraction not tell you how often the error happens in reality? A good answer has a complete table without repetitions and one sentence about time.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you another line, such as `if (highest < value) highest = value;`, and ask for the bad order. If you wrote "the two writes happened at the same time", look at the table again: the writes were neatly one after the other. Which two steps were too close?
