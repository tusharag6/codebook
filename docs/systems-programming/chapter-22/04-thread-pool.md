---
sidebar_label: "04 · Thread pool"
mdx:
  format: md
---

# Lesson 04 — Twelve bells that nobody heard

> **Chapter 22** · **Phase 1** · **Estimated time**: 20 min

## 1. An update takes one second

`bell` gets a new version, so Tomas stops it and starts it again. It takes one second, at a busy moment. The program had said "accepted" to 40 presses since the last quiet minute. The company that delivers the messages has received 28.

There is no error in any log. The other 12 people are standing at a door, and `bell` has already forgotten them.

## 2. Four workers for every job

First a look at what `bell` has become. One sender was too slow. A new thread for each press would work: start it, send, end it. But starting costs about 0.13 ms each time, as measured in Chapter 21, and worse, there is no limit. If 500 people press, there are 500 threads, 500 stacks, and 500 requests at once for the other company.

So `bell` starts **four** threads at the beginning and keeps them. They all take from the same bounded queue. Whoever is free takes the next entry:

```text
4 threads * 4 messages per second = 16 messages per second
```

This is called a **thread pool**. An entry in its queue is a **job**: a function and the pointer that this function gets. So the pool does not need to know anything about bells. You hand it `send_message` and one press, and it calls the function in one of its threads.

Each thread of the pool does the same all its life: take a job, do it, take the next one. Its loop has a beginning, but no end. And there the trouble of section 1 begins.

## 3. How do you end a loop that sleeps?

Tomas tried two ways. In both cases 40 jobs of 50 ms were accepted, and after 320 ms the program was told to stop.

**`main` returns.** Chapter 21: when `main` returns, all threads end, wherever they are. 24 jobs were done. Four more were in the middle, and nobody can say how far they came.

**A flag called `stop`.** Each thread looks at it before it takes the next job. Now the four begun jobs become complete: 28. But the other 12 stay in the queue, and the memory with the queue in it is given back.

A pool that has accepted a job has made a promise. So the end needs an order:

1. **Close the entrance.** From now on, nothing can be put into the queue. Whoever tries gets an honest "no".
2. **Work off the rest.** Closed does not mean empty. What is inside is still taken out.
3. **Tell the sleepers.** A thread that sleeps because the queue is empty would sleep for ever, because no job comes any more. All of them must wake up and see: closed **and** empty. This is the signal to leave the loop.
4. **Join every thread.** After that, and only after that, nobody uses the queue.
5. **Give the memory back.**

So taking from the queue can end in two ways: "here is a job", or "never again". An empty queue alone is no reason to leave. A closed queue alone is no reason either.

## 4. Three ways to stop

![Three rows from 0 to 500 ms, with the stop at 320 ms. When main returns, 24 jobs are done and 4 are cut in the middle. With a stop flag, 28 are done and 12 are lost. With close and finish, all 40 are done at 500 ms.](../figures/22-04-stop.svg "The orange jobs were accepted and never done.")

| Way | Done | Cut in the middle | Never begun | Time after the stop |
| --- | ---: | ---: | ---: | ---: |
| `main` returns | 24 | 4 | 12 | 0 ms |
| Flag `stop` | 28 | 0 | 12 | 30 ms |
| Close, finish, join | 40 | 0 | 0 | 180 ms |

**Measured results** for the jobs. The times are calculated: 40 jobs of 50 ms in 4 threads need 40 * 50 / 4 = 500 ms.

**One word decides step 3.** In a fourth test the queue was already empty, and all four threads were sleeping. The program closed the queue and called `pthread_cond_signal`:

```text
threads ended: 1 of 4
```

One woke up and went home. The other three are still sleeping, and `pthread_join` waits for them for ever. "It is over" is news for everybody, so it needs `pthread_cond_broadcast`.

## 5. Trade-offs and misconceptions

- **Finishing takes time, and time is limited.** Chapter 12 showed the usual way to stop a program: first a polite signal, and some seconds later the hard one. Kubernetes, a system that runs programs on many servers, waits 30 seconds by default. With room for 120 messages, 4 threads and 250 ms, the rest takes 120 * 0.25 / 4 = 7.5 seconds. That fits. With an unlimited queue nobody can say whether it fits.
- **Throwing the rest away can be right,** if somebody knows about it. A pool may hand back the jobs that it has not begun. What it must not do is forget them in silence.
- **"I end the threads from outside" does not work well.** A thread that is stopped in the middle may hold a lock, or half of a file. It should leave by itself, at a place where it holds nothing.
- **A job must not wait for its own pool.** If a job puts a new job into a full queue, it sleeps until a thread is free. If all threads do that, nobody is left to make space.

**Limit.** This order saves the jobs only if the program is asked to stop. If the power fails, the queue is gone with the memory. A promise that has to survive this must be on a disk before you say "accepted". Chapter 26 does that.

## 6. Knowledge Check

1. A pool has 3 threads and room for 60 jobs. Each job takes 400 ms. What is the longest time that a clean end can take, if the queue is full and each thread has just begun a job? Does it fit into 10 seconds? Name two things that you could change if it must be done within 5.
2. Tomas writes the loop of a thread like this: "take a job; if the queue is empty, leave". What happens on a quiet morning at 06:00, long before any stop? What happens at the first press after that?
3. Somebody changes the order: first give the memory back, then join. Describe one run in which this goes well, and one in which it does not. Which tool from Chapter 04 would show it?

## 7. Micro-exercise

A bakery closes at 18:00. It has three bakers, a shelf for order slips and a shop door. Here are six actions in a wrong order: *switch off the ovens; lock the shop door; the bakers go home; call "there will be no more orders" into the room where bakers rest; bake what is on the slips; count that three bakers have left*. Put them into the right order. Then, for each neighbouring pair, say what goes wrong if you exchange the two, or say that it does not matter. A good answer finds the pair whose order does not matter, says which action is the broadcast, and names one more case: at 18:00 there are slips for two hours, but the bus of the bakers leaves at 19:00. What do you do with the slips?

## 8. Feedback and correction

Send your answers with `READY`. The instructor will leave out one of the five steps and ask what somebody sees from outside: lost jobs, a program that never ends, or a crash. If you wrote that a thread leaves "when the queue is empty", add the missing half of the sentence.
