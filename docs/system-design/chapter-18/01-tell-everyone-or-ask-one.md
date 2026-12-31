---
sidebar_label: "01 · Tell everyone or ask one"
mdx:
  format: md
---

# Lesson 01 — Who else needs to know about this order?

> **Chapter 18** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The order handler now calls four other parts after each payment: labels, receipts, stock and search. This is the shop before the queue from Chapter 17. Marketing asks for a fifth call, to a rewards service. The change takes two weeks, because the order team must learn the rewards API, handle its errors and release on its schedule. On launch day the rewards service is down and orders fail.

An **API** is the set of requests a service offers to other programs. To add the call, the order team has to learn that set, write code for it and release the order service again.

## 2. Why should the order code know so little?

The order handler knows something useful: "order 101 was paid". It should not need to know who cares. Every extra call adds a name, an address, an error path and another way for an order to fail.

An **error path** is the code that decides what to do when a call fails: try again, give up or undo something. With four calls the order team owns four of these decisions, for systems it does not run. It is also why the rewards outage reached the buyer: the order could not finish until a call with no bearing on payment succeeded.

Turn it around. The order code announces the fact once. Each interested part listens for itself. Adding rewards then changes the rewards service only.

Compare five phone calls with one announcement over a station loudspeaker. The person speaking does not need a list of who is listening, and a new listener needs no change on the speaker's side.

## 3. Three ways to pass something on

A **synchronous call** asks one known receiver and waits for the answer. Use it when the reply decides what you do next, such as "did the bank accept the card?".

A **queue**, from Chapter 17, hands each message to **one** worker of a group. It suits a job that must be done once, such as "make a label for order 101". If you start a second worker, the two share the jobs.

**Publish/subscribe**, or **pub/sub**, hands each message to **every** interested part. A sender **publishes** to a named **topic**, such as `orders.paid`. Each **subscriber** to that topic gets its own copy. Copying one message to many subscribers is called **fan-out**.

The **broker**, from Chapter 17, is still the service in the middle. It keeps the list of subscribers for each topic and makes the copies.

What you publish is usually an **event**, a statement about something that already happened:

```json
{ "type": "order.paid", "orderId": "order-101", "paidAt": "2026-03-02T10:15:00Z" }
```

Compare it with a **command**, a request that someone act:

```json
{ "type": "make-label", "orderId": "order-101" }
```

An event has no required receiver. It is fine if nobody listens. A command that nobody carries out is a failure. If the sender needs a certain thing to happen, it is sending a command, whatever the message is called.

Take the two examples. If no service subscribes to `order.paid`, the order is still paid and the event is still true. If the shop must make a label for every paid order, publishing the event does not by itself guarantee that. The duty needs an owner. If no worker ever takes `make-label`, a buyer waits for a parcel that will not be sent. Someone must own that message and notice when it is not done.

## 4. One order, both patterns

![The order code publishes to the topic orders.paid. The topic copies each event into three queues: labels, receipts and stock. Two label workers share the labels queue. Receipts and stock have one worker each.](../figures/18-01-fanout.svg "The topic copies: every line gets each event. A queue shares: the two label workers split one line between them.")

The topic copies each event into one line per subscriber. Inside a line, workers share the work. For three paid orders:

| Part | Copies received | Work done |
| --- | --- | --- |
| Labels, two workers | 3, for example 2 and 1 | 3 labels |
| Receipts, one worker | 3 | 3 emails |
| Stock counter | 3 | 3 updates |

**Reading the table.** The topic made nine copies from three events, one per event for each of the three lines. Adding the second label worker changed who does the label work, not how many labels were made.

**Theoretical estimate.** At 30 orders/s with three subscribers the broker takes in 30 events/s and hands out 90. Add rewards and it hands out 120. The order code still sends 30.

## 5. Trade-offs and misconceptions

- **"Events remove dependencies."** They remove the need to know who listens. The subscribers still depend on the event's meaning and fields. Lesson 04 covers that.
- **The flow becomes hard to see.** With calls, you can read the order code and list what happens next. With events, no single file shows it. Keep a list of topics, publishers and subscribers, and put the order's identifier on every event.
- **Nobody tells the publisher that a subscriber failed.** The order code sees a successful publish and no more. If the buyer must know the result, use a call or publish the result as another event.
- **An event with few fields causes calls back.** If `order.paid` holds only an identifier, each subscriber asks the order service for details. Twelve subscribers at 30 events/s would make 360 requests/s. A fuller event avoids that and copies data that can become old.
- With one receiver and no second in sight, a queue or a plain call is simpler. Introduce a topic when several independent parts need the same fact.

## 6. Knowledge Check

1. The rewards service must add points once per paid order and runs three identical workers. Draw what sits between the topic and the workers. What goes wrong if each worker subscribes separately?
2. For each case choose call, queue or topic and give the deciding reason: checking a discount code, resizing one uploaded photo, telling five teams that a price changed.
3. A teammate publishes `order.paid` and writes in the plan "the label service will now make a label within one minute". What has the team assumed that the event itself does not promise?

## 7. Micro-exercise

Take the event "a customer deleted their account". List four parts of PulseShop that would care. For each, write whether it may miss the event while it is switched off, and what would happen to the customer if it did.

## 8. Feedback and correction

Send your drawing, choices and list with `READY`. The instructor will check that you separate copies per subscriber from sharing among workers, that every must-happen action has an owner, and that you noticed which misses matter. Correct any arrow that sends one job to several workers.
