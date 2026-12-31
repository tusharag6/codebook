---
sidebar_label: "05 · The crash in the middle"
mdx:
  format: md
---

# Lesson 05 — The crash in the middle

> **Chapter 08** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

A server loses power during checkout. Its record says `running`, and nobody will ever finish it. The buyer gets "still in progress" for an hour. An engineer adds a rule: after one minute, a stuck key may be used again. The buyer tries once more, and pays twice.

## 2. Why can't the record tell the truth?

You pay a friend back and want to write it in your notebook. Write first, and you might never pay. Pay first, and you might forget to write. No order of the two makes them one action.

The record lives in PulseShop's database. The charge happens at the payment company. PulseShop and this payment company share no transaction. Whichever change PulseShop makes first, a crash can leave one done and the other not.

If you save first, the record may claim something that never happened. If you charge first, the money may be gone without a trace. Reordering the lines moves the gap and does not remove it.

## 3. Four crash points

A **crash** is the program stopping without warning. It runs no more lines, not even cleanup.

| The server stops | Record says | Buyer charged? |
| --- | --- | --- |
| 1. Before the claim | nothing | No |
| 2. After the claim, before the charge | `running` | No |
| 3. After the charge, before saving the answer | `running` | **Yes** |
| 4. After saving, before replying | `completed` | Yes |

Points 1 and 4 are easy. A retry starts fresh or receives the saved answer. Points 2 and 3 leave the same record behind and need opposite treatment. The engineer's rule was right for 2 and expensive for 3.

![The order of work is claim the key, charge the card, save the answer, reply. A crash after the claim and a crash after the charge both leave a record that says running, but only in the second case was the buyer charged.](../figures/08-05-crash-points.svg "Crash points 2 and 3 leave the same record. Only the money tells them apart, and that fact is at the payment company.")

A server that is only slow leaves the same record as well. That is why a claim gets a time limit, called a **lease**. While the lease lasts, others assume that the owner is working. When it has passed, they know only that the owner has taken too long. The lease does not say that the owner is dead, and it does not say whether the charge happened. The honest state is **unknown**.

## 4. Getting out of "unknown"

**If the effect is in your own database**, put both changes into one **transaction**, a group of changes that takes effect completely or not at all.

```text
begin
  insert key K, state completed, answer "O42"
  insert order O42
commit            both exist, or neither
```

Crash points 2 and 3 disappear, since there is no moment with one and without the other. Many operations can be built this way, and it is the simplest correct answer.

**If the effect is somewhere else**, as with our payment company, it takes no part in your database's transaction: committing locally cannot commit or undo a charge there. (Some cooperating systems do support transactions across machines. We have no such agreement here.) You need the other side's help.

1. Before the call, store what you are about to do and the key you will send.
2. Send that same key to the payment company, provided it supports keys.
3. After a crash, a **cleanup job** (a separate program that runs on a timer) finds unfinished records and asks the payment company what happened to that key. Only while the company still promises to remember the key may the job repeat the identical call: a charge already made is then reported back, not made again. Otherwise the outcome stays **unknown** until there is solid evidence.
4. Save the real result.

Comparing your records with the other side's and correcting the difference is called **reconciliation**.

Two keys appear below. `K` is the key the buyer sent to PulseShop. `P7` is a second key that PulseShop makes up, stores in the row for `K`, and sends to the payment company. After the lease passes, the row still says `running`; anyone reading it treats the outcome as unknown.

**Illustrative trace.** The lease is 60 seconds. Server A stops at point 3.

| Time (s) | Event | Record | Charges |
| ---: | --- | --- | ---: |
| 0 | A claims K and stores the key P7 for the payment company | `running` | 0 |
| 1 | A charges with P7 and loses power | `running` | 1 |
| 20 | A repeat arrives | `running` | 1 |
| 75 | A repeat arrives, the lease has passed | unknown | 1 |
| 80 | A cleanup job asks about P7: "charged, 4,990" | `completed` | 1 |
| 90 | A repeat arrives and gets the saved answer | `completed` | 1 |

**Where the model breaks.** The payment company also forgets keys after a while. If the cleanup runs after that, repeating the call charges again. Asking must then use something permanent, such as your order number in the payment's reference.

### Two workers that look the same from outside

| | Crashed worker | Paused worker |
| --- | --- | --- |
| Will it run again? | Never | Yes, when the pause ends |
| What the record says | `running` | `running` |
| What others can tell after the lease | Too slow, outcome unknown | Exactly the same |

Because nobody can tell them apart, "the lease has passed" must never mean "do it again".

Three different time limits are easy to confuse:

- **Lease** (starts at the claim): how long we assume the worker is busy. After it, the outcome is unknown.
- **Completed-answer expiry** (starts at completion): how long we replay the saved answer. After it, the key may start fresh.
- **The payment company's memory of its key** (set by them): how long repeating the call is safe. After it, repeating can charge twice.

## 5. Trade-offs and misconceptions

- **A short lease reports slow work as unknown.** A long one leaves buyers waiting after a crash. Choose it well above the slowest normal run, and never treat its end as permission to repeat.
- **The slow owner may come back.** A pause of 70 seconds ends, and A continues as if nothing had happened. It may hold real evidence about the payment, which should be compared with the current record before anything is changed. Either worker causes a second charge if it sends one after the payment company has forgotten the key. So a returning worker checks the current record first (a conditional update, Lesson 03, stops it overwriting a newer state), and nobody treats an expired lease as permission to charge again.
- **The store itself can forget.** If it copies data to a second machine with a delay and then switches over, the newest claims may be missing. Ask what your store promises after it has confirmed a write.
- **"Exactly once" is a sentence about effects.** Messages may arrive several times. Recognising repeats prevents a second effect. Getting one successful effect also needs the work to succeed eventually and every unknown case to be settled.
- **Some cases need a person.** If the payment company has no answer either, stop, keep the record and raise an alarm. A wrong guess costs more than an hour of uncertainty.

## 6. Knowledge Check

1. PulseShop gives loyalty points, which live in its own database, and sends a text message through another company. Which of the two can share a transaction with the key? What can still go wrong with the other?
2. A worker claims the key at second 0 with a 10-second lease. This payment succeeds at second 25, the worker saves the confirmed result at once, and nobody else changes the record. Describe what a buyer with a slow payment sees when the app repeats the request at 12 seconds and again at 40.
3. The payment company keeps keys for 24 hours, and PulseShop's cleanup job was broken for two days. Why is repeating the call unsafe now, and what do you do instead?

## 7. Micro-exercise

A refund goes through the payment company and also changes the order in PulseShop's database. Write the steps in order, including what is stored before the call. Mark every point at which the power can fail. For each, state what the record says, what is true and who repairs it.

## 8. Feedback and correction

Send the steps and answers with `READY`. The instructor will switch off your server at one of the marked points and ask what the next request receives. Correct the design if an unfinished record can lead to a second refund without anybody asking the payment company.
