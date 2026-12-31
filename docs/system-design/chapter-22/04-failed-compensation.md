---
sidebar_label: "04 · Failed compensation"
mdx:
  format: md
---

# Lesson 04 — Who still owes the buyer a refund?

> **Chapter 22** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A courier cannot collect a prepaid order. PulseShop cancels shipment and asks the payment provider to return ₹800. The connection closes without a reply. A background worker reports “cancellation complete” because it sent the refund request. Support is about to start another refund from a different screen.

A **background worker** is a program that does jobs with no buyer waiting on the screen. "Sent the request" and "the money went back" are different facts, and only the provider knows the second.

## 2. Why give a repair its own lifecycle?

A compensation is work against a system that can fail. Sending the request proves only that the caller tried. Even a successful response may mean the provider accepted a request for later processing. Decide whether the business promise is “refund requested”, “provider confirmed completion” or “buyer sees funds”. Each needs different evidence.

A **lifecycle** is the set of states a thing passes through from start to finish. For a repair: owed, being attempted, waiting for the provider, done, or handed to a person.

Separate fulfilment from money. An order can be cancelled for shipping while the refund remains pending. A single status that hides either fact makes it hard to tell the buyer the truth. It also makes it difficult for the next worker to know which actions are still owed.

**Fulfilment** is the work of getting the goods to the buyer: picking, packing and shipping.

## 3. Separate the obligation, attempt and evidence

An **obligation** is a business effect you still need to achieve, such as returning a specified amount against one charge. An **attempt** is one effort to achieve it. Several attempts may refer to the very same obligation. An **audit trail** is a durable history of the decisions, identities and evidence needed to reconstruct what happened.

Think of owing a friend ₹800. Trying to pay them and failing does not reduce what you owe. You may try three times in three ways, and it is still one debt.

In a database, that is one row for the obligation and one row for each attempt. The obligation row stays open until evidence closes it, whatever happened to the attempts.

A useful recovery policy distinguishes at least these cases.

| Evidence | Question before the next decision |
| --- | --- |
| Temporary refusal with no effect | Is another attempt permitted within the time and load limits? |
| Unknown outcome | Can the provider identify an existing refund or safely replay the same request? |
| Accepted but pending | Which later signal will report completion or failure? |
| Permanent rejection | Who can resolve the cause or provide an approved alternative? |
| Verified completion | Can the next worker see that this obligation is satisfied? |

**Accepted** and **completed** differ in the way that handing a parcel to the post office differs from its arrival. The first says that somebody has taken on the work.

An **idempotent compensation** has the same intended effect when repeated for the same obligation. A request identifier alone cannot enforce that. Bind it to the owner, original effect and intended repair. Compare a fingerprint of the important fields, including amount and currency. Reject conflicting reuse. Two legitimate partial refunds against one charge may need separate identities.

The system performing the effect must coordinate concurrent claims. An atomic check and record prevents two callers from independently deciding they are first. Keep an in-flight state or equivalent exclusion, associate the durable result with the effect and specify what happens after expiry. If a remote provider owns the effect, local bookkeeping must be paired with that provider’s guarantees or a way to reconcile its records.

Picture two workers that pick up the same refund at the same moment. Each looks, sees no refund yet, and sends one. Making the look and the record a single step means that only one of them can win.

## 4. Reconstruct a lost refund reply

**Theoretical estimate from a synthetic case.** Assume provider P retains a refund key for one day, supports lookup by the obligation reference and returns a stable refund identity. Its initial acceptance means processing is underway. These are example terms, not universal payment rules.

```text
 0 s   shipment cancellation confirmed
 2 s   worker requests refund R9 against charge C2 for INR 800
 3 s   P accepts R9 and assigns provider reference F5
 4 s   reply lost
12 s   local worker times out
20 s   support opens the case
35 s   provider lookup reports F5 pending
90 s   provider reports F5 completed
```

At 20 s support can see a 20-second-old cancellation and an unresolved payment. The attempt has timed out, yet the provider may already be moving funds. A fresh refund identity could create an extra obligation. At 35 s there is evidence of acceptance but no evidence of completion. At 90 s the provider’s promise is fulfilled if its report is authentic and matches the charge, amount and obligation.

**Reading the trace.** The provider accepted R9 for processing at 3 s, but the reply that said so was lost at 4 s. Our worker gave up at 12 s knowing nothing. Only the lookup at 35 s brought that knowledge back.

![The obligation to return 800 rupees lasts from 0 to 90 seconds. Our attempt starts at 2 and times out at 12. The provider accepted it at 3 and completes it at 90.](../figures/22-04-obligation.svg "Theoretical estimate. The attempt ended at 12 s. The debt ended at 90 s. A second refund started in between would add another one.")

Now replace the final line with a permanent rejection. A worker repeating the same request indefinitely can waste capacity while nobody contacts the buyer. A **manual escalation** assigns the unresolved case to a named person or team with evidence and an expected response time.

A **permanent rejection** is an answer that the same request will keep receiving, such as "this account is closed".

## 5. Trade-offs and misconceptions

- **Stopping the retries does not end the debt.** Limit the attempts by number and by time, and spread them out. After the last one the buyer is still owed ₹800. Keep the first failure, every result, what is still open and who owns it, and keep it across a restart.
- **A person needs the same care as a program.** Before acting, the operator checks the provider’s current state, because a late success may have arrived. They also make sure that no worker is active on the same case. If the provider has forgotten the key, a repeat may be a second refund, so ask for stronger proof first.
- **Tell the buyer what is known.** "Your refund of ₹800 has been requested and is being processed" is true at 35 s. "Refunded" is not yet true.
- **A small number can hide a long wait.** “One open refund” sounds fine until you see that it is nine days old. Watch the age of the oldest one as well as the count.

## 6. Knowledge Check

1. Suppose the worker restarts at 13 s without the provider’s reference F5. Which two histories fit its local evidence and what should it ask P?
2. Two approved refunds of ₹400 each refer to C2. How would you distinguish their intended effects from a repeated attempt at one of them?
3. If the key expires before an operator sees the case, which evidence would make a new attempt unsafe?

## 7. Micro-exercise

Write a four-line handoff for the permanent rejection variant. Include the obligation, confirmed effects, remaining uncertainty and next owner with a time limit. Add one check that prevents a late worker and the operator from both acting.

## 8. Feedback and correction

Send the handoff and answers with READY. The instructor will challenge it with a late success and a changed amount. Correct any path that loses an unpaid obligation or claims a stronger outcome than the evidence supports.
