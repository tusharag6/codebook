---
sidebar_label: "04 · Nobody is stuck"
mdx:
  format: md
---

# Lesson 04 — Nine turns in five seconds

> **Chapter 23** · **Phase 1** · **Estimated time**: 20 min

## 1. The door that hardly ever gets in

One program on `web-03` has two threads and one lock around the list of visits. The first thread writes the monthly report. It takes the lock, works for 1 ms, gives it back, and does it again. The second thread belongs to the door. It takes the lock, adds one visit, which needs almost no time, gives it back, and rests for 1 ms.

Tomas expects them to take turns. He lets the program run for 5 seconds, three times:

```text
report 4894 times, door 16 times, longest wait of the door 812 ms
report 4824 times, door 23 times, longest wait of the door 910 ms
report 4896 times, door 9 times, longest wait of the door 2415 ms
```

**Measured result.** In the last run, somebody stood in front of a door for 2.4 seconds. There is no deadlock: the report gets on well. And the lock was free 4,896 times.

## 2. Free, but not for you

Follow one free moment. The report calls `unlock`. The door was asleep, so the kernel has to wake it up. That takes microseconds. The report needs only nanoseconds to call `lock` again. When the door is awake, the lock is taken, and it goes back to sleep.

A thread that could go on, but is passed by others again and again, suffers from **starvation**. With a deadlock nobody gets on. With starvation the program is busy, and only **one** is waiting. The total number of jobs does not show it. You must ask for the longest wait of a single thread.

`pthread_mutex_lock` promises only that one thread at a time gets the lock. It does not say which one is next. That is good for speed: a thread that is awake can go on at once.

## 3. Why did it help the wrong one?

When many want a lock, or one holds it nearly always, that is the **contention** of Chapter 21. Here the report has the lock for about 98 percent of the time. So ask in this order:

1. **Can it be held for a shorter time?** The report could copy 1,000 visits under the lock and do its calculation without it. This is nearly always the best repair.
2. **Can they stop sharing?** Own totals for each thread, as in Chapter 21, or two locks for two things that do not belong together.
3. **If they must share: who shall be next?** At the baker's you take a number, and the numbers are served in order. A lock can do the same, and nobody can pass by.

With such numbers, the same two threads gave this:

```text
report 4751 times, door 2385 times, longest wait of the door 11 ms
report 4804 times, door 2405 times, longest wait of the door 1 ms
report 4806 times, door 2405 times, longest wait of the door 4 ms
```

**Measured result.** The door rests during one piece, asks during the next one, and gets in right after it. The report lost about 2 percent.

![Two time lines. Above, the report takes the lock again each time before the door has woken up. Below, with numbers, the door goes in as soon as the present piece has ended.](../figures/23-04-turns.svg "Above, the lock is free each time for a moment that is too short for a sleeper.")

## 4. Waiting that no lock shows

One kind of contention is invisible in the code. Four threads count, each one its own number, 50 million times. Only the distance of the numbers in memory is different:

| Threads | 8 bytes apart | 64 bytes apart |
| ---: | ---: | ---: |
| 1 | 0.013 s | 0.011 s |
| 2 | 0.046 s | 0.014 s |
| 4 | 0.121 s | 0.020 s |

**Measured result.** On the left, four threads need 0.121 / 0.020 = 6 times as long, for the same work.

Chapter 20 explained the reason: memory travels in cache lines of 64 bytes. To write into a line, a core needs it for itself alone. Four numbers of 8 bytes lie in one line. So the line travels from core to core, although no thread reads the numbers of the others. This is called **false sharing**.

The repair is distance: give each thread its own line, for example with `_Alignas(64)` at the beginning of each element. Or count in a local variable, and write it to the shared place once at the end.

## 5. Trade-offs and misconceptions

- **Fair is not free.** With strict order, the next one is often asleep, and everybody waits until it has woken up. If all threads take the lock only for a very short time, a fair lock can be many times slower. So some locks are unfair at first, and strict when somebody has waited too long. The mutex of Go does that after 1 ms.
- **"I give one kind of thread priority" often only turns the problem round.** Always ask the question for both sides: what if the others never stop coming?
- **Not every slow counter is false sharing.** One number that all threads change is true sharing. Distance does not help there.
- **Do not put 64 bytes around everything.** An array of small elements that only one thread uses would only become larger.

**Limit.** These numbers belong to this computer and this moment. Starvation depends on how the kernel chooses, how many cores are free, and how long each thread works. That one thread **can** be passed by without end, you find by thinking.

## 6. Knowledge Check

1. In section 1, the report now needs 0.1 ms per piece and rests 5 ms between two pieces. Do you expect starvation? Give a reason with the numbers.
2. Two programs do 10,000 jobs per second. In program A, the longest wait of a job is 3 ms, in program B it is 40 seconds. Which program has the better average? Can you say that from these facts? Which one number would you show on Ines's screen, and why?
3. `struct { long west; long east; } hall;` Two threads write, each one its own field. A third thread reads both once per second. Name what happens to the cache line. Then make a proposal, and say how many bytes the struct has after it.

## 7. Micro-exercise

Rank and defend. A lift in a tower stops at each floor where somebody has pressed the button. It always drives to the **nearest** button. On the floors 1 to 5 people press all the time. On floor 30, one person has pressed once.

Here are four new rules: (a) always drive to the button that was pressed first; (b) drive up to the last button, then down to the last button, and so on; (c) nearest button, but a button that is older than 60 seconds comes first; (d) floors above 20 always come first. For each rule, say whether somebody can wait for ever, and what the many people on the floors 1 to 5 notice. A good answer finds the rule that only moves the starvation to somebody else, gives an upper limit for the wait where there is one, and chooses a rule with one sentence for its price.

## 8. Feedback and correction

Send your ranking and answers with `READY`. The instructor will let new people come at the worst moments and ask you about the longest wait again. If you wrote "it is only a question of time until it gets in", say how much time, and which rule guarantees it.
