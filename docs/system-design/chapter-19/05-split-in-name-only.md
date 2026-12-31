---
sidebar_label: "05 · Split in name only"
mdx:
  format: md
---

# Lesson 05 — Four services that can only move together

> **Chapter 19** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The fix for Friday's outage is ready in the stock service. It cannot be released. It needs a new column. The orders service writes to the same table, the labels service reads it, and checkout uses a shared library that must have the same version everywhere. All four services are released together at midnight. Before the split, that was one release.

A **library** is code that several programs include. A **pipeline** is the automatic chain of steps that tests and releases one of them.

## 2. Why is this worse than one application?

The team paid for a network, four pipelines and four sets of alerts. In return it wanted teams that move alone and failures that stay small. It got neither.

A **distributed monolith** is a system that is split into services but still behaves as one unit. It has the costs of both designs. It rarely comes from one bad decision. It grows when a boundary is drawn along the wrong line and each new need is met with one more call or one more shared table.

## 3. What makes two services one?

Two parts are **coupled** when a change or a failure in one forces something in the other. Some coupling is normal, or the parts would not form a system. The question is how much, and of which kind.

Two people tied together at the ankle can still be called two people, but neither can walk off alone. The signs below are ways of finding the rope.

| Sign | A question you can answer with data |
| --- | --- |
| Releases go together | Of the last 20 releases that touched either of two services, how many had to include both? |
| Shared tables | How many services write to each table? |
| Long chains of waiting calls | How many services must answer before the buyer does? |
| Failures go together | When one service stops, which others still do useful work? |
| Shared code that must match | Can two services run different versions of the common library? |

One bad answer is no disaster. Several together, for the same pair of services, tell you that the line between them is in the wrong place.

Apply the questions to PulseShop. Releases: checkout, orders, stock and labels go out together at midnight. Tables: orders and stock both write one, and labels reads it. Waiting calls: checkout, orders, stock and suppliers must all answer before the buyer does. Failures: a slow supplier stopped checkout. Shared code: one library that must match. Five signs out of five point the same way.

A good line follows the business, not the technology. "Everything about orders" is a candidate. "All database code" is not, because every feature would cross it. Two rules help:

1. **Data that must change in one transaction belongs on one side.** Across services there is no shared transaction.
2. **Each table has one owner.** Others ask the owner, or keep their own copy from its events.

## 4. Redrawing Friday's chain

Look at what the last 20 releases show. These numbers are synthetic.

| Pair | Released together | Shared tables | Must agree at once? |
| --- | --- | --- | --- |
| orders and stock | 17 of 20 | `orders`, `reservations` | yes, an order needs its reservation |
| orders and labels | 12 of 20 | labels reads `orders` | no, a label may follow later |
| stock and suppliers | 2 of 20 | none | no |

**Reading the table.** `17 of 20` means that 17 of the last 20 releases that touched either service had to include both. The last column asks whether the two facts must be saved together, in one transaction, or whether one may follow a little later.

The three pairs need three different answers.

![Before, the buyer waits for checkout, orders, stock and suppliers in a chain, and labels reads the orders table. After, the buyer waits only for checkout and for orders with reservations inside. An event order.placed goes to labels, which keeps its own copy, and to suppliers.](../figures/19-05-redraw.svg "Orange is what the buyer waits for. Four boxes became two, and labels no longer reaches into a table it does not own.")

- **Orders and stock are joined.** An order and its reservation must succeed or fail together, and the teams release together anyway. The network between them brought nothing.
- **Labels keeps its own copy.** The event carries the address and the items. Labels no longer reads a foreign table, so orders can change its columns. The cost of this design is that the copy may be a few seconds old.
- **Suppliers listens.** The buyer no longer waits for it.

Counting checkout, five services became four, and the buyer waits for two of them instead of four. The number of services went down and the independence went up.

Now test the new line with a change that is likely. "Gift orders need a second address on the label." Orders adds an optional field to the event, and labels learns to read it. These are two releases, on two different days, in either order that Chapter 18 allows. Buyers are offered gift orders only after both are out, because an old label worker would ignore the second address. That is the independence the team wanted.

## 5. Trade-offs and misconceptions

- **"Smaller services are better services."** Size is not the goal. A service that cannot do anything useful alone is too small.
- **Joining services is not a defeat.** It removes a network, a contract and a release. Companies have done it and written about it, as the reading list shows.
- **"We have separate databases, so we are independent."** Not if every request still waits for five services.
- **"We send events, so we are not coupled."** Events remove the waiting. Readers still depend on the fields and their meaning.
- **A copy needs a repair plan.** An event can be late, repeated or lost. Labels must be able to load the orders it missed.
- **Some shared code is fine.** A library for dates may differ between services. A library with the order rules may not, and that tells you where the rules should live.
- Some work will always cross the line. If one change in ten needs two teams, that is normal. If it is nine in ten, move the line.

## 6. Knowledge Check

1. In the last month, 15 of 20 releases changed catalog and search together, but search only reads catalog data and may be a minute behind. Would you join them, use events or change nothing? Which fact decides it?
2. A teammate joins orders and labels too, "because they were released together 12 times". Use the table to argue for or against.
3. After the redraw, labels loses its connection to the broker for an hour. What do buyers notice, what do the warehouse workers notice, and what must happen when it returns?

## 7. Micro-exercise

Take five functions: browsing, reviews, payment, refunds and stock. Draw at most three groups around them. For each line you drew, name one likely change that stays on one side and one that crosses it. Then write which data each side owns.

## 8. Feedback and correction

Send your groups and answers with `READY`. The instructor will propose a new feature and count how many of your groups must be released for it, ask who owns each table, and look for a transaction that crosses a line. Move the line where the answers disagree with your drawing. Then you can attempt the Task.
