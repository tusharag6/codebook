---
sidebar_label: "01 · Dual write"
mdx:
  format: md
---

# Lesson 01 — The order exists. Where is the reservation?

> **Chapter 22** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A buyer pays for the last blue bag. PulseShop shows a paid order, but the warehouse has no reservation for it. A different buyer has already collected the bag. The payment team and warehouse team each show a perfectly valid history from their own database. Find the gap between those histories.

A **reservation**, also called a **hold**, is the warehouse's note that one item is set aside for one purchase, so that nobody else can have it.

## 2. Why can two successful services leave one broken order?

A **write** is an action that changes stored information. Recording a charge changes what the buyer has paid. Reserving a bag changes what the warehouse can offer to the next buyer. Our checkout needs both effects before it can promise a paid, reserved bag.

Both writes sit behind one button. The buyer presses "Pay" once and expects one result, so "charged but not reserved" is not a result they can understand.

Imagine both changes belong to one database. A **local transaction**, the kind you used in Chapter 12, groups changes under one decision. A **commit** makes those changes take effect. A **rollback** discards changes that are still pending. **Atomicity** means all the grouped changes take effect together or none do. If a worker stops after changing one record but before committing the group, the database can discard the unfinished work.

The four words fit together like this. Changes are **pending** while the transaction is open. A commit keeps all of them. A rollback drops all of them. A crash before the commit has the same effect as a rollback.

At PulseShop, the payment provider and the warehouse each control a different database. Neither database decides what happens to records in the other. An application asking them to make separate changes for a single purchase is doing a **dual write**. Each service can honour its own transaction rules while the purchase as a whole ends up unfinished.

Picture two people with two notebooks who cannot see each other's pages. You ask the first to write "paid" and then the second to write "reserved". Nothing forces the second note to exist just because the first one does.

## 3. Draw a line around what can commit together

Use P4 as the purchase reference. Assume payment and stock can each look up their own record for P4. Start with no charge and one available bag. The warehouse will refuse a second reservation for a bag it has already set aside.

```text
                 checkout worker handling P4
                   /                    \
       Payment provider                Warehouse
       charge for P4                   reservation for P4
       one local decision              another local decision
```

The worker can choose which request to send first. It can also wait for a positive reply before sending the second. That reply tells the worker what the first service did. It gives the worker no ability to take back a completed change if the second service refuses.

A **positive reply** means a message saying that the step worked. No reply at all means neither success nor failure, only that nothing arrived.

Assume both services keep committed records through a restart. A crash stops the worker and erases its temporary notes. For now, nothing automatically retries a request, releases a reservation or returns money. These assumptions let us see exactly what the two writes accomplish on their own.

## 4. Crash the worker after each possible first write

**Theoretical estimate with synthetic times.** Compare two histories, starting from the same empty purchase each time. The first service always takes 8 ms to commit and another 2 ms to deliver its reply. The worker plans to send the second request at 14 ms.

| From the click | Charge first | Reserve first |
| --- | --- | --- |
| 0 ms | Ask for a ₹900 charge. | Ask to reserve bag B. |
| 8 ms | Payment records the charge. | Warehouse records the reservation. |
| 10 ms | Worker receives a charge reference. | Worker receives a reservation reference. |
| 12 ms | Worker crashes. | Worker crashes. |
| 14 ms | No reservation request leaves. | No payment request leaves. |
| 30 ms | A second buyer claims bag B. | A second buyer cannot claim bag B. |

**Reading the times.** Saving takes 8 ms and the reply takes 2 ms more to arrive. The crash at 12 ms comes before the second request would have left at 14 ms.

In the first history, payment can show the ₹900 charge and the warehouse correctly reports no hold for P4. The first buyer has paid for a bag that is no longer available. In the second history, the warehouse is holding the last bag for a purchase with no payment. The store could lose the second sale even though payment itself is healthy.

Notice that no program reported an error. The payment service and the warehouse each did exactly what they were asked. The fault is in the space between them, which neither one can see.

![Two histories with a crash at 12 milliseconds. Charge first leaves a charge and no hold, and a second buyer takes the bag at 30. Reserve first leaves a held bag and no charge.](../figures/22-01-crash.svg "Theoretical estimate. Upper pair: charge first. Lower pair: reserve first. In both, one database is ahead and nobody is left to finish.")

There were only 6 ms between the first commit and the planned second request. Even that short interval allowed a crash. The exposure would continue after sending the request until the second change actually committed. A faster worker could shorten part of that interval. It could never guarantee the second service accepts the change.

## 5. Trade-offs and misconceptions

Taking a reservation first may suit a scarce item. It leaves the business responsible for handling abandoned holds. Charging first shifts the immediate risk to the buyer. Ask which unfinished state is acceptable, how long it can last and who is responsible for discovering it.

A **hold that is abandoned** is one for which the purchase never finishes. Without a rule that ends it, the last bag stays "reserved" for nobody.

A missing reply creates a different problem. Suppose the worker restarts with only the purchase reference after sending a charge request. The provider might have recorded the payment even if the worker saw no response. Check the provider’s evidence before declaring the charge absent. A repeated charge can make the situation worse.

So two different questions are open. Did the other service do the work? And who will look, if the worker that asked is gone? A working design needs an answer to both.

The same gap appears when a service saves an order and separately announces it to the warehouse. An announcement can be delivered even if the order later fails to commit. Saving first can leave a committed order with no announcement. Lesson 05 revisits that case. First, Lesson 02 asks what would change if both systems could make one binding decision together.

## 6. Knowledge Check

1. What inconsistency remains if the warehouse reserves before the payment call and the application crashes between them? Explain how the second buyer could detect the effect without seeing P4.
2. Move the crash to 9 ms in the charge-first history. Which records exist, and what evidence has the worker received?
3. A teammate proposes sending both requests at 0 ms. Give a sequence of outcomes that still breaks the purchase promise.

## 7. Micro-exercise

Draw two histories for a course website that enrols a student and separately sends a welcome email. Reverse the order in the second history. Mark one crash in each, what the student sees and what the enrolment record proves when support opens it.

## 8. Feedback and correction

Submit your histories and answers with READY. The instructor will check each claim against what actually committed and ask which unfinished obligation remains after the crash.
