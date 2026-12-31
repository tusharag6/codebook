---
sidebar_label: "03 · Make a repeat harmless"
mdx:
  format: md
---

# Lesson 03 — How did one order get two labels?

> **Chapter 17** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The workers now ack after the work. No label has gone missing since. The courier's invoice shows a new problem. Order 104 was charged for two labels, and so were 31 other orders last week. Each time, a worker had been restarted or had lost its connection just after making the label.

The **invoice** is the courier's bill. Each label made is a real cost and possibly a second parcel sticker in the warehouse, so a repeat is not only untidy data.

## 2. Why will the same job arrive twice?

At-least-once processing trades lost jobs for repeated jobs. The queue cannot remove the repeats for you, because it does not know what your worker already did.

Repeats have two sources, and they look different.

- **Redelivery.** The queue hands out the same message again because an ack was missing.
- **A second publication.** The producer did not hear a confirmation and sent the job again. Now two separate messages, with different message numbers, ask for the same label.

So the message number is the wrong thing to recognize. You need a name for the business action itself. Here that is `orderId`, as long as one order gets one label.

Think of two letters that both ask you to pay the same bill. The envelopes differ and arrive on different days, but you must pay once. You check the bill's number, not the envelope.

## 3. What does an idempotent consumer do?

A consumer is **idempotent** when handling the same job again leaves the same result as handling it once. Chapter 08 built this for requests. The same rules hold here.

The first idea most people write is a check:

```ts
if (!(await alreadyLabeled(job.orderId))) {
  await insertLabel(job);
}
```

A **transaction**, from Chapter 12, is a group of database changes that are all saved together or not at all. To **commit** it is to save them.

Two workers can both run the first line before either runs the second. Both see "not yet" and both insert. The check and the record must be one **atomic** step, meaning that no other worker can get in between. In a database that means a single statement, or a transaction, backed by a rule the database enforces, such as "this column holds each value at most once" (the `UNIQUE` rule from Chapter 12).

| Time | Worker A | Worker B | Labels |
| --- | --- | --- | --- |
| 1 | asks: is 104 labeled? no | | 0 |
| 2 | | asks: is 104 labeled? no | 0 |
| 3 | inserts a label | | 1 |
| 4 | | inserts a label | 2 |

This is a **theoretical trace**. Each worker did exactly what the code says. The fault is the gap between asking and writing.

Two more rules complete it.

- **Record and effect commit together.** If the **marker**, a saved note that 104 was handled, is saved first and the worker dies before the label, the repeat is skipped and the label never exists. If the label is saved first, the repeat makes a second one.
- **Same name, different content is an error.** If a second job for order 104 carries another address, neither "skip it" nor "do it" is safe. Compare the content and send the conflict to a person.

## 4. Four crashes, four results

The marker and the label record are saved by one transaction.

A worker that writes the label and the marker in the same database transaction, then acks:

![The worker receives m1, begins a transaction, writes marker 104 and label 104, commits, and then acks. Crash point 1 is before the transaction, 2 inside it before the commit, 3 between the commit and the ack, 4 after the ack.](../figures/17-03-crash-points.svg "Everything in the dashed box is saved together or not at all. Only a crash at point 3 leaves saved work and a message that comes back.")

| Crash at | Saved | What the repeat does | Labels |
| --- | --- | --- | --- |
| 1, before anything | nothing | does the work | 1 |
| 2, before the commit | nothing, the transaction is undone | does the work | 1 |
| 3, after the commit | marker and label | finds the marker, acks | 1 |
| 4, after the ack | marker and label | there is no repeat | 1 |

Point 3 produced the double charges in the incident. The old worker had no marker at all.

**Walking through the rows.** At points 1 and 2 nothing was saved, so the second worker starts from the same place as the first and simply does the job. At point 3 the work is saved but the broker was never told, so it hands the message out again. The second worker looks for the marker, finds it, does nothing new and sends the ack that was missing. At point 4 the broker already knows.

This table holds only while both writes are in the same database. Calling the courier is outside it. No transaction can cover a commit in your database and an action at another company. The usual answer is to send the same business name with the call, as an idempotency key, and let the courier recognize the repeat. If the courier offers no such thing, a repeat after an unclear result needs a lookup or a person. The accurate description is **at-least-once delivery with an effect that happens once**, within stated limits.

An **idempotency key** is that name, sent along with the request. A courier that supports it stores the key with the label it made. When the same key arrives again, it returns the first result and makes nothing new. You depend on the courier to do this correctly and to remember the key long enough, so read its documentation for both.

## 5. Trade-offs and misconceptions

- **"The broker says `redelivered: false`, so it is new."** That flag describes this one message. A second publication of the same job is a brand new message.
- **Markers cannot always live forever.** If you delete them after seven days, a job replayed (handed out again) on day eight runs again. Keep them longer than the longest time a job can come back, including jobs parked for a person.
- **Some work is naturally repeatable.** "Set the status to shipped" gives the same result twice. "Add one to the parcel count" does not. Prefer the first form when you design a job.
- Repeats can also arrive late. A repeat of "status: packed" after "status: shipped" sets the order back. Idempotency does not fix ordering.
- An atomic marker costs a write and storage for each job. Skipping it is reasonable when a repeat is cheap and visible, such as refreshing a cached page.

The marker table grows by one row per job. At 100,000 orders a day that is 3 million rows a month, which is why teams want to delete old ones. The rule for when it is safe comes from how late a repeat can arrive, not from how much disk you would like to save.

## 6. Knowledge Check

1. A worker inserts the marker, commits, then inserts the label and commits again. At which moment does a crash hurt, and what does the buyer see?
2. A teammate uses the broker's message number as the marker. Which of the two sources of repeats does this catch, and which does it miss?
3. Markers are deleted after 24 hours. Jobs that fail are parked and replayed by staff, sometimes three days later. Describe the sequence that makes a second label, then change one rule to prevent it.

## 7. Micro-exercise

Take a job that emails a refund notice through an outside email company. List its crash points in order, as in the table above. Mark each point as harmless, repeated or unknown. Then write what you would ask the email company to support.

## 8. Feedback and correction

Send your crash table and answers with `READY`. The instructor will check that the check and the record are one step, that you name what is outside the transaction, and that no row claims certainty you cannot observe. Correct any row that relies on a worker having time to clean up.
