---
sidebar_label: "03 · Locks"
mdx:
  format: md
---

# Lesson 03 — 299 people in two halls

> **Chapter 21** · **Phase 1** · **Estimated time**: 20 min

## 1. The total is repaired. The sum is not

Ines has added two lines around each `inside++` and `inside--`. Since then the evening ends with 0, day after day. The fair grows, and now there are two halls, A and B, with a door between them. The screen shows the sum.

Tomas tests it with 300 people. One of them walks from A to B and back, without a pause. Nobody enters or leaves the building. The screen program looks one million times:

```text
299: 533506
300: 465142
301: 1352
```

More than half of the time, one person is missing. And 1,352 times there was one too many. Every access to every number has Ines's two lines around it.

## 2. What the two lines do

What Lesson 02 needs is simple to say: while one thread is between reading and writing, no other thread may begin. The tool for this is a **mutex**, from "mutual exclusion". Most people just say **lock**.

```c
pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;   // one, shared by all

pthread_mutex_lock(&lock);
inside++;
pthread_mutex_unlock(&lock);
```

A mutex is free or taken. `lock` on a free one takes it and continues at once. `lock` on a taken one makes the thread sleep, until the owner calls `unlock`. So only one thread at a time can be between the two calls. The code between them is called a **critical section**.

With this, the test program from Lesson 02 ends with 0 each time. Whoever comes second now reads the value that the first one has written.

So why is the sum of two halls wrong?

## 3. What must be true whenever somebody looks

Look at one walk from A to B, as Tomas has written it:

```c
pthread_mutex_lock(&lock);  a--;  pthread_mutex_unlock(&lock);
pthread_mutex_lock(&lock);  b++;  pthread_mutex_unlock(&lock);
```

There is no data race here. But between the two lines the lock is free, and at this moment the person is in no hall at all.

A sentence that must be true whenever another thread can look at the data is called an **invariant**. Here it is: *a + b is the number of people in the building.* A change in two steps breaks it for a short time. That cannot be avoided. What you can avoid is that somebody sees it.

So the rule for the size of a critical section is this: **take the lock before you break the invariant, and give it back after you have repaired it.** Not one line earlier, and not one line later than needed.

And whoever reads needs the same care. If the screen takes the lock for `a`, gives it back, and takes it again for `b`, then the world can change between its two looks.

## 4. Two ways to be wrong, and one to be right

At first there are 200 people in A and 100 in B.

```text
walker: a = 199                                             b = 101
screen:           reads a: 199      reads b: 100                       299

walker:                     a = 199, b = 101
screen: reads a: 200                            reads b: 101           301
```

In the first case the person is counted in no hall. In the second case they are counted in both. Each single number was correct at the moment when it was read.

![Above, the walker takes the lock for each hall separately, and the screen reads 199 and 100 in between, sum 299. Below, the walker changes both halls under one lock, the screen reads both after that, sum 300.](../figures/21-03-halls.svg "Above, the screen fits between the two halves of one step. Below, it has to wait.")

With both numbers in **one** critical section, for the walker and for the screen, the same million looks gave this:

```text
299: 0
300: 1000000
301: 0
```

**Measured result.**

## 5. What a lock does not do

- **It protects nothing by itself.** The variable does not know the lock. Only the agreement "whoever touches `inside` takes `lock` first" protects it. Tomas once forgot the two lines at the east door only. The results were -36,849, -60,910 and -29,831. One side with the lock is as good as none. So write the agreement down, beside the variable: `long inside; // protected by lock`.
- **It must be given back on every path.** The function below works for weeks, and one day the hall is full.
- **Taking it twice is not harmless.** If a function holds the lock and calls another one that takes the same lock, the thread waits for itself. An `unlock` by a thread that does not own the lock is undefined behaviour.
- **It gives no order.** The lock says "one at a time". It does not say who is next.

```c
bool enter(void)
{
    pthread_mutex_lock(&lock);
    if (inside >= limit) return false;
    inside++;
    pthread_mutex_unlock(&lock);
    return true;
}
```

After the early `return`, the lock is taken for ever. The next thread that wants it sleeps and does not wake up. No error message appears, and the processor has nothing to do.

**The price.** Taking and giving back a free mutex costs about 6 nanoseconds here. Nobody has to ask the kernel for that. The real price is the waiting of the others. So do not hold a lock during anything slow: no `read`, no writing to a disk, no `sleep`. Copy the data under the lock, give it back, and then do the slow work with your copy.

**One lock or many?** One lock for everything is easy to get right, and at first it is nearly always enough. Several locks let more threads work at the same time, but every invariant that needs two of them becomes difficult. Chapter 23 shows how two locks can stop a program completely.

**Limit.** A mutex like this one works between the threads of one process. Two programs that change the same file need other tools.

## 6. Knowledge Check

1. In the function `enter` of section 5, where must `unlock` stand so that every path is right? Tomas proposes another repair: check `inside >= limit` **before** taking the lock. Which two things are wrong with that?
2. A list has the fields `first`, `last` and `length`. Adding an entry changes all three. Write the invariant in one sentence. Another thread only wants to read `length`, "and that is just one number". Does it need the lock?
3. One thread calculates a report for 40 ms and holds the lock during all of it. The doors need the lock 50 times per second. What does a visitor at the door notice? What would you do instead, and which small error does your solution accept?

## 7. Micro-exercise

A ticket shop has `int left = 80;` and `int sold = 0;`, one lock, and three functions. `buy` checks `left > 0` under the lock, gives the lock back, then takes it again for `left--; sold++;`. `cancel` does `left++; sold--;` under the lock. `print` writes both numbers with `printf` and takes no lock. Write down the invariant. For each function, find what is wrong or say why it is right, and give an order of events with two threads that shows each error. Then write the corrected `buy` on paper. A good answer has two errors with an order each, and one sentence that says why holding the lock during `printf` is a bad habit, too.

## 8. Feedback and correction

Send your answers with `READY`. The instructor will move one `unlock` up or down in your `buy` and ask what somebody else can see now. If you wrote "the lock protects the variable", say who has to do what so that this becomes true.
