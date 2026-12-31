---
sidebar_label: "01 · Hand slow work to a queue"
mdx:
  format: md
---

# Lesson 01 — Why does the buyer wait for the label printer?

> **Chapter 17** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

After payment, the order handler asks an outside courier to create a shipping label. Normally that takes 0.5 s. Today the courier needs 9 s. Buyers stare at a spinner, some press Buy again, and handlers that could take new orders sit waiting. The orders themselves were saved in 40 ms.

A **handler** is the function on the server that deals with one request. While it waits for the courier it cannot finish, and the buyer's browser is waiting for it. `ms` means milliseconds, so 40 ms is one twenty-fifth of a second.

## 2. Why hand the work to someone else?

The buyer needs to know that the order exists. The buyer does not need the label in the same second. Keeping both in one request ties the order page to the slowest and least reliable part.

A **message queue** is a service that stores small records until some process, a running program, takes them. One stored record is a **message**. The process that sends it is the **producer**. The process that takes it and does the work is the **consumer**, often called a **worker**. The service that runs the queue is the **broker**. RabbitMQ, the product you will run in this Chapter, is a broker.

Picture the rail of order slips in a restaurant kitchen. The waiter clips a slip to the rail and goes back to the tables. A cook takes a slip when free. The waiter is the producer, the slip is the message, the rail is the queue and the cook is the consumer.

Here is one message for the label job, written as JSON, a plain text format of names and values:

```json
{ "orderId": "order-101", "address": "12 Mill Lane" }
```

The message carries only what the worker needs to do the job later: which order, and where the parcel goes. It is written to be read by another program, possibly minutes after the request that created it has ended.

Work that runs after the reply is **asynchronous**. The buyer gets an answer before the label exists.

The opposite is **synchronous** work: the caller waits until it is finished. The label call in the incident was synchronous, so the courier's 9 s became the buyer's 9 s.

## 3. What changes in the request?

![The buyer calls the handler. The handler saves the order in 40 milliseconds, stores a message in the queue in 5 milliseconds and replies. Later a worker takes the message and calls the courier, which needs 500 to 9,000 milliseconds.](../figures/17-01-handoff.svg "The buyer waits for the save and the 5 ms handoff. The slow courier call runs later, where nobody is looking at a spinner.")

Three things are now separate. The producer and the worker may run at different speeds. They may be deployed (updated to a new version) or restarted at different times. A worker may be down for ten minutes while orders continue, provided the queue has room.

For example, you can deploy a new label worker at lunch time. Orders keep arriving and their messages wait in the queue. When the new worker starts, it takes the waiting messages one by one. Without the queue, every order placed during those minutes would have failed or hung.

The reply must tell the truth. "Order received, label pending" is true. "Your label is ready" is not. The page needs a way to show the later result, such as a status the buyer can refresh.

For example, the handler saves the order with a label status of `pending`. When the worker has made the label, it changes that status to `ready`. The page reads the status and shows what is true at that moment.

There is one more handoff to protect. The handler should reply only after the broker says it stored the message. Sending bytes is not the same as knowing they arrived. RabbitMQ calls that reply a **publisher confirm**. It is also sent for a message that matched no queue at all, so the sender must make sure that the queue exists and receives the message. RabbitMQ's `mandatory` setting hands an unroutable message back to the sender. Even with confirms and `mandatory`, a crash between saving the order and storing the message leaves an order with no label job. Chapter 22 closes that gap. For now, name it as a known risk.

**Publishing** means sending a message to the broker. A publisher confirm says that the broker has finished handling what you sent. For a message that reached a queue, the broker has now taken responsibility for it. It says nothing about whether any worker has taken it or made a label.

## 4. How long is the line?

A message waiting in the queue is part of the **backlog**. Whether a backlog is a problem depends on rates.

**Theoretical estimate**, with synthetic numbers. A sale sends 12 label jobs/s for 10 minutes. Four workers each handle one job at a time, and a job takes 0.5 s. Together they finish 4 ÷ 0.5 = 8 jobs/s.

A **rate** is a count per unit of time. `jobs/s` means jobs each second. One worker finishes `1 ÷ 0.5 = 2` jobs/s, so four finish 8. While jobs arrive faster than they are finished, the difference piles up. When they arrive more slowly, the workers have spare capacity, and only that spare capacity eats into the pile.

| Moment | Calculation | Result |
| --- | --- | --- |
| Growth during the sale | 12 − 8 jobs/s | +4 jobs/s |
| Backlog after 600 s | 4 jobs/s × 600 s | 2,400 jobs |
| Wait for the last job sent | 2,400 jobs ÷ 8 jobs/s | 300 s |
| Drain rate, when arrivals fall to 2 jobs/s | 8 − 2 jobs/s | 6 jobs/s |
| Time until the line is empty | 2,400 jobs ÷ 6 jobs/s | 400 s |

Every buyer still got a fast reply. The last one waits five minutes for a label. The queue did not make label work faster. It moved the wait to a place where nobody is staring at a spinner, and it carried the extra work into the quiet period afterwards.

![The backlog grows by 4 jobs per second for 600 seconds, reaches 2,400, then shrinks by 6 per second and is empty at 1,000 seconds.](../figures/17-01-backlog.svg "Theoretical estimate. The sale ends at the peak. The line takes another 400 s to disappear.")

The estimate assumes steady rates, equal job times and workers that never fail. A real courier slows down under load, so the drain usually takes longer than this.

## 5. Trade-offs and misconceptions

- **"A queue adds capacity."** It adds waiting room. If arrivals stay above 8 jobs/s all day, the line grows all day.
- **"Everything should be asynchronous."** The buyer must know at once whether a payment was declined. Work whose result decides the reply belongs in the request, or the page must be designed around a pending state.
- **"The broker is just plumbing."** It is a new dependency with its own memory, disk and failures. If a label took 5 ms and never failed, calling the code directly would be the better choice.
- A table in the database that workers poll (ask again and again) is a reasonable simple queue at low volume. Move to a broker when polling load, delay or missing features force it.
- Watch the **age of the oldest message** as well as the count. A new job that joins a backlog of 2,400 can expect to wait 300 s here. With 80 jobs/s of workers it would mean 30 s.

The **age of the oldest message** is how long the message at the front of the line has been waiting since it was sent. It is measured in time, which is what a buyer feels. A count of messages says nothing about time until you also know how fast they are being finished. It is not the same as the wait ahead of a new job: at the end of this sale the oldest waiting message was sent at 400 s, so it is about 200 s old, while a job sent now will wait 300 s.

## 6. Knowledge Check

1. In the worked example the courier slows down, and each job now takes 1 s. The sale is otherwise the same. How big is the backlog after 10 minutes, and how long does the last job sent wait if the job time stays at 1 s?
2. A teammate wants to put the check "is this item still in stock?" behind the queue as well. What would the buyer's page have to say, and what could go wrong a minute later?
3. The handler saves the order, sends the message and replies without waiting for the publisher confirm. Describe one failure in which the buyer sees success and no label is ever made.

## 7. Micro-exercise

Keep the sale at 12 jobs/s and each job at 0.5 s, on paper. Try five workers, then six. For each, write the backlog after 600 s and the time to drain it while 2 new jobs/s arrive. Then say which number of workers you would pay for, and why.

## 8. Feedback and correction

Send your answers, units and worker choice with `READY`. The instructor will check that growth and drain use a difference of two rates, that the waiting time uses the finishing rate, and that your reply to the buyer promises only what is already true.
