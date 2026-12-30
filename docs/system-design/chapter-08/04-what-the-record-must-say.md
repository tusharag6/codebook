---
mdx:
  format: md
---

# Lesson 04 — What the record must say

> **Chapter 08** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

Each key can now be claimed only once, and double charges stop. New complaints arrive. A buyer whose answer was lost gets "duplicate request" and never learns the order number. A partner used the same key for all of Monday's 80 orders. PulseShop answered 200 for each and shipped one.

## 2. Why is "seen before" not enough?

A record that only says "this key exists" lets the server refuse a repeat. It does not let it answer one. The caller needs to know what became of the first attempt. The server also needs to notice when a second request with the same key is not a repeat at all.

So the record has to answer three questions. Is the work finished? What was the answer? What was asked?

## 3. State, answer and fingerprint

**State.** From the claim until the end of the work the record says `running`. Afterwards it says `completed`. A repeat that finds `running` is **in flight**: the first attempt still has the job. Do not start it a second time. Tell the caller to come back.

**Answer.** When the work ends, save the status and the body. A repeat then gets the same response as the first attempt. This is called a **replay**.

![A key starts with no record. The first request claims it and it becomes running. When the work ends it becomes completed with a saved answer. A repeat that finds running is told to come back. A repeat that finds completed gets the saved answer. After the expiry the record is gone.](../figures/08-04-states.svg "What a repeat hears depends on the box it finds. After expiry the server has forgotten, and the same key starts fresh.")

**Fingerprint.** Keep something that lets you compare the new request with the first. A **fingerprint** is a short value calculated from the content by a cryptographic hash function such as SHA-256. The same content always gives the same value. Nobody can find two different contents with the same one in practice. A short checksum does not give you that.

```text
{"cartId":"C7","total":499}   ->  9f2c...    stored with the key
{"cartId":"C8","total":120}   ->  41aa...    same key, other request: refuse
```

What counts as the same content? If you fingerprint the raw text, a caller that sends the fields in another order appears to have changed its mind. If you first bring the content into one standard form, such harmless differences disappear, and you have more rules to get right. Document which one you chose.

## 4. Five requests, one key

**Illustrative trace.** The key is K, the caller is always the same, and saved answers are kept for 24 hours. The statuses follow a draft standard for this header. Other services choose differently.

| Time | Request | Record before | Answer | Charges |
| --- | --- | --- | --- | ---: |
| 10:00:00.0 | cart C7 | none | the work starts | 0 |
| 10:00:00.2 | cart C7 | running | 409, still in progress | 0 |
| 10:00:01.0 | (first attempt ends) | running, then completed | 201, order O42 | 1 |
| 10:00:09.0 | cart C7 | completed | 201, order O42, replayed | 1 |
| 10:00:15.0 | cart C8 | completed | 422, key belongs to another request | 1 |
| next day, 11:00 | cart C7 | expired | the work starts **again** | 2 |

Look at the last row. Records cannot be kept for ever, so each needs an **expiry**. After it, the server has forgotten, and an old retry is a new order. Expiry must be longer than the longest time any caller may still try again. A partner that repeats failed orders on Monday after a quiet weekend needs more than 24 hours.

**Should errors be saved?** It depends on what they say about the effect.

| Result of the first attempt | Sensible handling |
| --- | --- |
| Refused before any work, such as invalid fields | Do not claim the key at all. The caller fixes the request and sends it again. |
| A business refusal, such as "card declined" | Save and replay it. A new try with another card is a new intention. |
| The work certainly did not happen | Release the key, so that a retry can do it |
| Nobody knows whether it happened | Keep the key. Lesson 05 deals with it. |

**Where the model breaks.** All rows assume that the record and the reality agree. The record says `completed` because a line of code ran after the charge. If that line never runs, the record is wrong.

## 5. Trade-offs and misconceptions

- **Answer "in progress" or wait?** Waiting is comfortable for the caller and keeps a connection busy on the server. Answering 409 at once is cheap, and the caller has to come back.
- **A saved answer can be outdated.** The replay says `placed` although the order has been cancelled since. That is right for a repeat, which asks what happened to the attempt. To learn the current state, the caller reads the order.
- **Replaying an answer discloses it.** Without the caller in the lookup, anybody who guesses a key can read somebody else's order. Saved bodies may contain personal data, which is one more reason for an expiry.
- **Ignoring a changed request is the worst reaction.** The partner with 80 orders received 80 successes. An error on the second one would have revealed the bug within a second.

## 6. Knowledge Check

1. Saved answers live for 24 hours. A partner's program retries failed orders with the same key for up to 3 days. Describe the damage, and give two different repairs.
2. The first attempt gets "card declined", and the answer is saved. The buyer tops up the account and taps again. What do they get with the same key? What should the app have done?
3. PulseShop adds the time of sending to the message body. Every retry carries a new time. What does the fingerprint check do, and how do you fix it?
4. Two old retries arrive together after the expiry, and both find the expired record. Which kind of step from Lesson 03 lets only one of them start the work, and what does the other one do next?

## 7. Micro-exercise

Write the record for a gift card purchase: its fields, and the value of each while running and after completion. Then answer four requests with it: a repeat after one second, a repeat after a minute, the same key with a higher amount, and a repeat after expiry. State the status of each and why it helps the caller.

## 8. Feedback and correction

Send the record and answers with `READY`. The instructor will act as a caller who sees only your responses and has to decide what to do next. Correct any response after which the caller would create a new key for the same purchase.
