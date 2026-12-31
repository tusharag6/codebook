---
sidebar_label: "03 · A release you can undo"
mdx:
  format: md
---

# Lesson 03 — Fine in the lab, wrong on Saturday

> **Chapter 30** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

The new model passed every offline case. On Saturday shoppers ask about gift wrapping for a festival sale, a topic with no case at all. Complaints arrive on Monday.

## 2. Why is offline testing not enough?

**Offline** testing means running your stored cases, with no real shopper involved. Cases describe yesterday's questions. Shoppers, catalog and policies change. The safe way to meet real traffic is to expose only a little of it first.

A **canary release** gives the new version a small share of traffic for a limited time, and compares it with the old version, the **control**, over the same period. The name comes from the canary birds that miners carried: the bird showed danger before the miners were harmed. Google's SRE Workbook uses these words.

Choose the share by **shopper**, for example from their account number, so that one shopper does not get the old version on one click and the new one on the next.

## 3. Plan the canary

Write these down **before** you start.

- **Share and duration.** 2% for two days covers two weekdays and no weekend. Choose a period that includes the traffic you care about.
- **Numbers to watch.** Refusals, handovers to a person, complaints, returns, slow answers, cost.
- **Stop rules.** A number and an action: "cost per answer above ₹1.50 for one hour, switch back".
- **Switch.** A setting that returns everyone to the old version in seconds, without deploying new code. Such a setting is often called a **feature flag**.

```text
day 1    2%    any forbidden action -> off
day 3   10%    complaint rate within limit for 2 days
day 8   50%    covers a weekend
day 12 100%    old version kept for 2 weeks
```

![A rising staircase of traffic share: 2, 10, 50 and 100 per cent, with a check before each step and a note that any step can switch back to zero.](../figures/30-03-rollout.svg "Every step needs a check to go up and a fast way down.")

Name one person who may stop the rollout without asking anyone, and try the switch once before day 1. An untested rollback is only a hope.

Some harm is **slow**. A wrong promise about returns shows up when the shopper tries to return, perhaps three weeks later. A two-day canary cannot see it.

### Rare harm and small shares

With 10,000 questions a day, 2% is 200. Take a fault in 1 of 1,000 answers.

```text
faults expected per day   200 ÷ 1,000 = 0.2
on average one every      5 days
```

"On average" matters. In 5 days (1,000 canary answers) there is still roughly a 37% chance of seeing none. A canary finds **common** harm, not rare harm.

### Shadow first

Before any shopper sees the new version, you can run it **in shadow**: copy real questions to it, store its answers and show nobody. The old version still answers. You learn how it behaves on today's questions at no risk to shoppers, at the price of extra calls. A shadow run must not perform actions: its tools have to be read-only or fake, or a shadow assistant would create real returns.

Shadow mode cannot tell you how shoppers react, since they never see the answer. That is the job of the canary.

### Is the canary really worse

On day 2 the handover rate, the share of chats passed to a person, looks like this, **synthetic numbers**:

```text
control   9,800 questions   196 handovers   2.0%
canary      200 questions     7 handovers   3.5%
```

For a share `p` measured on `n` questions, the standard error is about `√(p × (1 − p) ÷ n)`. With the control's rate and the canary's size:

```text
√(0.02 × 0.98 ÷ 200) = √0.000098 = 0.0099, about 1 point
two of them            about 2 points
```

The canary is 1.5 points higher, inside the usual wobble for 200 questions. With only about 4 handovers expected, this rule is rough. That is not a pass. It says this step is too small to judge the handover rate. Wait for more questions, or read the 7 conversations, which often tells you more than the rate does.

A stop rule for forbidden actions needs no statistics: one is enough.

## 4. Watch without hoarding

Traces (Chapter 24) of prompts and answers are the best evidence, and they contain names, addresses and whatever shoppers typed.

```text
typed:   "I'm Asha Rao, 12 Park Road, my heater order 8812 smokes"
stored:  "I'm [name], [address], my heater order [order] smokes"
```

Keep only what a named question needs, remove personal details, limit who can read it, and delete it on a set date. Automatic removal misses things, so still treat traces as sensitive.

**Drift** means that the inputs, or their mix, change over time: more festival questions, a new product type, a changed policy. Compare this week's kinds of question with your cases. A new kind goes into the development set after a person judges it.

A rollback also has limits. It restores the model and the prompt. It does not undo promises already made to shoppers or returns already created. If the new version needed a rebuilt index, keep the old index until the new one is proven.

**Assumptions and limits.** Canary and control must be comparable. If the canary is only staff, or only one country, a difference may come from the people, not the version. NIST's Generative AI Profile is a longer list of risks, including confidently wrong content, privacy and security, to check your stop rules against.

### After the rollout

A release is not over at 100%. Keep the same numbers on a dashboard, compare each week with the last, and keep running the offline cases on a schedule, even when nothing changed on your side. A provider may update a model, and the policy documents change under it. Decide in advance who reads these numbers and how often. A dashboard that nobody opens detects nothing. Add an alarm for the few signals that need action within the hour, such as a forbidden action or a sudden rise in cost.

## 5. Trade-offs and misconceptions

- **"The canary passed, so it is safe."** For what it saw.
- **"We can always roll back."** Only what you kept and can switch.
- **"Log everything, decide later."** You then hold data that you must protect and may have to explain.
- **"No complaints, no problem."** Many shoppers leave without a word.

## 6. Knowledge Check

1. 4,000 questions arrive per day and the canary takes 5%. About how long until a fault in 1 of 500 answers appears once?
2. A canary starts on Monday and ends on Thursday. Which traffic did it miss for a shop?
3. The new version uses a new search index and you deleted the old one. What does the switch restore?
4. Name one personal detail in a support question and what your trace should do with it.

## 7. Micro-exercise

Write a canary plan in five lines for a change to a school's automatic timetable messages, with one stop rule that needs no person to be awake.

## 8. Feedback and correction

Send your answers and plan with `READY`. The instructor will make the harm visible only after two weeks and ask what your plan does.
