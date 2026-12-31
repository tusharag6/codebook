---
sidebar_label: "02 · Acknowledge after the work"
mdx:
  format: md
---

# Lesson 02 — The worker took the job. Is it done?

> **Chapter 17** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A deployment restarts the label workers at 14:05. Seven orders from that minute never get a label. The queue is empty and no error was logged. Each of those jobs had been handed to a worker that was stopped before it called the courier.

A **deployment** installs a new version of the program. To do that, the running **processes**, the live copies of the program, are stopped and new ones are started. A stopped process loses everything it held only in memory.

## 2. Why must the worker report back?

The broker deleted each message the moment it handed it over. From then on the only copy was in the memory of a worker process. When the process died, the job died with it.

Trace one of the seven orders. At 14:05:00 the broker hands the message to a worker and removes its own copy. At 14:05:01 the deployment stops the worker. No program now holds the job: the queue shows zero messages, and no code ran far enough to log an error. That is why nothing looked wrong.

Two events look alike but are different. **Delivery** means the broker handed the message to a worker. **Processing** means the worker finished the business work, here creating a label. Only the worker knows about the second one, so it has to say so.

That report is an **acknowledgement**, or **ack**. It tells the broker "I am finished with this message, you may forget it". Where you put it in the code decides what a crash costs you:

```ts
queue.ack(job);          // Order 1: ack, then work
await makeLabel(job);

await makeLabel(job);    // Order 2: work, then ack
queue.ack(job);
```

`await` means "do not go on until this has finished". Imagine the process dying between the two lines. In order 1 the broker has already forgotten the job and no label exists. In order 2 the label exists and the broker still has the message, so it will offer it again. One order risks losing work, the other risks repeating it.

## 3. What happens between delivery and ack?

A delivered message without an ack is **in flight**. The broker keeps it but does not offer it to other workers. The missing piece is a rule for a worker that never reports back.

One common rule is a **visibility timeout**. It is a period, starting at delivery, during which the message stays hidden. If the ack arrives in time, the message is deleted. If not, the message becomes visible again and any worker can take it. Handing out the same message again is a **redelivery**.

Each delivery comes with its own **receipt**, a value the worker returns with its ack. The receipt names this delivery, not the message. That lets the queue tell a late report from an old delivery apart from a report on the current one.

It works like a cloakroom that hands out a new ticket every time a coat is checked in. An old ticket no longer matches anything, even though the coat is the same. In the traces below, `m1` is the message, while `r1` and `r2` are the receipts of its first and second delivery.

Products differ in how they notice a missing worker.

- **Amazon SQS**, a hosted queue service, uses a visibility timeout. It is 30 s unless you change it.
- **RabbitMQ** watches the network connection. When a worker's connection closes, its unacknowledged messages return to the queue. A worker that stays connected but never acks loses its messages much later, after 30 minutes by default, and the broker also stops serving that consumer. Since version 4.3 this time limit exists only for **quorum queues**, which keep copies on several servers. The lab of this Chapter uses that type.

RabbitMQ also has an automatic ack mode. It counts a message as done once it is written to the network. That mode caused the incident above.

## 4. A crash and a slow worker

One message, a visibility timeout of 30 s and a half-open period `[delivery, delivery + 30 s)`. This is a **theoretical example**.

**Half-open** means that the start moment belongs to the period and the end moment does not. A message delivered at 0 s is hidden at 29.999 s and can be taken again at exactly 30 s. The square and round brackets write that down.

| Time | Event | Queue's view |
| --- | --- | --- |
| 0 s | Worker A receives m1, receipt r1 | in flight until 30 s |
| 4 s | A crashes | still in flight, the queue cannot know |
| 30 s | Period ends, no ack | visible again |
| 31 s | Worker B receives m1, receipt r2 | in flight until 61 s |
| 36 s | B acks r2 | deleted |

Now suppose A had not crashed. It was only slow, and it finished at 33 s.

| Time | Event | Queue's view |
| --- | --- | --- |
| 31 s | B receives m1, receipt r2 | in flight until 61 s |
| 33 s | A finishes the label and acks r1 | r1 is out of date, refused |
| 36 s | B finishes the same label and acks r2 | deleted |

The queue behaved correctly both times. In the second run two labels were made. At 30 s the queue had no way to tell a dead worker from a slow one.

A worker that is still busy and a worker that is gone both send nothing. Some products let a busy worker ask for more time before the period ends. That narrows the problem but cannot remove it, because the request for more time can also be lost.

![The message is hidden from 0 to 30 seconds while worker A works. A needs 33 seconds. At 30 the message becomes visible and worker B takes it at 31. B finishes at 36. Both make a label.](../figures/17-02-slow-worker.svg "Theoretical example. A is still working when the hidden time ends, so the same job runs twice.")

## 5. Trade-offs and misconceptions

- **Ack first** gives **at-most-once** processing. A job runs once or is lost. That suits a metric nobody misses.
- **Ack last** gives **at-least-once** processing. A job is not lost to a worker crash, but it may run again. That suits labels, provided a repeat is harmless. The next Lesson makes it harmless. Both names are shorthand for the simple queue of this Lesson, in which the broker does not lose the message, the ack reaches it and an acked message never returns. Real services can differ: an SQS standard queue can occasionally deliver a message again even after it was deleted. A lost early ack can still cause a repeat, and a job that fails every time ends up set aside (Lesson 04), not processed.
- **"Exactly-once delivery fixes this."** A worker can finish the label and lose its network link before the ack arrives. The broker then sees the same silence as after a crash. Some products remove duplicates inside their own boundaries. None can undo a call your worker already made to an outside courier.
- A short timeout recovers quickly but repeats slow jobs. A long one avoids repeats but leaves a crashed job hidden for longer. Start above your slowest normal job, not your average. If a label call usually takes 0.5 s and the slowest normal one takes 9 s, a timeout set from the average hands healthy jobs to a second worker.
- An ack is not a rollback and not proof of quality. A worker that catches an error, ignores it and acks has told the broker the job is done. A **rollback** undoes database changes that were not yet saved. An ack undoes and checks nothing.
- None of this protects against losing the broker's own disk. That needs stored and copied messages.

## 6. Knowledge Check

1. In the crash trace, how long did the job wait because the visibility timeout was 30 s, compared with a queue that noticed the crash at 4 s? What would you lose by setting the timeout to 2 s?
2. In the second trace, suppose A's code sends its ack even when its attempt has failed, and this attempt did fail. Why would it be wrong for the queue to accept A's ack at 33 s and delete the message? Give a case in which that loses the job.
3. A worker acks last, but it runs `makeLabel(job)` without waiting for it to finish. Which of the two guarantees does it really have?

## 7. Micro-exercise

Draw a timeline for one message with a visibility timeout of 20 s. Worker A receives it at 5 s and stalls. Worker B receives it at the earliest possible moment. A sends its ack one second before B's period ends. Mark which receipt is current at each point, and how many labels may exist.

## 8. Feedback and correction

Send the timeline and your answers with `READY`. The instructor will check the first moment of redelivery, that a refused ack changes nothing, and that you separate what the queue knows from what really happened. Redo any row that assumes the queue can see inside a worker.
