---
sidebar_label: "04 · Splitting work"
mdx:
  format: md
---

# Lesson 04 — Four threads, 66 times slower

> **Chapter 21** · **Phase 1** · **Estimated time**: 20 min

## 1. The faster version

After the fair, the card readings of three years are in memory: 200 million visits, each with its length in seconds. Ines wants the sum. A simple loop needs 0.083 seconds.

Tomas has learned about threads and locks. He divides the visits among four threads. All of them add to one `total`, and each addition is protected. The result is correct. It takes 5.493 seconds.

## 2. Where do the 5.4 seconds go?

His thread function contains this loop:

```c
for (long i = from; i < to; i++) {
    pthread_mutex_lock(&lock);
    total += seconds[i];
    pthread_mutex_unlock(&lock);
}
```

The critical section contains all the work that there is. Only one thread at a time can be inside, so the four never work at the same time. In exchange they pay for the lock, 200 million times.

| Version | Time | Per visit |
| --- | ---: | ---: |
| One thread, no lock | 0.083 s | 0.083 s / 200,000,000 = 0.4 ns |
| One thread, with the lock | 1.279 s | 1.279 s / 200,000,000 = 6.4 ns |
| Four threads, with the lock | 5.493 s | 5.493 s / 200,000,000 = 27.5 ns |

**Measured results**, `gcc -O2`, 6 processor cores that can run 12 threads.

The lock costs 6 ns when nobody disturbs. With four threads that all want it, it becomes four times as expensive: threads fall asleep, wake up, and the lock itself travels from one processor to the next. When threads often want the same lock at the same time, this is called **contention**.

## 3. Share the input, not the result

The solution is to need the lock less often: 4 times instead of 200,000,000 times. Adding has a useful property: you may add up parts first, and then the sums of the parts. So:

1. Cut the input into as many pieces as there are threads.
2. Each thread adds up its piece in **a variable of its own**. No lock, no data race: the input is only read, and the sum belongs to one thread.
3. At the end, each thread hands over **one** number.

For the third step there are two good ways. The thread can add its sum to `total` under the lock, once. Or it writes the sum into a place of its own, and `main` adds the places up. `main` may read them only **after** `pthread_join`. Before that, they are the data race from Lesson 02 again.

**Cutting.** 10 visits for 3 threads: 10 / 3 = 3, and one is left over. Somebody must take it. And with 2 visits for 3 threads, someone gets nothing. Say for each piece where it begins and where it ends, and check that the end of one is the beginning of the next.

## 4. Two kinds of work

The second column of this table adds the 200 million numbers in this way. The third one is another program: a long calculation of about 30 ns for each of 20 million numbers.

| Threads | Only adding | Much calculation |
| ---: | ---: | ---: |
| 1 | 0.083 s | 0.617 s |
| 2 | 0.056 s | 0.328 s |
| 4 | 0.048 s | 0.193 s |
| 8 | 0.048 s | 0.141 s |
| 12 | 0.047 s | 0.146 s |

**Speed-up** is the time with one thread divided by the time with several. For the calculation with 4 threads it is 0.617 / 0.193 = 3.2.

![Speed-up against the number of threads. The calculation follows the ideal line up to 2 threads, reaches 3.2 at 4 threads and stays near 4.3 from 8 threads on. Only adding stays below 1.8.](../figures/21-04-speed.svg "Two programs, cut in the same way. One of them stops gaining almost at once.")

Three things hold the lines down:

- **The cores.** This computer has 6. Each core can run two threads, but these two share its calculating parts. So above 6 there is not much to win.
- **The memory.** Adding takes 0.4 ns, and the numbers have to come from memory first. The path from memory to the processors is shared. Two or three threads fill it, and the others wait for data. Chapter 20 showed how expensive that path is.
- **The part that nobody shares.** If a program reads a file for 2 seconds in one thread, and then calculates for 8, four threads make it 2 + 8 / 4 = 4 seconds. Without threads it was 10 seconds, so the speed-up is 10 / 4 = 2.5. Four threads do not make it four times as fast. You know this as Amdahl's law.

## 5. Trade-offs and misconceptions

- **"More threads, more speed" is a guess until you measure it.** Compare with the simple loop, not with the slowest version.
- **Small work does not pay.** Starting and joining one thread took about 129,000 ns in Lesson 01. In this time the simple loop adds 129,000 / 0.4 = about 320,000 numbers.
- **Not everything can be cut so easily.** A sum, a count and a maximum can. A calculation in which each step needs the result of the one before cannot.
- **A position in a file is shared, too.** All threads use the same descriptor, and `read` moves its position. In a test, one thread wanted the first half of `ABCDEFGHIJ` and another one the second half. Each called `lseek` and then `read`. In 23 of 10,000 tries they received the wrong half, or nothing. Between the two calls there is a gap, exactly as in `inside++`. The call `pread(fd, bytes, size, offset)` has the position as its fourth value and does not touch the shared one: 0 of 10,000.

**Limit.** These times belong to one computer, and other programs were running at the same time, so each value is the best of seven runs. On your computer the lines will bend at other places. The reasons for bending are the same.

## 6. Knowledge Check

1. A program reads its input in one thread for 3 seconds and then analyses it for 9 seconds. The analysis can be cut perfectly. How long does it take with 3 threads, and what is the speed-up? What is the best that a very large number of threads could reach?
2. Tomas repairs his loop differently: he takes the lock once, before the loop, and gives it back after it. Is the result right? How long will four threads take, roughly?
3. Twelve threads search for the longest visit. Describe what each one keeps for itself, what it hands over, and how the final answer is made. What must a thread hand over if its piece is empty?

## 7. Micro-exercise

A photo program makes small versions of 1,000 pictures. For each one, it reads a file (4 ms, the disk serves only one at a time), calculates (20 ms on one core), and adds 1 to a progress number on the screen under a lock (1 µs). The computer has 8 cores. Calculate the time with 1 thread and with 8 threads. Then name the part that decides from how many threads on nothing gets faster, and calculate this number of threads. Does the lock matter? A good answer shows each multiplication with units, and says what you would improve first: the lock, the number of threads, or the reading.

## 8. Feedback and correction

Send your calculation with `READY`. The instructor will change one of the times and ask which part is the limit now. If you wrote "threads are slow" about section 1, compare the first two lines of the table in section 2: how much of the time was there before any second thread existed?
