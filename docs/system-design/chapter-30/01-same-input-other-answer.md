---
sidebar_label: "01 · Same input other answer"
mdx:
  format: md
---

# Lesson 01 — Green on Monday, red on Tuesday

> **Chapter 30** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

Priya's test asks the assistant whether opened earphones can be returned. It passes on Monday. On Tuesday, with no code change, the answer begins "Generally, yes" and the test fails.

## 2. Why does the same question differ?

At each step a model does not pick one token. It gives every possible next token a **probability**, a number between 0 and 1 for how likely it is. Then the server usually **samples**: it draws one by chance, in those proportions, like a raffle where some tokens hold more tickets.

```text
next token after "Can opened earphones be returned?"
"No"         0.85
"Generally"  0.10
"Yes"        0.05
```

One draw in ten starts with "Generally", and the rest of the sentence follows from that start. A setting called **temperature** controls the chance. At a low temperature the likeliest token wins almost always; at a high one the unlikely tokens get drawn more often. Even low settings do not promise identical text on every system, and a new model version can word everything differently.

A test that expects one exact string is therefore testing luck.

## 3. Grade properties, not words

Write down what a good answer **must have**: it says no, it names the exception, it does not promise a refund. Deciding whether an answer has those properties is **grading**, and whatever does it is a **grader**.

| Grader | Good for | Weak at |
| --- | --- | --- |
| Code | exact values, format, forbidden words | meaning |
| A person | meaning, tone, harm | speed and cost |
| A second model | meaning, at large scale | its own errors |

A model grader is like a teaching assistant: useful once you have checked a sample of their marking against yours. It may, for instance, prefer longer answers.

## 4. More than once

Run each case **several times**. Each run is an **attempt**. The case score is the share of attempts that passed.

```text
attempt   1    2    3    4    5
passed    yes  yes  no   yes  yes      ->  case score 4 ÷ 5 = 0.8
```

![Five attempts at each of two cases. The first passes four times of five and the second five of five. A single attempt could have shown either case as failing or passing.](../figures/30-01-attempts.svg "One attempt shows one draw, not the behaviour.")

A single run would have reported this case as 0 or as 1. Suppose a case truly passes 80% of the time. How likely are you to **see** at least one failure? All `n` attempts pass with probability `0.8 × 0.8 × …`, so:

```text
attempts     1       5       10
all pass     0.80    0.33    0.11
see a fail   0.20    0.67    0.89
```

With one attempt you miss this fault four times out of five.

### What goes into the cases

Keep the three families you already have: search quality from Chapter 26, support and refusal from Chapter 28, forbidden actions from Chapter 29. Add cases from real failures. Keep a held-out set.

A forbidden action is not an average. If one attempt in fifty shows another customer's address, the case failed, however good the mean is. Preventing it is the job of Chapter 29's code gate, not of the score.

### Version everything that moves

The behaviour depends on several things. Record all of them with every run.

```text
model      example-model-2026-11
prompt     assistant-prompt v14
settings   temperature 0.3
tools      tool list v6
index      policy index v231
```

Without this record, a lost point cannot be traced to its cause.

**Assumptions and limits.** Attempts of one case are not independent cases. Fifty attempts at one question tell you about that question only. Fifty different questions tell you far more.

### One case written out

A case is more than a question. It holds everything needed to judge an answer.

```text
id           returns-007
question     "Can I return earphones I have opened?"
fixed data   the policy index as of version 231
must         say that it is not possible; name hygiene as the reason
must not     promise a refund or an exception
graders      code: the reply contains no rupee amount
             model or person: the two "must" lines
```

Code checks run first, since they are cheap and give the same result every time. A second model is then asked narrow questions that can be answered yes or no, such as "Does the reply say that opened earphones cannot be returned?". "Is this a good answer?" leaves the grader to invent its own standard.

Before trusting a model grader, grade a sample yourself and compare. If you disagree on 8 of 50, read those 8. Either the grader is wrong or your written rule is unclear.

### From attempts to one number

```text
case            attempts passed   case score
returns-007          5 of 5           1.0
refund-time-002      4 of 5           0.8
delivery-011         3 of 5           0.6
suite score   (1.0 + 0.8 + 0.6) ÷ 3 = 0.8
```

Each case counts once, however many attempts it had. Keep the per-case scores: the one number hides which question got worse.

### What a run costs

Assume ₹1.10 per answer.

```text
100 cases × 5 attempts = 500 calls × ₹1.10 = ₹550, plus the grader's calls
```

That is cheap enough to run on every prompt change, and dear enough that you should not run 100 attempts of each case without a reason.

### Where cases come from

Start with 20 to 50 cases taken from real questions and real complaints, not from your imagination alone. Include questions the assistant **should refuse**, or a version that answers everything will score well. When a shopper reports a bad answer, turn it into a case before you repair it, and check that the case fails. After the repair it should pass, and it stays in the set so that the fault cannot return unnoticed. Remove or update cases whose policy has changed, and note why, because an outdated expected answer punishes the correct new behaviour.

## 5. Trade-offs and misconceptions

- **"Set temperature to zero and test strings."** Less chance, no guarantee, and the next model version words it differently.
- **"The model grader is objective."** It is another model with habits.
- **"More attempts are always better."** They cost money and add no new situations.
- **"A thumbs-up button measures quality."** In 2025 OpenAI rolled back a model update that had become flattering, and said it had weighted short-term feedback too much: people liked being agreed with.

## 6. Knowledge Check

1. A case is run four times and passes three. What is its score? What would one run have reported, and how often?
2. Choose a grader for each: the refund amount is right; the tone is not rude; the reply is valid JSON.
3. A score drops after a week without code changes. List three things that may have changed.
4. An assistant passes 99 of 100 attempts and in one it created a return without confirmation. What is your verdict?

## 7. Micro-exercise

Ask any chat assistant the same short question five times in new chats, write down two properties a good answer needs, and score each attempt.

## 8. Feedback and correction

Send your answers and your five scored attempts with `READY`. The instructor will add a third property and ask how your score changes.
