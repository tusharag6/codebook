---
sidebar_label: "05 · The wrong design"
mdx:
  format: md
---

# Lesson 05 — When one thread is the wrong choice

> **Chapter 25** · **Phase 1** · **Estimated time**: 20 min

## 1. Every first of the month

The relay has worked for weeks. Then somebody wants a report: how often was each door open last month? The events pass through the relay anyway, so Tomas adds a command that counts them. It takes 400 ms of pure calculation. He tests it, and it is fine.

On the first of the month at 8:00, ten offices ask for their report. For four seconds, no door in Hall 4 reacts. The relay is not down, no connection is lost, and no store is full.

## 2. While it calculates, nobody sleeps in the right place

Go back to the loop of Lesson 03. The program returns to `epoll_wait` only when it has served everybody on the array. All your care went into calls that **sleep**. But 400 ms of calculation keep the loop away just as well. It does not matter why the thread does not come back.

```text
10 reports × 400 ms = 4,000 ms
```

For four seconds the kernel collects reports about doors that are ready, and nobody asks for them. This is called **blocking the event loop**.

Now compare it with a thread pool. Two servers answer a short question, which needs almost no work. The first one has one thread with a loop. The second one has 4 threads, and each serves one client until it hangs up. These are measured results:

| What else is going on | One loop | Pool of 4 threads |
| --- | ---: | ---: |
| nothing | 0.1 ms | 0.1 ms |
| one client has asked for 400 ms of calculation, 40 ms ago | 359.8 ms | 0.1 ms |
| four clients are connected and silent | 0.1 ms | no answer within 2 seconds |

Each design has a row in which it fails. The loop is bad at **work**, and the pool is bad at **waiting**.

![Two rows over 450 milliseconds. In the row of the loop, a calculation of 400 ms blocks everything, and a short question that arrives after 40 ms is answered at the end. In the row of the pool, thread 1 calculates and thread 2 answers the question at once.](../figures/25-05-busy.svg "The same two requests. In the upper row the short question stands behind the long one.")

## 3. How much is too much?

Let us say that passing on one message takes 20 millionths of a second. Then a loop can do 1,000,000 / 20 = 50,000 of them per second. A calculation of 400 ms takes the place of 400,000 / 20 = 20,000 messages. This is a **theoretical estimate**, but it gives you the right feeling.

So set a limit for one turn. Ask how long a person in front of a door may wait. If the answer is 100 ms, and several long turns can meet, then one turn should not take more than a few milliseconds.

Sources of long turns that people miss:

- **Reading a file.** Lesson 02 said that `O_NONBLOCK` does nothing there. If the page is not in memory, your thread waits for the disk.
- **`getaddrinfo`.** It asks another computer for an address, and it waits for the answer.
- **Something that grows.** Sorting 100 entries is quick. In two years there are 100,000.
- **Input from a stranger.** A pattern for a text search can take seconds with the wrong text. You have built a matcher in Chapter 08.

## 4. Three ways to combine them

**Cut the work.** Count the events of one day, go back to `epoll_wait` with a time limit of 0, then count the next day. The report takes a little longer, and nobody notices it. This needs work that can be cut.

**Give it away.** The loop puts the job into the queue of a thread pool (Chapter 22) and goes on. How does it learn that the result is ready, while it sleeps in `epoll_wait`? A thread writes one byte into a pipe, and the other end of the pipe is on the list. Node.js does something similar for files and for some calculations.

**Take several loops.** One loop uses one core. With 8 cores you can run 8 of them, each with its own connections. The web server nginx is built like this, with several processes. If one of them calculates for 400 ms, only its own clients wait.

nginx later got a thread pool as well, because reading from slow disks stopped its loops. In a test by its authors with such disks, it was about nine times faster with the pool. They also say that it gains nothing if the files fit into memory.

## 5. Trade-offs and misconceptions

- **"Large companies use event loops, so we need one."** For 50 connections and a database behind each request, a thread per connection is simpler.
- **A loop needs no locks.** Only one thread touches the data. After three Chapters about races you know what this is worth. With the second loop, this gift is gone.
- **One fault ends everything.** A crash in one connection takes all the others with it. With one process per client, only one goes.
- **The average hides it.** 10 reports per month do not show in the average answer time. Look at the longest ones. Measure how long each turn of the loop took, and write down the ones above your limit.
- **"The pool is safe from this."** It has the same trouble one step later. Four reports at once, and all 4 threads calculate. The fifth client waits.

**Limit.** The table is about 1 calculation, 4 silent clients and 12 processor cores, on one computer. With other numbers you get other times. What stays is the question behind it: what do my clients do most of the time, wait or calculate?

## 6. Knowledge Check

1. A server has one loop. Every request takes 0.5 ms of calculation. How many requests per second can it serve at most? 1,500 requests per second arrive, and in addition one report of 300 ms. How many requests arrive during the report? How long does the loop then need to catch up?
2. Choose between one loop, a thread per client and a pool, and give the number that decides: (a) a chat with 20,000 people who write once per minute, (b) a service that makes pictures smaller, with 200 ms of calculation each and 30 users, (c) a tool in the office with 12 users that asks a database.
3. The loop gives a report of 400 ms to a pool. The client hangs up after 100 ms, and the loop releases the notes about this client. What can happen after 400 ms? Name what the loop and the pool must agree on.

## 7. Micro-exercise

Block a loop that you know. Save this as `loop.mjs` and start it with `node loop.mjs`, on Windows or wherever you have Node.js:

```js
let last = performance.now();
setInterval(() => {
  const now = performance.now();
  if (now - last > 30) console.log(`late by ${Math.round(now - last - 10)} ms`);
  last = now;
}, 10);
setTimeout(() => {
  let sum = 0;
  for (let i = 0; i < 1e9; i++) sum += i;
  console.log("sum", sum);
}, 1000);
```

Predict the output first. Then change the calculation so that it gives the loop a turn after every 10 million steps, with `setImmediate`. A good answer shows both outputs and the time for the whole sum in both versions, and it names the longest turn that is left.

## 8. Feedback and correction

Send both outputs and the answers with `READY`. The instructor will change one number in your choice from question 2, and you say whether your design survives it. If you wrote that the loop was overloaded on the first of the month, calculate how busy it was on average during that day.
