---
sidebar_label: "05 · Testing a crash"
mdx:
  format: md
---

# Lesson 05 — Pulling the plug 37,500 times

> **Chapter 26** · **Phase 1** · **Estimated time**: 20 min

## 1. An afternoon with a power cable

Tomas wants to know whether the new log survives a power cut. He takes an old laptop without a battery, starts the store with one new setting per minute, and pulls the plug. After 20 rounds the afternoon is over. All were fine.

Ines asks one question: "And how often did you hit it?"

A record is in danger from the start of `write` until `fsync` answers. That was about 1.6 ms in Lesson 01. One minute has 60,000 ms, and 60,000 / 1.6 = 37,500. So on average he must pull the plug 37,500 times to hit the dangerous moment **once**. This is a **theoretical estimate**. A customer with 400 servers will find the error before Tomas does.

## 2. First say what is right

A test needs to know which result is wrong. After a power cut, more than one result is right, so "the file looks like this" does not work. Go back to the promises:

- Everything that was called safe must be there. Otherwise the word was a lie.
- Something that was added, but not yet called safe, may be there or not. Nobody was promised anything.
- What is there must be exactly what was added, in the same order and without a hole.

So the check has three numbers:

```text
records called safe  ≤  records found  ≤  records added
```

and the records that are found must be the first ones. This rule fits every accident, at every moment.

## 3. A disk that you can switch off

Now you need an accident at an exact moment, thousands of times. A real disk cannot do that. Put something else in its place.

The log never calls `pwrite` or `fsync` itself. It gets a struct with five functions: `read`, `write`, `sync`, `cut` and `close`. A member of a struct can hold a function, in the same way as `qsort` received one from you in Chapter 04. In the real program these functions talk to a file. In the test they belong to a **fake disk**, made of memory. The log cannot tell the difference.

The fake disk behaves worse than most real ones:

- It keeps the safe bytes apart from everything that came later.
- It cuts each `write` into sectors and remembers them as single pieces.
- A `sync` with a good answer makes all pieces safe.
- It can switch off the power **during** any call. Then the test builds a new disk from the safe bytes and any selection of the pieces, also with half a sector, or with a length whose bytes are missing.
- It can let a call fail with an error.

![Calls flow from the log to the fake disk, which holds safe bytes and two loose pieces. After the power cut, four different disks are possible: with neither piece, with only the first, with only the second, and with both. The log is opened on each of them and the rule is checked.](../figures/26-05-fake.svg "One power cut, and several disks that you could find afterwards. The test tries them all.")

The test is then a loop. Switch off during call 1, try every possible disk, open the log on each, check the rule. Then call 2, and so on, until the work ends without a power cut. After that, **no moment is left over**. This is different from 20 good afternoons. SQLite, a widely used database, is tested in this way too.

**An example.** Two records are added, then comes `sync`. Each record is one piece. The power fails during the `sync`, so two pieces are loose: 2 × 2 = 4 disks.

| On the disk | The log shows | Safe ≤ found ≤ added |
| --- | --- | --- |
| neither piece | nothing | 0 ≤ 0 ≤ 2 |
| the first | record 1 | 0 ≤ 1 ≤ 2 |
| only the second | nothing, because a hole stands before it | 0 ≤ 0 ≤ 2 |
| both | records 1 and 2 | 0 ≤ 2 ≤ 2 |

All four are right. That `sync` had not answered yet, so nothing was promised.

## 4. Several records, one sync

Look at the table again: it allows two records with one `sync`. The rule does not ask for one `sync` per record. It only asks that you say "safe" **after** it.

That is useful, because `fsync` is expensive, and its price hardly depends on the number of small records. If 10 records share one, each pays 1.6 ms / 10 = 0.16 ms. This is called **group commit**. Databases do it when many people save at the same moment: write all records, call `fsync` once, then answer everybody.

The price is waiting. The first of the ten gets no answer until the tenth has been written. If the program says "safe" before the shared `sync`, it has become faster by breaking the promise.

## 5. Trade-offs and misconceptions

- **"The fake disk proves that my log is correct."** It proves it for the accidents that the fake disk knows, and for the records of this test. A disk that says 0 and forgets everything is not one of them.
- **"Then I do not need a real test."** You do. The test with the fake disk never uses the functions for the real file. So your Tasks also contain `kill -9` against the real kernel.
- **"All selections" is not always possible.** Each loose piece doubles their number. 10 pieces give 1,024 disks, and 40 give more than a trillion. Then a test takes some of them, and always the special ones: none, all, and each single one missing.
- **"One `fsync` per second is the same as group commit."** With it, a program answers at once and saves later. It can lose one second of answers that it has given. Redis offers this as a setting. It is a different promise, and it can be a good one if everybody knows it.

**Limit.** A test of this kind checks the promise that you have written down. If you wrote the wrong promise, it passes.

## 6. Knowledge Check

1. A program adds 5 records and gets a good answer from `sync` after the third. The power fails during the `write` of number 5. For each of these results say whether it is right, and which rule it breaks if not: records 1 to 2, records 1 to 3, records 1 to 4, records 1, 2, 3 and 5.
2. Three records are written, each one crosses the border of a sector, and the power fails during the shared `sync`. How many selections of pieces exist? In how many of them does the log show all three records?
3. 2,000 values per second arrive, and one `fsync` needs 1.6 ms. How many records must at least share one, if `fsync` may take up half of the time? How long does the first value of a group wait at this rate?

## 7. Micro-exercise

Your `cp` from Chapter 06 shall print `copied` when the copy of a **new** file is safe. Write the promise as a rule in one or two sentences: what may be found after a power cut before the word, and what after it. Then list the calls of `cp` in order, and add the ones that are missing. Make a table with one row per call: the power fails during this call, and the worst thing that can be found. A good answer has at least five rows, uses the word "safe" only after the right call, and has one row in which the folder matters.

## 8. Feedback and correction

Send your rule and the table with `READY`. The instructor will switch off the power at one of your rows and choose the worst selection of pieces. If you wrote "the copy is there" in a row before the last `fsync`, name the call that has promised it.
