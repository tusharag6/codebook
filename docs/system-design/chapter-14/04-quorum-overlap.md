---
sidebar_label: "04 · Quorum overlap"
mdx:
  format: md
---

# Lesson 04 — What do two replies prove?

> **Chapter 14** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

PulseShop keeps three copies of a pickup code. A write waits for two machines to confirm. A read waits for two replies. A teammate concludes that nobody can ever see an older code after a newer one. During a test, one driver gets code 52 and then code 51.

Start with a smaller claim you can check on paper. If the write succeeded, must at least one machine that confirmed it also have answered the next read? Cover the code values in the incident report. Leave only the machine names visible.

Keeping the claim small matters. "Some machine is in both groups" can be proved by counting. "The driver never sees an old code" cannot, and the next Lesson shows why.

## 2. Why count replies?

A **quorum** is a set of participants large enough to satisfy a rule for an operation. For one pickup code, assume the assigned machines are A, B and C. The rules require two different responders for each operation. Hearing from A twice still gives you evidence from only one machine.

We use three letters to describe those rules.

| Symbol | Meaning for one item | PulseShop example |
| --- | --- | --- |
| `N` | Number of machines assigned to the item | 3 |
| `W` | Minimum number of distinct machines that must acknowledge a write | 2 |
| `R` | Minimum number of distinct machines that must answer a read | 2 |

Here a write acknowledgement means that the machine stored the version and can report it. Waiting for all three ties progress to the slowest one. Waiting for one means the next reader could ask a completely different machine. Counting replies lets you reason about overlap without predicting which machine will be slow.

## 3. Prove exactly one property

Call the machines confirming a particular write its **write set**. The machines answering a particular read make up its **read set**. Their **intersection** consists of the machines in both sets. If the write set is A and B, and the read set is B and C, the intersection contains B.

Keep the assigned group fixed. Imagine trying to answer the read using only machines outside the write set. Once A and B have confirmed, only C remains. C alone cannot supply two distinct replies. Even if both responders are chosen by someone trying to avoid the write set, they must include A or B.

**Listing the cases.** With A, B and C and two replies needed, the reader can hear from {A, B}, {A, C} or {B, C}. Each of those contains A or B, the two machines that confirmed the write.

That is the argument behind `W + R > N`. If the two sets had no member in common, they would need at least W plus R different machines. The group contains only N. This reasoning holds for any larger qualifying set too.

**With numbers.** For `N = 3`, `W = 2`, `R = 2`: two sets with no common member would need `2 + 2 = 4` machines, and there are only 3.

Equality deserves a test. With five assigned machines, three write responders could be A, B and C. Two read responders could be D and E. At equality the sets can miss each other. They could also overlap by chance. The question is what every allowed selection must do.

![Left, three machines with two writers A and B and two readers B and C. B is in both sets. Right, five machines with three writers A, B and C and two readers D and E. No machine is in both sets.](../figures/14-04-overlap.svg "Left, 2 + 2 is more than 3, so two sets must share a machine. Right, 3 + 2 is only 5, so they can miss.")

## 4. Follow the actual responders

**Theoretical estimate.** These synthetic times use one clock. Assume one write, no further changes, and the same three assigned machines. The read starts after the writer receives success.

```text
 0 ms   Write 52 starts.
 5 ms   A confirms storing 52.
 8 ms   B confirms storing 52. The writer receives success.
10 ms   A driver asks for the pickup code.
12 ms   C replies with 51.
16 ms   B replies with 52. The read has enough replies.
```

**Why C still says 51.** The write needed only two confirmations. Nothing in this trace has delivered 52 to C yet, and that is allowed.

The reader spent 6 ms collecting its two replies. The shared machine is B. Both the new and the old code appear in the evidence. Counting responders cannot tell you which code the application returned. A rule that trusts the first reply even after collecting both could choose 51.

Try the same names with B unreachable before the read. If A and C both answer, the intersection moves from B to A. Losing one machine has changed the route without changing the counting proof.

## 5. Trade-offs and misconceptions

- **The proof needs a fixed group.** A **sloppy quorum** may count substitutes from outside it. Suppose A and the substitute D confirm the write, and B and C answer the read before D has passed the change on. Two plus two is more than three, and still no machine is in both sets. There were four names, not three.
- **Overlap is not an answer.** B’s new code is among the replies. The reader still needs a rule for choosing between 51 and 52.
- **A reply needs a meaning.** Does “confirmed” mean stored on disk? Can a fresh query already see it?
- **Higher thresholds cost progress.** With `W` = 3 of 3, one stopped machine blocks every write.

The next Lesson looks at the order of the calls, to test what a driver really saw.

**Choosing W and R.** A larger `W` makes writes slower and less able to proceed when machines are down, and lets reads ask fewer. A larger `R` does the same the other way round. With three copies, `W = 2` and `R = 2` let both reads and writes continue with one machine missing.

## 6. Knowledge Check

1. With six fixed copies and four write acknowledgements, what is the smallest read threshold guaranteeing overlap? Show why one fewer fails.
2. Five machines hold a code. Four confirm a write and three answer a read. What is the smallest possible number of shared machines? Give names that achieve it.
3. With only A reachable in the original three-machine group, what can finish under the stated thresholds? How would allowing an outsider change your proof?

## 7. Micro-exercise

Draw four machines and choose two write responders and three read responders. Mark their intersection. Replace one responder with an outsider and try to make the sets disjoint. Explain which part of the original proof you changed.

## 8. Feedback and correction

Send your sets and answers with `READY`. The instructor checks which machines were eligible, whether each responder was counted once and what the intersection proves. Revisit any answer that infers the returned code from membership alone.
