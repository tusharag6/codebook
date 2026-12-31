---
sidebar_label: "06 · Write skew and serializable"
mdx:
  format: md
---

# Lesson 06 — When every row is right and the rule is wrong

> **Chapter 12** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop requires at least one refund approver on shift. Mia and Leo are both on. At 17:00 both tap "end my shift". Each request checks that another approver is still on, sees one, and signs its own person off. Ten minutes later a refund needs approval and nobody is on shift.

Each request runs the same three steps: count the approvers on shift, check that another one remains, sign yourself off.

The team had already moved to Repeatable Read after the store credit bug. No update was lost this time. Mia's row is correct. Leo's row is correct. The rule about both rows is broken.

**On shift** is stored as one row per person with an on or off value. The rule, at least one approver on, is not stored anywhere. It exists only in the application's check.

## 2. Why protecting rows is not enough

In Lesson 05, both transactions changed the same row, so the database could spot the clash. Here each one changes a **different** row. What they share is something they **read**: the list of people on shift.

![Mia's request and Leo's request each read both rows. Mia's request then turns only Mia's row off and Leo's request turns only Leo's row off. No row is written twice.](../figures/12-06-skew.svg "Grey is read, orange is written. The two orange arrows never meet, so a check for “same row changed twice” sees nothing.")

**Write skew** is this pattern: two transactions read overlapping data, each makes a decision from it, and each writes something the other one did not notice. It appears wherever a rule covers several rows, such as limits per customer, room bookings or minimum staffing.

**Telling the two bugs apart.** In a lost update, two transactions write the same row and one change disappears. In write skew, they write different rows (or insert new ones), every change survives, and the rule across the rows breaks. Ask "did they write the same row?" first.

An **anomaly** is a result that could not happen if the transactions had taken turns. Lost update and write skew are two kinds.

## 3. Serializable: some order must explain it

The strictest level, **Serializable**, makes one promise. The committed transactions must have the same effect as running them **one at a time in some order**. Such an order is a **serial order**.

This gives you a test you can do on paper. Take the committed transactions and what each one read. If you can find an order that gives every read the value it really saw, and ends in the real final state, the history is serializable. If no order works, an anomaly got through.

The test asks a modest question: is there **any** story in which they took turns and saw exactly what they really saw? It does not ask which of them started first.

PostgreSQL enforces this with **Serializable Snapshot Isolation**. Transactions still work from a snapshot and do not wait for each other's reads. The database also remembers what each one read. When the pattern of reads and writes could be one that no order explains, it stops a transaction with SQLSTATE `40001`.

Two details matter in practice. The check is cautious, so it sometimes stops a transaction that would have been fine. And a value you read is only trustworthy once your transaction has committed, because the failure can arrive as late as the COMMIT itself.

## 4. Test the incident on paper

Start: Mia on, Leo on. Each transaction reads both rows, then turns one off.

```text
What happened    M reads Mia=on, Leo=on    writes Mia=off
                 L reads Mia=on, Leo=on    writes Leo=off
                 final: Mia=off, Leo=off

Try M, then L    M reads on, on    -> Mia=off
                 L reads Mia=off   but the real L read Mia=on    no match

Try L, then M    L reads on, on    -> Leo=off
                 M reads Leo=off   but the real M read Leo=on    no match
```

Neither order explains what happened, so Serializable may not let both commit. One is stopped with `40001`. Its application code runs the **whole transaction** again. The second try reads fresh rows, sees that nobody else is on shift, and refuses politely.

**Reading the trace.** "M" is Mia's transaction and "L" is Leo's. In the first attempt we pretend M ran completely before L. Then L would have found Mia already off. The real L saw her on, so this story is not what happened. The second attempt fails in the mirror-image way.

Running it again from the start is essential. If the code repeated only the failed write, it would reuse the decision made from the old read.

In code, "the whole transaction" means: `BEGIN`, every read, every decision and every write, then `COMMIT`, all inside the loop. Anything read before the loop started is out of date by the second attempt.

A retry needs care:

- **Repeat only failures that say so.** `40001` means serialization failure. `40P01` means deadlock. Once rolled back, both leave no committed changes behind. `40001` is safe to repeat. `40P01` is usually repeated too, up to a limit, but code that takes locks in opposite orders can cause it again. A broken rule, such as a duplicate ID, will fail the same way next time.
- **Set a limit.** Under heavy **contention** (many transactions wanting the same data) a transaction can fail many times. After the limit, tell the user.
- **Keep outside effects out.** An email sent inside the transaction is sent once per attempt.
- **A lost connection during COMMIT is a different case.** You do not know whether it succeeded. That needs the idempotency key from Chapter 08.

## 5. Trade-offs and misconceptions

"Serializable means one at a time" is wrong. It means the result could have come from one at a time. Transactions still overlap.

"It keeps the order in which people clicked" is also wrong. It promises **some** order. If two buyers want the last unit, either may win.

"We can set it for the one risky transaction" misses half of the pair. PostgreSQL's promise covers transactions that all run at Serializable. A Read Committed job that ends shifts on its own can still break the rule.

It is not free. Many transactions touching the same rows means many retries. A transaction that reads a whole table to find three rows is recorded as having read the whole table, so it clashes with far more work.

There are other tools. If the rule fits a declared constraint, such as "one row per member", let the database check it. You can also lock one agreed row, such as the shift itself, before reading. Do this at Read Committed and read the staff in a later statement, so that the read sees what the earlier lock holder committed. A Repeatable Read snapshot can stay old even after the wait. That is easy to reason about, as long as every piece of code remembers to do it.

Even careful databases have bugs. In 2020 the testing group Jepsen found a case in PostgreSQL 12.3 where Serializable let a forbidden pattern through. It was fixed in the next minor release. Keep a check on the rules that cost money.

**What to watch in production.** Count how often transactions are stopped with `40001` and how often a retry limit is reached. A few retries are normal. A rising count means many requests are fighting over the same rows, and the fix is usually to shorten transactions or change what they read.

## 6. Knowledge Check

1. Suppose the real L had read Mia=off and Leo=on, and still written Leo=off. The final state is the same. Is there a serial order now? Whose code is at fault?
2. The approver rule changes to "at least two of five on shift". Three are on and two leave at once. Build a history that breaks the rule and show that no order explains it.
3. A retry loop catches `40001` and repeats only the last statement. For the shift example, what does the second try decide, and why?
4. A nightly job runs at Read Committed and signs off anyone who has worked for 12 hours. The app uses Serializable. Is the rule safe? Explain.

## 7. Micro-exercise

A cinema lets each member hold two seats per film, and seats are separate rows. Write a history of two overlapping bookings by one member that breaks the limit. Test both serial orders in the style of section 4. Then name one other tool from section 5 that would also protect the limit, and say what it costs.

## 8. Feedback and correction

Send your answers and the tested history with READY; the instructor checks each order step by step, and also asks which failures your application would retry and which it would show to the member.
