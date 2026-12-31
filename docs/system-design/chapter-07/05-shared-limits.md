---
sidebar_label: "05 · Shared limits"
mdx:
  format: md
---

# Lesson 05 — One limit, many servers

> **Chapter 07** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

The limiter works on a laptop: 20 requests per 10 seconds. In production PulseShop runs six app servers, and a partner gets 118 through. An engineer moves the counts into one shared store. The number falls to about 23, but never to 20. On Friday the store restarts, and for a minute nobody can check out at all.

## 2. Why does counting get harder?

Picture six ticket sellers for one show with 20 seats. If each keeps a private tally, each may sell 20. If they share one blackboard, two can read "19 sold" at the same moment and both sell the last seat.

Inside one JavaScript program, a check and an update with no pause between them finish before any other request runs. Put an `await` between them and another request can run in the gap. Six separate programs have this problem all the time. Either each keeps its own count and none sees the whole picture, or they share one count and get in each other's way. The incident shows both, and then a third problem: the shared count can disappear.

## 3. Where the count can live

| Place | You gain | You pay |
| --- | --- | --- |
| Memory of each server | No network call and no shared failure | Up to N times the limit with N servers. Counts vanish on restart. |
| One shared store | One view of each caller | A round trip per request, and a new part that can fail |
| Local counts, synchronised now and then | Fast decisions | Extra requests pass between two updates |

With six separate counts, up to 6 × 20 = 120 requests can pass. That explains the 118.

![On the left, six servers each keep their own count with a limit of 20, so up to 120 requests pass. On the right, six servers share one count, so the limit is 20, but every request needs that one store.](../figures/07-05-places.svg "Left: fast, and six times too generous. Right: one true number, and one thing that everybody now depends on.")

Giving each server a sixth of the limit is tempting. Twenty does not divide by six, so some get 3 and some 4. It also works only if every caller's requests spread evenly over the servers. A caller whose connection stays on one server gets 3 instead of 20.

## 4. Two servers read the same number

**Illustrative trace.** The count now lives in a shared store. Each server reads it, decides and writes back. The limit is 20.

| Step | Server A | Server B | Stored |
| ---: | --- | --- | ---: |
| 1 | reads 19 | | 19 |
| 2 | | reads 19 | 19 |
| 3 | 19 is below 20, allows | | 19 |
| 4 | | 19 is below 20, allows | 19 |
| 5 | writes 20 | | 20 |
| 6 | | writes 20 | 20 |

Two requests passed and the count rose by one. This is a **race condition**: the result depends on whose steps happen first. It explains the 23. Slower networks widen the gap between reading and writing.

The same race fits inside one JavaScript program, with a made-up voucher that only one person may use:

```ts
const left = await readLeft(); // both requests read 1
if (left > 0) {
  await saveLeft(left - 1);    // both write 0
  give();                      // two people get the voucher
}
```

Each `await` is a pause in which the other request can run.

![Server A reads 19 from the shared count. Server B reads 19 as well. Both decide that 19 is below 20 and allow their request. Both write 20.](../figures/07-05-race.svg "B reads before A writes, so B decides with a number that is about to be wrong.")

The repair is an **atomic** operation: no other caller can act halfway through it. The store must do the whole decision in one step. Many stores can add one and return the new value atomically:

```text
A: add 1  ->  20        20 is within the limit, allow
B: add 1  ->  21        21 is above the limit, refuse
```

This counter counts every attempt, refused ones included, so it can rise above 20. Lesson 02 used a different rule that counts only allowed requests. Both need protection against overlap; to count only allowed requests in a shared store, the check and the increase must run together as one step.

Redis, a store that keeps its data in memory, can also run a small script as one step: no other caller's command runs in the middle of it. Watch for new gaps. Adding one and setting an expiry in two separate calls is such a gap. If the server dies in between, that count may never expire, so it stays in memory and may keep counting against the caller.

**Where the model breaks.** Atomic in one store does not mean exact everywhere. Stores often keep a copy on a second machine. If that machine takes over before it has received the latest counts, some of them are gone. If a store runs out of memory, it may delete counts, and those callers start fresh.

Atomic here is about **other callers**: none can slip in halfway. Whether earlier changes are undone when a later action fails is a separate promise, so check what your store gives. "Add one and tell me the new value" is atomic in many stores. "Read, think, then write" is three separate steps, even when the code is three lines in a row.

## 5. Trade-offs and misconceptions

Decide what happens when the store does not answer. **Fail open** allows requests without counting. Customers can buy, but protection is missing, perhaps at a bad moment. **Fail closed** refuses them. That turned a store restart into Friday's checkout outage.

Decide this per operation, and put a short timeout (Chapter 03, Lesson 05) on the call in either case. Without one, each request waits for a store that is gone. By the rule from Chapter 03, Lesson 04, the number waiting is about requests per second × seconds each waits. Those waiting requests can fill the server even though the limiter was meant to protect it.

| Situation | Question to ask |
| --- | --- |
| Product search | What is worse, too much load for a minute or an empty shop? |
| Password attempts | How many guesses fit into the time the store is away? |

A simple local limit as a fallback often beats both extremes.

- **Exact is rarely necessary.** For fairness, 21 instead of 20 harms nobody. For a paid quota, agree on how much error you accept.
- **Servers disagree about the time.** If each uses its own clock, they can place one request in different windows. Letting the store supply the time avoids that.
- **One busy caller can overload one machine.** All its requests change the same count, and adding stores does not split a single key.
- **The limiter runs before every request.** Its delay is added to all of them, including the ones it allows.

## 6. Knowledge Check

1. In the trace, a third server also reads 19 at step 2 and then behaves like B. How many requests pass, and what does the store say at the end? What would three atomic additions return?
2. The store hangs and answers nothing. PulseShop receives a steady 300 requests per second, and each makes one store call. Once the first timeouts have begun, how many requests are waiting on average with a timeout of 1 second, and with 20 ms?
3. The shared store is away for 30 seconds. State what you choose for product search and for sign-in, and who suffers in each case.

## 7. Micro-exercise

A library runs four servers with a quota of 15 downloads per account in each clock minute. Compare four separate counts with one reliable shared atomic count. For each, give the most that can pass in a minute with no restart, and with exactly one app server restarting halfway through. State your assumption about the shared store, and the size of error at which you would accept the simpler design.

## 8. Feedback and correction

Send your comparison and answers with `READY`. The instructor will restart one machine in your design and ask which callers notice. Correct any answer that calls a shared count exact without saying how it is updated.
