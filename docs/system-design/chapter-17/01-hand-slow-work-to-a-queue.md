---
mdx:
  format: md
---

# Lesson 01 — Why does the buyer wait for the label printer?

> **Chapter 17** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

After payment, the order handler asks an outside courier to create a shipping label. Normally that takes 0.5 s. Today the courier needs 9 s. Buyers stare at a spinner, some press Buy again, and handlers that could take new orders sit waiting. The orders themselves were saved in 40 ms.

## 2. Why hand the work to someone else?

The buyer needs to know that the order exists. The buyer does not need the label in the same second. Keeping both in one request ties the order page to the slowest and least reliable part.

A **message queue** is a service that stores small records until some process takes them. One stored record is a **message**. The process that sends it is the **producer**. The process that takes it and does the work is the **consumer**, often called a **worker**. The service that runs the queue is the **broker**. RabbitMQ, the product you will run in this Chapter, is a broker.

Here is one message for the label job:

```json
{ "orderId": "order-101", "address": "12 Mill Lane" }
```

Work that runs after the reply is **asynchronous**. The buyer gets an answer before the label exists.

## 3. What changes in the request?

![The buyer calls the handler. The handler saves the order in 40 milliseconds, stores a message in the queue in 5 milliseconds and replies. Later a worker takes the message and calls the courier, which needs 500 to 9,000 milliseconds.](../figures/17-01-handoff.svg "The buyer waits for the save and the 5 ms handoff. The slow courier call runs later, where nobody is looking at a spinner.")

Three things are now separate. The producer and the worker may run at different speeds. They may be deployed or restarted at different times. A worker may be down for ten minutes while orders continue, provided the queue has room.

The reply must tell the truth. "Order received, label pending" is true. "Your label is ready" is not. The page needs a way to show the later result, such as a status the buyer can refresh.

There is one more handoff to protect. The handler should reply only after the broker says it stored the message. Sending bytes is not the same as knowing they arrived. RabbitMQ calls that reply a **publisher confirm**. Even with it, a crash between saving the order and storing the message leaves an order with no label job. Chapter 22 closes that gap. For now, name it as a known risk.

## 4. How long is the line?

A message waiting in the queue is part of the **backlog**. Whether a backlog is a problem depends on rates.

**Theoretical estimate**, with synthetic numbers. A sale sends 12 label jobs/s for 10 minutes. Four workers each handle one job at a time, and a job takes 0.5 s. Together they finish 4 ÷ 0.5 = 8 jobs/s.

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
- A table in the database that workers poll is a reasonable simple queue at low volume. Move to a broker when polling load, delay or missing features force it.
- Watch the **age of the oldest message** as well as the count. A backlog of 2,400 means 300 s here. With 80 jobs/s of workers it would mean 30 s.

## 6. Knowledge Check

1. In the worked example the courier slows down, and each job now takes 1 s. The sale is otherwise the same. How big is the backlog after 10 minutes, and how long does the last job sent wait if the job time stays at 1 s?
2. A teammate wants to put the check "is this item still in stock?" behind the queue as well. What would the buyer's page have to say, and what could go wrong a minute later?
3. The handler saves the order, sends the message and replies without waiting for the publisher confirm. Describe one failure in which the buyer sees success and no label is ever made.

## 7. Micro-exercise

Keep the sale at 12 jobs/s and each job at 0.5 s, on paper. Try five workers, then six. For each, write the backlog after 600 s and the time to drain it while 2 new jobs/s arrive. Then say which number of workers you would pay for, and why.

## 8. Feedback and correction

Send your answers, units and worker choice with `READY`. The instructor will check that growth and drain use a difference of two rates, that the waiting time uses the finishing rate, and that your reply to the buyer promises only what is already true.
