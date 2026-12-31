---
sidebar_label: "02 · In which order"
mdx:
  format: md
---

# Lesson 02 — It worked until somebody made it faster

> **Chapter 23** · **Phase 1** · **Estimated time**: 20 min

## 1. One option too many

A price sign in the canteen waits for the price of the day. One thread waits for a flag, the other one sets the price and then the flag:

```c
static int price;
static int ready;

static void *reader(void *arg)
{
    while (ready == 0) {}
    printf("price: %d\n", price);
    return arg;
}
/* in main, one second later */
    price = 250;
    ready = 1;
```

Tomas has tested it for a week. Every time it printed `price: 250`. For the real sign he adds `-O2`, so that the compiler makes the program fast. Now it prints nothing. It uses a whole core and does not end.

"The compiler is broken," he says. Ines asks: "What did you promise it?"

## 2. You wrote an order. Who else knows about it?

A compiler may change everything that **one** thread cannot notice. Here is what it made of the loop, shortened:

```text
    mov    ready,%eax
    test   %eax,%eax
    je     stay
    ...
stay:
    jmp    stay
```

It reads `ready` once. If that was 0, it jumps to a line that jumps to itself, for ever. For a single thread this is correct: nothing in the loop changes `ready`. That another thread might do so was never said. It is a data race, as in Chapter 21.

The processor does something similar. A core does not wait until a value has reached the memory. It puts it aside and goes on. It also reads some values earlier than you wrote. For its own thread the result is always the same. Another core may see the writes in a different order.

So even after the loop, the reader could see `ready == 1` and a `price` of 0.

## 3. A flag that carries a promise

What the program needs is one sentence: **"If you see my flag, you also see everything that I did before it."** In C, you say this with the operations on the flag:

```c
price = 250;
atomic_store_explicit(&ready, 1, memory_order_release);
```

```c
while (atomic_load_explicit(&ready, memory_order_acquire) == 0) {}
printf("price: %d\n", price);
```

- A write with **release** says: nothing that stands before it may move behind it.
- A read with **acquire** says: nothing that stands after it may move in front of it.

If the acquire reads the value that the release has written, the two are connected. Everything before the release **happens before** everything after the acquire, as in the notes of the race detector. `price` itself stays a plain `int`. At the moment of reading, nobody writes it any more.

![The writer sets price to 250 and then writes the flag with release. The reader reads the flag with acquire and then reads the price. An arrow leads from the release to the acquire. Two crossed arrows show moves that are forbidden.](../figures/23-02-release.svg "The flag connects the two threads. What stands before it on the left is visible after it on the right.")

You have used this pair for two Chapters. `pthread_mutex_unlock` is a release and `pthread_mutex_lock` is an acquire. That is why data under a lock needs nothing else.

## 4. The order that nobody expects

Release and acquire carry messages in one direction. Now a case with two directions. Two guards want to enter a small room, and only one may be inside. Each one first puts up a hand and then looks at the other:

```text
guard A:  a = 1;  look at b          guard B:  b = 1;  look at a
```

Whoever comes second must see the hand of the first. So at least one of them sees a 1. Can both see 0? One million tries on this computer:

| Order used | both saw 0 |
| --- | ---: |
| release and acquire | 32,121 |
| the default of C | 0 |

**Measured result**, on a normal x86-64 processor.

In 3 percent of the tries, both guards walked in. Each core had put its own 1 aside, on the way to the cache, and had already looked at the other one. Neither release nor acquire forbids that.

The default does. If you write only `ready = 1` or `if (ready)` for an atomic variable, C uses **sequentially consistent** order: all threads see all such operations in one common order, as in the tables that you draw. Only with it are your tables always right.

## 5. Trade-offs and misconceptions

- **Use the default.** Change `ready` to `atomic_int`, write `ready = 1`, and the sign is repaired, also with `-O2`. The special orders are for places where you have measured that the default is too slow.
- **"It works on my computer" is weak evidence here.** x86-64 never moves a write in front of an earlier write. The ARM processors in phones and in many servers do. The same program with a plain flag can print 250 on one computer for years, and 0 on the other.
- **"I put a `sleep` in between" repairs nothing.** Time is not an order. It makes the error rarer, and so harder to find.
- **`volatile` is not enough.** It forces the compiler to read each time, so the loop ends. It says nothing to the processor about the order of `price` and `ready`.
- **`memory_order_relaxed`** promises only that the single step is atomic. That is enough for a counter that is read after all threads have been joined.

**Limit.** The rule for programs is much simpler than the hardware: without a data race, and with the default order, you may think in tables. As soon as you leave this area, you need the exact rules of the C standard.

## 6. Knowledge Check

1. Somebody exchanges the two lines of the writer: first the flag with release, then `price = 250`. What can the reader print? Which half of the promise is broken, and does the detector report something?
2. A thread fills an array of 1,000 numbers and then sets `done`, an atomic flag with the default order. Three other threads wait for `done` and then read the array. Does the array have to be atomic? Say why, with the words "before" and "after".
3. Tomas replaces the flag by a mutex: the writer sets `price` and `ready` under the lock, and the reader checks `ready` under the lock in a loop. Is the program correct? What is still bad about it, and which tool from Chapter 22 is missing?

## 7. Micro-exercise

Four pieces of code. In each one, thread 1 prepares something and thread 2 uses it. Decide for each: **guaranteed**, or **luck**.

(a) Thread 1 fills `list` and then calls `pthread_create` for thread 2, which reads `list`. (b) Thread 1 writes `size = 9` and then `pointer = block`, both plain variables. Thread 2 waits in `while (pointer == NULL) usleep(100);` and reads `size`. (c) The same as (b), but `pointer` is atomic with the default order. (d) `count` is atomic, thread 1 does `count++` and then `name = "Mia"`, thread 2 waits until `count` is 1 and reads `name`.

Write (b) and (c) as small programs and run them with `-fsanitize=thread`. A good answer gives for each piece the pair of operations that connects the two threads, or says that there is none. For (d) it names the line that must move.

## 8. Feedback and correction

Send your four decisions and the two outputs with `READY`. The instructor will take one of your "guaranteed" pieces, change one line, and ask again. If you wrote "atomic makes the other thread see it faster", correct that: it is not about speed. Which promise does the flag make about the **other** variables?
