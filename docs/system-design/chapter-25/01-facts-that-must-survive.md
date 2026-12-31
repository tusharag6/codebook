---
sidebar_label: "01 · Facts that must survive"
mdx:
  format: md
---

# Lesson 01 — Which facts must survive the rush?

> **Chapter 25** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Last spring PulseShop gave away 500 sign-up vouchers at noon. By 12:01 the page was slow, 512 vouchers existed and nine accounts held two each. The dashboard was green because 99.4% of requests had succeeded. The meeting that followed argued about a faster cache. Nobody had written down what "correct" meant, so nobody could say which bug came first.

A **voucher** here is a code worth money, and only 500 were meant to exist. So 12 extra ones are money that PulseShop did not plan to give away. A **flash sale** is such a short offer that very many people arrive at the same moment.

## 2. Why write the facts before the design?

You have built every part of a flash sale already. The Capstone asks something new: put the parts together and show that the whole is right. That is impossible while "right" is a feeling.

It is like a choir in which every singer knows their own line. That does not yet show that the song sounds right when they sing together.

The **Capstone** is this Chapter's final project, in which you combine what you built earlier. A **business brief** is the plain description of what the owner wants.

A business brief mixes three kinds of sentence. They need different treatment.

| Kind | Meaning | Voucher example | If it fails |
| --- | --- | --- | --- |
| **Invariant** | Must be true at every moment you could look | At most 500 vouchers exist | One failure is a bug |
| **Deadline** | May be false for a while, then must become true | Every winner gets an email within 10 minutes | Late once the time has passed |
| **Target** | True for most requests | 99% of answers arrive within 400 ms | Missed by degree |

A target can bend during a bad minute. An invariant cannot. When a fault forces a choice, this table tells you what to give up.

For example, if the mail company is down, winners' emails can be late (the deadline slips) and the shop can stay slow (the target is missed). Handing out voucher 501 is still not allowed.

## 3. From a sentence to a check

A useful invariant has three pieces.

1. **A record that decides.** Name the one place whose content settles the question. For vouchers it is the `vouchers` table in the database. A page, a cache and a log can all repeat the number, and all of them can be wrong.
2. **A statement over that record.** "Do not give away too many" is a wish. "The number of rows in `vouchers` is at most 500" is a statement a program can test.
3. **A moment of truth.** Name the single write that could break it. For vouchers it is the insert of a row. If two different writes could break it, you have two places to protect.

Some rules compare two records that nobody updates together. "Every saved voucher has been mailed" compares your table with the mail company's list. During the gap between two separate writes such a rule is briefly false even in a healthy system. So it is a deadline and not an invariant. Say who repairs a difference, or you will chase alarms that mean nothing.

For example, your table gets the row at 12:00:00.000 and the mail company records the letter at 12:00:00.300. For those 300 ms the two lists disagree and nothing is wrong.

Assumption behind all of this: the deciding record itself is durable. If the database can lose an acknowledged write, for example after moving to a copy that was behind, the check can pass on a history that never happened. Say which failures you include.

**Durable**, as before, means that a saved change survives a crash. An **acknowledged** write is one for which the database has already answered "done".

## 4. Worked example: the voucher brief

The product owner writes: "First come, first served, 500 vouchers, one each, winners get an email. It must feel instant."

| Sentence | Rewritten | Kind | Who decides | Write to protect |
| --- | --- | --- | --- | --- |
| 500 vouchers | `count(vouchers) <= 500` | Invariant | `vouchers` table | Insert |
| One each | No `account_id` appears twice | Invariant | `vouchers` table | Insert |
| Winners get an email | Within 10 min the mail company has accepted a mail for each row | Deadline | Table plus mail company | Two separate writes |
| Feels instant | 99% of answers within 400 ms | Target | Load test | None |
| First come, first served | Unclear | Question | Nobody yet | Unknown |

A task that says "send this again" helps to repair a late email. It does not count as an email.

The last row matters most. With several app instances, "first" has no obvious meaning. Is it the first click, the first arrival or the first insert? The team asked, and learned that rough fairness was fine. That one answer removed a global ordering requirement that nobody needed.

A **global ordering requirement** would mean that every app instance must agree on who came first, one buyer at a time. That is expensive, and here nobody needed it.

**Order of work.** The table also tells you what to build first. Protect the invariants at the deciding write, with nothing in front of it, and test that alone. Next add what keeps deadlines, then what protects capacity, and last what makes it fast. After each step run the same invariant checks again. If an invariant breaks after you add a cache, the cache's arrival broke it.

Imagine building all the parts first and testing at the end. A broken rule could then come from any of them. With one part added at a time, the suspect is the part you just added.

![Four building steps from left to right: the deciding write, then deadlines, then capacity, then speed. After every step the same invariant checks run again.](../figures/25-01-order-of-work.svg "Every step adds a part. The blue checks never change, so the first red one names the step that broke the rule.")

A layer in front of the deciding write also changes which requests reach it, and how many at once. Had the team worked in that order, the nine double vouchers would have appeared in the first test, before a cache existed.

## 5. Trade-offs and misconceptions

- **"All requirements are equally important."** Then a fault decides for you. Rank them while it is quiet.
- **"The success rate shows correctness."** 512 vouchers were 512 successful requests.
- **"More invariants are safer."** Each one costs coordination at some write. Demanding an exact public counter at every instant can cost more than the sale earns. Ask who is harmed when a fact is briefly wrong.
- **"A unit test proves an invariant."** It proves it for the order of events you thought of. You will also check it while copies, delays and faults happen in orders you did not choose.
- **"The invariant belongs in the web code."** Two instances of that code can both be right about what they saw and still break the rule together.

## 6. Knowledge Check

1. "A shopper never sees more vouchers on the page than remain." Would you accept this as an invariant? Say who is harmed when it is false, what it would cost, and how you would rewrite it.
2. The mail company accepts a message, then your process stops before noting it. Which row of the worked example is affected, and which observation would count as a real failure?
3. A colleague builds the cache first because it is the easy part. Name one bug that this order would hide and explain how it hides it.

## 7. Micro-exercise

Read the capacity packet in DESIGN.md. Turn its business rules into your own five-column table like the one in section 4. Include at least three invariants, one deadline and one target. Mark every sentence that is really a question for the product owner.

## 8. Feedback and correction

Submit your table and answers with `READY`. The instructor will look for a named deciding record in each row and for statements a program could test. Rewrite any row that could be argued about after the sale, and keep the table for your proposal in Milestone 1.
