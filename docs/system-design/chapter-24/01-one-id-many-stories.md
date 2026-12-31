---
sidebar_label: "01 · One ID many stories"
mdx:
  format: md
---

# Lesson 01 — One id ties the story together

> **Chapter 24** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A buyer sends a screenshot. "Something went wrong", at 14:03. The engineer on duty opens the logs of three services. In that minute the web app wrote 41 errors, orders wrote 12 and payments wrote 260. Nothing says which of the 313 lines belong to this buyer.

That is `41 + 12 + 260 = 313` lines in one minute, from many buyers at once. Each line is true, and without something in common they cannot be sorted into stories.

## 2. Why record more than errors?

A running system shows you nothing by itself. You see only what its code decided to record. If the useful fact was not recorded at 14:03, you cannot go back for it at 14:20.

It is like a till receipt. A shop can settle a disputed payment only if the record was printed at the time of the sale.

**Telemetry** is data a program sends out about its own work. **Observability** is how well you can answer new questions about a system from its telemetry, without shipping new code first. The test is practical. Could you explain this buyer's failure tonight, with what you already record?

## 3. Three kinds of record, one shared label

A **log** is a record of one event at one moment. A **metric** is a number collected over time, such as failed checkouts per minute. A **trace** follows one request through its steps. Each timed step is a **span**, as in Chapter 03.

Think of a parcel. A log entry is one stamp on it. A metric is the number of parcels handled each hour. A trace is the whole route of one parcel, with the time it spent at each stop. A span started as part of another span's work records which one. It is the **child**, and the other is its **parent**.

| Question | Best first look | What it cannot tell you |
| --- | --- | --- |
| Is it happening to many buyers? | Metric | Which buyers |
| Where did the time go in one request? | Trace | How common it is |
| What did the code see when it gave up? | Log | How the other services behaved |

A usual order of work goes down the table. A metric shows that failures rose. A trace of one failed request shows which step was slow. The log of that step shows what it saw.

The three are far more useful when they can be joined. A **correlation ID** is a value created once for a request and recorded by everything that works on it. PulseShop's first server creates it, writes it in every log line and sends it to the next service in a header, a named value beside the request body. The next service does the same.

```text
GET /stock/MUG
x-request-id: r-7c21
```

It works like the job number that a repair shop writes on the form, on the parts bag and on the bill.

If the first server receives an ID from outside, it must decide whether to keep it. A stranger wrote it. Check its length and characters before it enters your logs, as in Chapter 23.

A **structured log** writes each entry as named fields instead of a sentence, so a tool can filter on `requestId` without guessing where it sits in the text.

Compare these two lines, which report the same event. A program can filter the second one reliably.

```text
Checkout r-7c21 failed after provider timed out (2000 ms)
{"event":"checkout.failed","requestId":"r-7c21","waitedMs":2000}
```

**Assumptions and limits.** One service that forgets to pass the ID on breaks the chain for everything behind it. The ID says that records belong together. It proves nothing about who the caller is.

## 4. Follow r-7c21

**Theoretical example with synthetic data.** Filtering all logs of that minute by one ID leaves four lines.

```text
14:03:07.120 web      r-7c21 checkout.started
14:03:07.180 orders   r-7c21 stock.held        sku=MUG
14:03:09.190 payments r-7c21 provider.timeout  waitedMs=2000
14:03:09.195 web      r-7c21 checkout.failed   status=503
```

**Reading the lines.** Each has a time, the service that wrote it, the request ID, an event name and then details such as `sku=MUG`. A **SKU** is the shop's code for a product, and status 503 means that the service could not handle the request.

The trace for the same ID shows where the time went.

![Four spans. The checkout span in web takes 2,075 milliseconds. Inside it orders holds stock for 60 and payments charges for 2,005. Inside payments the provider call takes 2,000 and times out.](../figures/24-01-trace.svg "Theoretical example. Each bar lies inside the one that called it. The orange one is nearly as long as the whole request.")

Read it from the inside out. The provider call took 2,000 of the 2,005 ms in payments, so payments itself used 5 ms. The web app's own share is 2,075 − 60 − 2,005 = 10 ms. Making the web app faster would save almost nothing.

**The subtraction.** When child spans run one after another, a span's own time is its duration minus the time of its children. If children overlap, count the shared time only once. It tells you where the time was really spent, not merely where it passed.

Now look at what is still unknown. The log says that PulseShop stopped waiting after 2,000 ms. It does not say whether the provider charged the card. No line reports a release of the stock either, so it may still be held. The stock record settles that. A good trail shows you the next question, and it shows which record is missing.

A **release** of a hold means giving the reserved mug back so that another buyer can have it.

One buyer's story does not tell you how many others share it. That needs a metric, which is the next Lesson.

## 5. Trade-offs and misconceptions

- **"Log everything, sort it out later."** Every line costs money to send, store and search. Personal data in logs is also data you must protect and may have to delete. Record decisions and outcomes, not whole request bodies.
- **"The logs are in order, so I know what came first."** Different machines have slightly different clocks. A few milliseconds between two machines prove nothing. Spans in a trace record their parent, which gives a firmer order.
- **Traces are often sampled.** **Sampling** keeps only some traces, such as 1 in 100, to save money. The failed request you want may be gone. Some systems wait until a request ends and then prefer to keep slow and failed ones.
- **You do not have to invent the format.** The W3C, a web standards body, publishes a standard header called `traceparent`. OpenTelemetry is an open project with libraries that create and pass on such IDs. Task 1 uses a simpler header so that you can see every step.
- **A correlation ID is not an idempotency key.** If the buyer taps again, that is a new request and usually a new ID.

## 6. Knowledge Check

1. Orders calls a mail service without sending the header. Which questions about r-7c21 can you still answer, and which can you not?
2. A trace shows a 900 ms parent span whose two child spans take 200 ms and 300 ms, one after the other. What do you know about the other time, and what would you record next?
3. A script sends the same `x-request-id` on 50,000 requests. Predict what an engineer sees when filtering by it, and say whether a format check would have helped.
4. The failed-checkout metric is flat and one buyer insists that they failed. Give two explanations that are both consistent with the evidence.

## 7. Micro-exercise

Pick one action in an app you know, then write the four log lines you would want at 2 a.m. with their fields, and cross out every field that is personal data or that you could not justify.

## 8. Feedback and correction

Send your lines and answers with `READY`. The instructor will ask one new question about your action and check whether your four lines can answer it.
