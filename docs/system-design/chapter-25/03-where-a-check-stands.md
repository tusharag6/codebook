---
sidebar_label: "03 · Where a check stands"
mdx:
  format: md
---

# Lesson 03 — What does this part hide from the next one?

> **Chapter 25** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

During a small sale one shopper paid, lost the reply in a tunnel and pressed Buy again. The page said "too many requests". They complained that the shop took their money and refused to say for what. Another shopper saw "sold out" while eleven units were free. The cache, the allowance and the repeat check had each passed all their tests that morning. The **allowance** is the rate limiter of Chapter 07. The **repeat check** is the store of remembered answers from Chapter 08.

All three parts are things that stand in front of the record of stock and orders. Each one can answer or refuse a shopper before that record is ever asked.

## 2. Why does position change a promise?

Each part you built makes a promise about **the requests that reach it**. A repeat check promises the same answer for the same request. It cannot keep that promise for a request that was turned away one step earlier.

For example, airport security checks bags and the gate checks boarding passes. If security turns somebody away by mistake, the gate's promise to let every ticket holder board is never even tested.

So a combined system has rules that no single part owns. They come from the order of the parts. Unit tests do not see them, because a unit test starts where the part starts.

Two words you need again here. An **idempotency key** is a text the buyer's page creates once per purchase and sends with every copy of it. **Stale** means a stored copy no longer matches the record it came from.

## 3. Three questions for each pair

Put two neighbouring parts side by side, A in front of B, and ask:

"In front of" means earlier in the path of a request. If A is in front of B, every request meets A first, and B sees only what A lets through.

1. **What can A stop?** List the requests that never reach B. Is any of them one that B had promised to handle?
2. **What does A answer by itself?** Such an answer carries A's knowledge, which may be older or poorer than B's. Is that good enough for *this* answer?
3. **What does A spend?** An allowance, a slot, a delivery attempt or a lock. Does the request still pay when B then refuses it or turns out to be broken?

A **slot** is one of a fixed number of places for work in progress. A **lock** stops others from changing the same record. A **delivery attempt** is one of the limited times a queue will hand out a message.

The second question depends on the answer, not only on the data. A stored stock number may be fine for a page that says "only a few left". The same number may be unacceptable when it takes a sale away from someone. Judge "yes" and "no" separately, because the harm differs.

A wrong "yes" promises goods that do not exist. A wrong "no" sends away a buyer who could have had them.

The limit of this method: it finds problems between neighbours. A problem that needs three parts and an unlucky delay can slip through. That is why you also run the whole system under random faults.

## 4. Two traces

**Trace A. A stored number in front of the stock record.** All figures are invented. The cache keeps a number for 5 seconds. Three units are left when it is stored.

```text
time    cache says   record says   event
0.0 s   3            3             cache stores 3
0.1 s   3            3             40 shoppers read "3 left"
0.4 s   3            0             3 purchases succeed
0.5 s   3            0             the other 37 shoppers press Buy
5.0 s   0            0             cache stores 0
6.0 s   0            2             two unpaid holds end, 2 units return
6.5 s   0            2             a shopper presses Buy
```

In this trace the **record** is the database row that decides how many units exist, and the **cache** holds a copy of that number. An **unpaid hold** is stock set aside for a shopper who has not paid. When its time runs out, the units return.

Look at 0.5 s. If the number in the cache may say yes, 37 sales have no unit behind them. If the record gets the last word, all 37 are refused correctly. The stale number then cost some wasted work and no wrong promise.

**Why 37.** Forty shoppers saw "3 left". Three of them bought, so `40 − 3 = 37` press Buy on stock that is gone.

Look at 6.5 s. If the number may say no by itself, a real unit is refused. That lasts until the stored number ends. Whether it is acceptable is a business decision about a few seconds of lost sales against a crowd reaching the database. Nobody made that decision in the incident. The position of the cache made it for them.

![The record falls from 3 units to 0 at 0.4 seconds and returns to 2 at 6. The cached number stays at 3 until 5 seconds and then shows 0.](../figures/25-03-stale-both-ways.svg "Dashed orange is the cache, blue is the record. First the cache promises units that are gone. Later it denies units that are back.")

**Trace B. An allowance in front of the repeat check.** Each shopper may make 2 purchase calls per 10 s.

```text
time    call           allowance left   result
0.0 s   key K7         1                order 118 accepted, reply lost
1.2 s   key K7 again   0                "order 118", reply lost again
2.5 s   key K7 again   refused          "too many requests"
```

The third call was harmless. It would have created nothing. Yet the shopper most in need of an answer is the one who got none. The allowance was meant for people making many purchases, and it counted copies of one.

The repeat check would have recognised key K7 and returned "order 118". It never saw the call, because the allowance in front of it said no first.

Moving the allowance behind the repeat check has a cost as well. Now every copy reaches the store that remembers answers, and nothing limits how often. Somebody sending the same key a thousand times per second becomes that store's problem. Neither order is free. You choose which harm you prefer and what protects the part that is now in front.

## 5. Trade-offs and misconceptions

- **"Cheap checks go first."** Cost is one reason for an order. What the check hides from the next one is another, and it is easier to forget.
- **"The cache only makes it faster."** It does so while it repeats a fact. When it answers alone, it takes part in the decision.
- **"A shorter lifetime fixes staleness."** It makes the wrong period shorter and the load on the record higher. It never reaches zero.
- **"All parts pass, so the system passes."** Every failure in this Lesson happened with correct parts.
- **"One perfect order exists."** It depends on which wrong answer hurts more. Two teams with different businesses can both be right.

Also ask what happens when A is *missing*. If the store behind an allowance is unreachable, one choice lets everyone in and the other lets nobody in. Decide per part. A shop may accept unlimited reading for a minute and still refuse to sell without its record.

## 6. Knowledge Check

1. In Trace A, change the lifetime from 5 s to 0.5 s. Which of the two problems becomes smaller, which other quantity grows, and does either problem disappear?
2. A shopper's call spends one allowance, then the stock record is unreachable and the answer is "try again". Use the third question of section 3. What does the shopper experience after two such calls in Trace B's settings?
3. Your colleague proposes a rule: "a stored zero may refuse, a stored positive number may never accept". Which harm does this rule accept and which does it prevent?

## 7. Micro-exercise

List the parts a purchase passes in your own proposal in order, then answer the three questions from section 3 for every neighbouring pair and mark the pair whose order you would find hardest to defend.

## 8. Feedback and correction

Submit the list and answers with `READY`. The instructor will pick one pair, reverse it and ask who is harmed. Correct any pair where a part promises something about requests it never sees, then record the change in your proposal as a revision and keep the first version visible.
