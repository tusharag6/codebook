---
mdx:
  format: md
---

# Lesson 02 — The worker took the job. Is it done?

> **Chapter 17** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

A deployment restarts the label workers at 14:05. Seven orders from that minute never get a label. The queue is empty and no error was logged. Each of those jobs had been handed to a worker that was stopped before it called the courier.

## 2. Why must the worker report back?

The broker deleted each message the moment it handed it over. From then on the only copy was in the memory of a worker process. When the process died, the job died with it.

Two events look alike but are different. **Delivery** means the broker handed the message to a worker. **Processing** means the worker finished the business work, here creating a label. Only the worker knows about the second one, so it has to say so.

That report is an **acknowledgement**, or **ack**. It tells the broker "I am finished with this message, you may forget it". Where you put it in the code decides what a crash costs you:

```ts
queue.ack(job);          // Order 1: ack, then work
await makeLabel(job);

await makeLabel(job);    // Order 2: work, then ack
queue.ack(job);
```

## 3. What happens between delivery and ack?

A delivered message without an ack is **in flight**. The broker keeps it but does not offer it to other workers. The missing piece is a rule for a worker that never reports back.

One common rule is a **visibility timeout**. It is a period, starting at delivery, during which the message stays hidden. If the ack arrives in time, the message is deleted. If not, the message becomes visible again and any worker can take it. Handing out the same message again is a **redelivery**.

Each delivery comes with its own **receipt**, a value the worker returns with its ack. The receipt names this delivery, not the message. That lets the queue tell a late report from an old delivery apart from a report on the current one.

Products differ in how they notice a missing worker.

- **Amazon SQS**, a hosted queue service, uses a visibility timeout. It is 30 s unless you change it.
- **RabbitMQ** watches the network connection. When a worker's connection closes, its unacknowledged messages return to the queue. A worker that stays connected but never acks loses its messages much later, after 30 minutes by default. Since version 4.3 this time limit exists only for **quorum queues**, which keep copies on several servers. The lab of this Chapter uses that type.

RabbitMQ also has an automatic ack mode. It counts a message as done once it is written to the network. That mode caused the incident above.

## 4. A crash and a slow worker

One message, a visibility timeout of 30 s and a half-open period `[delivery, delivery + 30 s)`. This is a **theoretical example**.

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

![The message is hidden from 0 to 30 seconds while worker A works. A needs 33 seconds. At 30 the message becomes visible and worker B takes it at 31. B finishes at 36. Both make a label.](../figures/17-02-slow-worker.svg "Theoretical example. A is still working when the hidden time ends, so the same job runs twice.")

## 5. Trade-offs and misconceptions

- **Ack first** gives **at-most-once** processing. A job runs once or is lost. That suits a metric nobody misses.
- **Ack last** gives **at-least-once** processing. A job is not lost to a worker crash, but it may run again. That suits labels, provided a repeat is harmless. The next Lesson makes it harmless.
- **"Exactly-once delivery fixes this."** A worker can finish the label and lose its network link before the ack arrives. The broker then sees the same silence as after a crash. Some products remove duplicates inside their own boundaries. None can undo a call your worker already made to an outside courier.
- A short timeout recovers quickly but repeats slow jobs. A long one avoids repeats but leaves a crashed job hidden for longer. Start above your slowest normal job, not your average.
- An ack is not a rollback and not proof of quality. A worker that catches an error, ignores it and acks has told the broker the job is done.
- None of this protects against losing the broker's own disk. That needs stored and copied messages.

## 6. Knowledge Check

1. In the crash trace, how long did the job wait because the visibility timeout was 30 s, compared with a queue that noticed the crash at 4 s? What would you lose by setting the timeout to 2 s?
2. In the second trace, why would it be wrong for the queue to accept A's ack at 33 s and delete the message? Give a case in which that loses the job.
3. A worker acks last, but it runs `makeLabel(job)` without waiting for it to finish. Which of the two guarantees does it really have?

## 7. Micro-exercise

Draw a timeline for one message with a visibility timeout of 20 s. Worker A receives it at 5 s and stalls. Worker B receives it at the earliest possible moment. A sends its ack one second before B's period ends. Mark which receipt is current at each point, and how many labels may exist.

## 8. Feedback and correction

Send the timeline and your answers with `READY`. The instructor will check the first moment of redelivery, that a refused ack changes nothing, and that you separate what the queue knows from what really happened. Redo any row that assumes the queue can see inside a worker.
