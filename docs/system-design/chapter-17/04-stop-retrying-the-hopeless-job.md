---
sidebar_label: "04 · Stop retrying the hopeless job"
mdx:
  format: md
---

# Lesson 04 — One bad job, four hundred thousand attempts

> **Chapter 17** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

An import tool sent a label job with no address. The worker throws, the message returns to the queue, a worker takes it, it throws again. By morning that single message has been handled 400,000 times. The error log filled the disk, and good jobs waited behind it.

The worker **throws**, which means its code stops with an error before reaching the ack. A **log** is the file where a program writes what happened. Each failed attempt added lines to it.

## 2. Why not retry everything?

Retrying is a bet that the next attempt meets different conditions. Sort failures by whether that can be true.

| Failure | Would the same message work later? | Sensible action |
| --- | --- | --- |
| Courier timed out | often | try again, after a pause |
| Database is restarting | yes, soon | try again, after a pause |
| No address in the message | never | stop now |
| Bug in the worker | not until a new release | stop, keep the message |

The first two are **transient** failures. The last two are **permanent** as far as this worker is concerned. A message that fails every time, or crashes the worker that reads it, is a **poison message**.

A busy phone line is transient: ring again later and it may answer. A number that does not exist is permanent: ringing 400,000 times changes nothing.

You often cannot be sure which kind you have. An unknown error may be either. So every message needs a limit on attempts, even when you expect success.

Suppose the courier returns only "error 500", which means "something went wrong on our side". It may be gone a second later, or it may be caused by one address that always breaks their program. The worker cannot tell from one attempt. The limit lets it find out without trying for ever.

## 3. Where does a hopeless message go?

Deleting it loses an order's label with no trace. Keeping it in the line wastes work. The third choice is a **dead-letter queue**, or **DLQ**. It is a separate queue for messages that nobody will process automatically. A message that moves there is **dead-lettered**.

Three parts make this work.

1. **A count that survives crashes.** The queue counts deliveries, because a worker that crashes cannot update its own count. SQS calls the limit `maxReceiveCount`. RabbitMQ's replicated queue type, the **quorum queue**, has a delivery limit, 20 by default since version 4.0. Since version 4.3 only some kinds of return count toward it. A crashed consumer counts, and some ways of handing a message back do not, so check the table in the quorum queue documentation.
2. **A pause between attempts.** Without it, five attempts can be over in 50 ms, long before a restarting database is back. Growing pauses such as 1 s, 5 s, 25 s are called **backoff**. The message should be hidden during the pause, so that the worker is free for other jobs. Chapter 21 studies backoff in depth.
3. **A reason and an owner.** Keep the original message, the attempt count and why it stopped. Someone must be told and must decide what to do.

Sending a message from the DLQ back to normal processing is a **redrive**. Do it after the cause is fixed. The consumer must be idempotent, because an earlier attempt may have done part of the work.

A redrive is a normal delivery again. The message joins the line, a worker takes it and the usual rules apply, including the attempt limit. Redriving before the fix only moves the same messages back to the dead-letter queue and spends worker time on the way.

## 4. A limit in action

Limit of three deliveries. Pauses of 5 s, then 20 s. Each failed attempt takes 1 s. A good job, m2, arrives just behind the bad one, m1. There is one worker. This is a **theoretical example**.

| Time | m1, address missing in a way the worker does not recognize | m2, good |
| --- | --- | --- |
| 0 s | delivery 1 starts | waiting |
| 1 s | fails, hidden until 6 s | delivered |
| 2 s | hidden | done, acked |
| 6 s | delivery 2 starts | |
| 7 s | fails, hidden until 27 s | |
| 27 s | delivery 3 starts | |
| 28 s | fails, limit reached, moves to the DLQ | |

**Reading the times.** The first try ends at 1 s, so a 5 s pause hides m1 until 6 s. The second try ends at 7 s, so a 20 s pause hides it until 27 s. The third ends at 28 s. From start to parking is 28 s, of which the worker was busy with m1 for only 3.

m2 was delayed by 1 s, not by a night. m1 cost 3 s of worker time in total. If the worker had checked the address first, it could have dead-lettered m1 at delivery 1 and spent almost nothing. Validation is for failures you can name. The limit is for the ones you cannot.

![The bad message is tried at 0, 6 and 27 seconds, with pauses of 5 and 20 seconds between. After the third failure at 28 seconds it moves to the dead-letter queue. The good message runs from 1 to 2 seconds.](../figures/17-04-limit.svg "Theoretical example. Orange is worker time spent on the bad message, 3 s in total. During the dashed pauses the worker is free.")

One consequence is easy to miss. m2 finished before m1. A pause lets later messages overtake, so a DLQ and strict order do not combine well. If a refund must follow its order, moving the order aside while the refund proceeds is wrong.

## 5. Trade-offs and misconceptions

- **"The DLQ is error handling."** It is a parking area. Without an alert and an owner it is a slow way of deleting messages. Some DLQs do delete, after a retention period. That is the length of time a stored message is kept before it is removed automatically.
- **A big outage fills the DLQ with good messages.** If the courier is down for an hour and the limit is reached in 28 s, every job from that hour is parked. When most jobs fail for the same reason, pause the worker instead of using up attempts.
- **A crash counts as an attempt.** Five deployments in an hour can push a healthy long job over its limit. Leave room above the number of retries you want.
- **The alert arrives late.** By the time a message is parked, the buyer has already waited through every pause. Watch the failure rate and message age as well.
- Moving a message is itself a step that can fail. RabbitMQ's default transfer to the DLQ does not wait for a confirmation and can lose the message. Its quorum queues offer a safer mode at extra cost.

## 6. Knowledge Check

1. The courier returns "unknown postcode" for one job and "too many requests" for another. Classify each one and say what evidence would change your mind.
2. With the pauses and limit above, the database is unavailable for 40 s. What happens to a job first delivered at the start of that outage? Propose one change and name its cost.
3. An engineer fixes the import tool and redrives 300 parked messages at once at noon. What two things should they check first?

## 7. Micro-exercise

Choose a delivery limit and a list of pauses. A job must survive a courier outage of 10 minutes. A hopeless job may use at most 10 s of worker time, at 1 s per attempt. Write the exact second of each delivery to prove both.

## 8. Feedback and correction

Send your schedule and answers with `READY`. The instructor will add up the pauses and the attempt times separately, check that your limit counts deliveries and not retries, and ask who looks at the DLQ. Rework any plan in which a message can circulate for ever.
