---
sidebar_label: "05 · Refuse before you drown"
mdx:
  format: md
---

# Lesson 05 — The queue is not full. That is the problem.

> **Chapter 17** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A courier slowdown lasts all Saturday. No request fails. On Sunday morning the label queue holds 1.3 million jobs, the broker is short of memory, and it has stopped reading from every producer, including the ones that send payment receipts. Workers are now making labels for orders that were cancelled ten hours ago.

## 2. Why is an endless line harmful?

A queue without a limit answers "yes" to every producer, whatever the workers can do. The overload is still there. It is only hidden, until it reappears as memory use, delay and useless work.

Think of a café that lets everyone join the line, even at closing time. Nobody is turned away at the door, yet the people at the back will never be served, and they learn that only after waiting.

**Backpressure** is a signal from a busy receiver that makes the sender slow down, stop or choose differently. The simplest form is a **bounded queue**. It has a maximum size and refuses new messages when full:

```ts
const result = queue.send(job);
if (!result.accepted) {
  // The producer must decide now, while it still can.
}
```

`queue.send` here is a simplified interface, like the one in the Tasks' style of code, not a real library. In RabbitMQ a queue can be set to **reject** new messages when full (the policy `overflow: reject-publish` or the queue argument `x-overflow`, next to a length limit), and a publisher that uses confirms then receives a negative confirm. A quorum queue does not enforce that limit exactly. It can go over it by the messages already on their way when it starts refusing.

The refusal arrives while someone can still act on it. A buyer can be told "labels are delayed today". Ten hours later, nobody can be told anything useful.

## 3. Where can the limit sit?

![A producer sends to a queue, the queue pushes to a worker and the worker calls the courier. Limit 1 stands before the queue, limit 2 between queue and worker, limit 3 before the courier. A refusal travels back to the producer.](../figures/17-05-three-limits.svg "Each number is a place where somebody may say “not now”. The refusal at 1 is the one the producer can still act on.")

1. **At the entrance.** A maximum number of stored messages. When it is reached, `send` is refused.
2. **Between the queue and a worker.** RabbitMQ pushes messages to workers. The **prefetch** limit is the largest number of unacknowledged messages one worker may hold. With a prefetch of 5, the sixth message stays in the queue until one of the five is acked. With no limit, the first worker to connect may receive the whole backlog into its memory, while others sit idle. RabbitMQ has two main queue types. A **classic** queue behaves like that. A **quorum** queue, which keeps copies on several servers, stops at 2,000 messages per worker even when you set no limit.
3. **In front of the dependency.** The worker calls the courier only as often as the courier can bear.

A **dependency** is something your program needs in order to do its job, here the courier. Suppose it can take 8 calls a second and each call lasts 0.5 s. Four workers already send 8 a second, so 100 workers finish no more, and they add 96 places from which to overload it.

A refusal has to lead somewhere. The producer has a few honest choices:

- **Wait** briefly and try again. This holds the producer's own resources, so it needs a limit too.
- **Refuse** its own caller with a clear message.
- **Shed** work, meaning drop the least valuable jobs on purpose, such as a "rate your purchase" email.
- **Keep it elsewhere**, for example an order row marked "label needed" that a slow sweep picks up.

What the buyer notices differs. Waiting shows as a slower page, refusing as a clear message, shedding as a missing extra email, and keeping it elsewhere as an accepted order whose label is still marked as needed. Choose for each kind of job.

## 4. How big should the limit be?

Work backwards from the longest wait that is still useful. **Theoretical estimate**, with synthetic numbers.

- A label is useful if it is made within 15 minutes, or 900 s.
- The workers finish 8 jobs/s in normal conditions.
- 8 jobs/s × 900 s = **7,200 jobs**.

The rule behind it is `waiting time = jobs ahead ÷ jobs finished each second`. Turned around, it gives the longest useful line: `jobs finished each second × longest useful wait`.

A line longer than 7,200 means that a new job will miss its purpose. Now check a bad day. The courier slows down and the workers finish only 2 jobs/s.

| Limit | Wait for the last accepted job at 2 jobs/s |
| --- | --- |
| 7,200 jobs | 3,600 s, one hour |
| 1,800 jobs | 900 s, still useful |
| none | grows until something breaks |

The same limit gives a different wait when the workers slow down. A count is a stand-in for time. That is why the age of the oldest message is the better alarm, and why some systems refuse on age instead of count.

Here is the difference. A queue holds 1,800 jobs. At 8 jobs/s the newest one waits 225 s, and at 2 jobs/s it waits 900 s. The count on the screen is the same in both cases.

Check the memory too. A **KB** is about a thousand bytes, a **MB** about a million and a **GB** about a thousand million. 7,200 messages of 2 KB each hold about 14 MB of message bodies. That is small. If one message were a 5 MB image, the same count would be 36 GB. Store large data elsewhere and put only its address in the message.

## 5. Trade-offs and misconceptions

- **"Never lose a message" and "never refuse a message" cannot both hold** with finite space. Choose which one gives way, before the busy day.
- **A longer queue rarely fixes a slow worker.** If arrivals exceed the finishing rate for hours, any limit fills. Add workers only if the thing they call can take more. Extra workers in front of a struggling courier make it worse.
- **A full queue counts more than waiting messages.** Work in flight and work waiting for a retry is still unfinished and still takes space. Decide whether your limit includes them. In RabbitMQ the length limit never counts messages that a worker holds. A quorum queue also counts messages that wait for a delayed retry. A classic queue counts only those ready for delivery.
- **Dropping the oldest is a choice as well.** RabbitMQ does exactly that by default when a queue reaches its length limit. That is right for a live temperature and wrong for orders.
- **After a long backlog, newest first may serve more people.** Jobs already too late can go to a separate line. That breaks order, so use it only where order does not matter.
- A small prefetch shares work evenly but adds a trip to the broker per message. A large one keeps workers busy but moves the hidden line into their memory.

## 6. Knowledge Check

1. Password-reset emails are useful for 120 s. Workers send 25 per second. Which limit follows, and what should the web page do when the queue refuses?
2. Two workers read one classic queue and have no prefetch limit. 5,000 jobs are waiting when worker A connects, one second before worker B. What may B see, and what happens to the jobs if A crashes?
3. A manager proposes a limit of 5 million "so that we never refuse an order". Workers finish 8 jobs/s. Turn that limit into a waiting time and answer the manager in two sentences.

## 7. Micro-exercise

List three kinds of PulseShop jobs, for example receipts, labels and review reminders. For each, write its useful lifetime, a queue limit at 8 jobs/s, and what the producer does when it is refused. Then choose the one you would shed first.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will check that every limit comes from a useful lifetime, that a refusal always has a next step, and that in-flight work is counted. Rework any row that ends with "just wait". Then you can attempt the Tasks.
