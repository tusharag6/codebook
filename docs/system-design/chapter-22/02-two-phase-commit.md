---
mdx:
  format: md
---

# Lesson 02 — What does a yes vote promise?

> **Chapter 22** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

PulseShop now needs to record an order and reserve the last bag. The Orders and Stock databases can both wait for a common decision. Payment is outside this transaction. During a rehearsal, Stock reports that it is ready to commit, then hears nothing for five seconds. Another buyer is waiting. Can Stock safely give the bag to that buyer?

## 2. Why ask for a promise before committing?

In Lesson 01 the first service could finish its write before anyone knew whether the second service would accept its part. Here the business requires one outcome for both stores. Either the purchase and its reservation both commit, or neither commits. Assume both stores can keep unfinished work safe across a restart.

A **distributed transaction** coordinates one decision across several resources. Each store taking part is a **participant**. A **coordinator** gathers the participants’ answers and manages the decision. For purchase P4, both stores must honour their answers even after a crash.

A quick check of current stock would give a weaker answer. A second buyer could claim the last bag between the check and the final decision. Stock must be able to protect the promise it makes about that bag.

## 3. What two-phase commit asks participants to promise

**Two-phase commit (2PC)** separates the promise from the final decision. Consider the classical protocol with one coordinator and two participants that both have changes to make. Give the transaction an identifier so each party can find its own records for the same decision after a restart.

1. **Prepare.** The coordinator asks each participant whether it can commit. A participant that votes yes must preserve enough information to carry out a later decision even if it crashes. It may need to keep a **lock**, a restriction that prevents conflicting changes such as another purchase claiming the same bag. A no vote rules out a global commit.
2. **Decide and communicate.** The coordinator can choose commit only after all required yes votes. If it ends the attempt without all required votes, the outcome must be abort, meaning the tentative changes are discarded. It records the decision durably so recovery can repeat the same decision. Then it tells the participants to commit or abort. Participants carry out the decision and can acknowledge it.

Once a participant promises to follow the decision, losing contact can leave it **in doubt**. It knows its own vote but lacks sufficient evidence of the outcome. It cannot safely treat a short local timeout as permission to abandon the promise. The decision might already exist.

Think about the difference between “I can commit P4 if asked” and “I have committed P4”. Only the first is a yes vote. Even if both participants send yes, one of those messages might never reach the coordinator.

## 4. Stop the coordinator at two different moments

**Theoretical estimate with synthetic times.** Use two participating internal stores, Orders and Stock. Both have made tentative changes for purchase P4. Assume one logical coordinator, reliable storage and no alternate path to discover its decision during an outage.

```text
 0 ms   coordinator sends prepare to both
 8 ms   Stock acquires the lock on bag B and records yes
12 ms   Orders records yes
17 ms   coordinator has both votes
20 ms   durable commit decision
24 ms   Orders learns commit
28 ms   Stock would normally learn commit
```

In one rehearsal, stop the coordinator at 15 ms. Stock cannot infer from its own vote whether the coordinator received every vote. In a second rehearsal, stop it at 25 ms, before it sends the decision to Stock. Orders can already have committed. Stock sees the same silence in both histories.

![The coordinator asks Orders and Stock to prepare. Both vote yes, and Stock locks bag B. The coordinator decides commit at 20 milliseconds and tells Orders at 24. It stops at 25, before telling Stock. Stock keeps its lock without knowing the decision.](../figures/22-02-in-doubt.svg "The second rehearsal. Orders has already committed. Stock has only its own promise and must keep the bag locked.")

If Stock learns the second decision at 5,008 ms and releases the lock immediately, it held that lock for 5,000 ms. Other requests needing the same lock may wait. Unrelated records can remain usable. Actual delays depend on recovery, the database and the conflicting work.

## 5. Trade-offs and misconceptions

- **2PC has a price on good days too.** It needs extra messages, records on disk and a plan for recovery. That can be worth it when both databases are yours and a half-finished result is unacceptable.
- **You cannot force it on others.** A payment provider that has no “prepare” does not get one because you put its HTTP call inside your database transaction.
- **Blocking is a risk, not a certainty.** If the coordinator’s record can be read, or if another participant knows the decision, the one in doubt can go on. Do not claim that every outage blocks everybody.
- **The promise outlives the program.** In PostgreSQL, a relational database, a prepared transaction keeps its locks even after the connection that made it has closed. Someone has to look for forgotten ones and find the right decision for them.

Some businesses do not need one single outcome at one moment. They can show the buyer “pending” while the services finish, or repair what was done. That is a different promise, and Lesson 03 is about it.

## 6. Knowledge Check

1. Why is the vote at 8 ms insufficient evidence for Stock to release the bag at 25 ms?
2. A provider accepts a charge or a later refund, but cannot hold a tentative decision. Which part of this protocol fails and why?
3. Assume Stock learns the decision at 208 ms and releases its lock immediately. How long did it hold the lock? How long would a conflicting request arriving at 80 ms wait for that lock alone?

## 7. Micro-exercise

Draw a timeline with one yes vote, one no vote and a lost decision message. Mark what each party knows before and after communication returns. Identify one conflicting buyer action and one unrelated action that might still proceed.

## 8. Feedback and correction

Send the timeline and answers with READY. The instructor will check what each vote promises, which evidence ends uncertainty and whether your lock times follow from the trace.
