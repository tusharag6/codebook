---
sidebar_label: "04 · Guesses that can lose"
mdx:
  format: md
---

# Lesson 04 — Make guesses that can lose

> **Chapter 24** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

Checkout is slow at noon, every day. The team suspects the database and doubles its size. Noon is still slow. Somebody blames the network and changes a setting. On Thursday it is fast. Nobody knows why, so nobody knows whether it will come back on Friday.

Making a machine bigger is a change that can be paid for without understanding anything. When it does not help, the team has spent money and still cannot say what is slow.

## 2. Why do sensible people chase the wrong cause?

The team did not lack ideas. It never asked what its idea would look like if it were wrong. A busy database at noon fits "the database is the cause". It also fits "something else sends the database too much work". Evidence that fits both cannot choose between them.

Debugging is not collecting support for your favourite explanation. It is getting rid of explanations until one survives that you tried hard to break.

It is like searching for lost keys. Looking again in the place you already believe in feels productive. Ruling places out, one after another, gets you to the keys.

## 3. A loop with a way to be wrong

1. **State the symptom.** Say what a buyer sees, since when, how often and for whom. "The database is slow" is already a guess.
2. **Reproduce it**, or find the smallest situation that shows it.
3. **Write down several explanations.** For each, write a **prediction**, something you would see if it were true and would not see if another were true.
4. **Make the cheapest observation that separates them.** Often that is one log query, not a new system.
5. **Change one thing.** If you change three and it helps, you have learned very little.
6. **Keep the proof.** A **regression test** fails on the faulty code and passes on the repaired code, so the fault cannot return quietly.

A good symptom sentence reads like this: "Since 14:00, about 1 in 30 searches on phones shows results for a different word."

A doctor works this way. A useful test is one whose result would differ between the possible illnesses. A test that comes out the same for all of them tells the doctor nothing.

In production, stop the harm first. If a release started the trouble, undo it, save the evidence and investigate afterwards.

Some faults appear only sometimes because the order of events varies. JavaScript runs your code in one thread, yet at every `await` the function pauses and other code may run before it continues. Time passes in that gap, and the world may change. A test that waits "long enough" with a timer will sometimes miss it. It is better to control the order yourself.

A **thread** is one sequence of execution. A fault that depends on which of two events happens first is called a **race condition**.

```js
let finishA, finishB;
const a = new Promise((resolve) => (finishA = resolve));
const b = new Promise((resolve) => (finishB = resolve));
a.then((text) => console.log("shown:", text));
b.then((text) => console.log("shown:", text));
finishB("results for mug");
finishA("results for mu");
```

This prints the `mug` line first, every time. The test decided the order, not a clock.

**Reading the code.** A **promise** is JavaScript's object for a result that arrives later. `finishA` and `finishB` are the handles that complete the two promises. The test calls them itself, so it chooses which "reply" arrives first.

**Assumptions and limits.** Surviving your tests does not prove an explanation. It means you have not broken it yet. Large incidents often have several contributing causes, and removing one may be enough to hide the others.

## 4. The search box that shows the wrong results

**Theoretical example with synthetic times.** Sometimes the search box says "mug" and the page lists music posters. Reloading helps.

| Explanation | Prediction that could fail |
| --- | --- |
| The server returns wrong results for "mug" | Asking for "mug" directly is wrong too |
| A cache holds a wrong list | It stays wrong for minutes, for everyone |
| Two answers arrive in an unexpected order | It happens only after fast typing, and the older answer arrives last |

Asking the server directly for "mug" twenty times gives twenty correct lists. The first explanation loses. Two people type "mug" slowly and see correct pages in the same minute in which a third sees posters. The second loses. The third makes a prediction about order, so the team looks at one page's log.

**Reading the table and the result.** Each row is a guess together with something that would show it to be wrong. Two rows met evidence that they could not survive. The third had the same chance to fail and did not.

```text
  0 ms  typed "mu"    request 1 sent
 90 ms  typed "mug"   request 2 sent
140 ms  answer 2      page shows mugs
310 ms  answer 1      page shows music posters
```

The prediction held where it could have failed. The page displays whichever answer arrives last, and nobody ever decided that it should.

Request 1 took `310 − 0 = 310` ms and request 2 took `140 − 90 = 50` ms. The later request overtook the earlier one.

![Request 1 for mu runs from 0 to 310 milliseconds. Request 2 for mug runs from 90 to 140. The page shows mugs from 140 and music posters from 310.](../figures/24-04-late-answer.svg "Theoretical example. The older request ends last, and the page shows whatever ended last.")

Now the team can write a test that finishes request 2 before request 1 and expects mugs. It fails on today's page every time, not one time in thirty. They choose a repair only after that.

Notice what did not happen. Nobody made the server faster. Doing so would have made the fault rarer and harder to find.

## 5. Trade-offs and misconceptions

- **"It started after the release, so the release did it."** Good first suspicion, weak proof. Traffic, certificates and dates change too. Undoing the release is a useful test because it can fail.
- **"I cannot reproduce it, so it is gone."** You have learned only that your attempt lacked something, such as load, old data or two people at once.
- **Added log lines change the timing.** They can make an order-dependent fault disappear. Record first, then control the order in a test.
- **A repair without an explanation is a coincidence you have shipped.** Sometimes you must ship it to stop the harm. Write down that the cause is still open.
- **A test can pass for the wrong reason.** Run it against the faulty code and see it fail before you trust it.

## 6. Knowledge Check

1. For the noon slowdown write two explanations other than the database's size. Give each a prediction that would be false if the other were true.
2. The team doubled the database and noon stayed slow. State exactly what that observation rules out and what it does not.
3. A colleague's test passes on the repaired code. They never ran it on the old code. Describe a test that would pass on both and explain why it is worthless here.
4. Suppose the page ignored every answer that arrives more than 200 ms after its request. Use the times above to decide whether the fault is gone, and find times that break this repair.

## 7. Micro-exercise

Recall a fault you once fixed, then write its symptom without naming a cause, two explanations you could have separated with one observation, and what that observation would have been.

## 8. Feedback and correction

Send your example and answers with `READY`. The instructor will look for a prediction that could have proved you wrong and will offer a third explanation that fits the same evidence.
