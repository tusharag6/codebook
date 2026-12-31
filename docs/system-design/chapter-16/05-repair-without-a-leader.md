---
sidebar_label: "05 · Repair without a leader"
mdx:
  format: md
---

# Lesson 05 — Optional: who repairs the copies when nobody is in charge?

> **Chapter 16** · **Phase 1** · **Optional, the Tasks do not need it** · **Estimated time**: 25 min

## 1. The mug that came back

A buyer removes a mug from her PulseShop wish list. The next morning the mug is back, between a lamp and a book that she did want. She removes it again and writes to support: "Is somebody else using my account?"

Nobody is. The wish list lives on three machines, A, B and C, and each of them accepts changes. For four minutes last night, A could not reach the others.

This Lesson is optional. It shows what a system must do when no single machine is in charge of the order of changes.

## 2. What did the leader do for you?

With one leader, three questions have easy answers. Which change came first? Ask its log. What is a follower missing? Everything after its position in the log. Which machines belong to the group? The leader knows who follows it.

Some stores have no leader, so that every machine can take a write even when others are away. Amazon described such a store, Dynamo, in 2007. It took changes for shopping carts that must never be refused.

A **store** here means a system that keeps data. It is a database, not a shop.

The three questions are still there. Without a leader, the copies must answer them by comparing notes: compare histories, compare contents, and pass on news.

## 3. Compare histories: is one version newer, or are there two?

Chapter 14 called two edits concurrent when neither author had seen the other. Now the machines have to detect that by themselves.

Attach a small list to every version: how many changes each machine has made to it. `[A2, B1]` means two changes through A and one through B. A change adds 1 for the machine that takes it, starting from the list that the author had read. If the author had read several versions, start from the largest number for each machine. Such a list is a **version vector**.

Read `[A2, B1]` as a tally: "this version contains two changes made through A and one through B".

To compare two of them, look at each machine separately. A machine that is not listed counts as 0.

**An example.** Compare `[A3, B2]` with `[A1, B1]`. For A, 3 is larger than 1. For B, 2 is larger than 1. So the first includes everything in the second, and the second can be dropped.

- All numbers in X are at least as large as in Y: X includes Y. Drop Y.
- X is larger for one machine and Y for another: they are concurrent. Keep both.

**The wish list. Theoretical estimate.** The link to A breaks after the first row.

| Step | Change | Read before | Stored as |
| --- | --- | --- | --- |
| 1 | List is created through A, copied to B and C | nothing | {mug} `[A1]` |
| 2 | Phone adds a lamp through A | `[A1]` | {mug, lamp} `[A2]` |
| 3 | Tablet removes the mug and adds a book, through B | `[A1]` | {book} `[A1, B1]` |
| 4 | The link is back. Compare `[A2]` with `[A1, B1]` | | Two versions |
| 5 | The app reads both, joins the lists and saves through A | both | {mug, lamp, book} `[A3, B1]` |

![Version A1 splits into A2 with mug and lamp and A1 B1 with book only. Both lead to A3 B1 with mug, lamp and book.](../figures/16-05-versions.svg "The numbers show that two histories exist. They do not show that the mug was removed on purpose.")

At step 4, A is ahead by one and B is ahead by one, so neither version includes the other. The numbers did their job and lost nothing. The *joining rule* brought back the mug, because a missing item looks the same as an item that was never there. The Dynamo paper describes this effect: a deleted item can return.

## 4. Compare contents, then pass on news

**Find what differs.** A copy that was away may have missed changes that nobody reads again for months. Sending every record to compare it would be slow.

So each machine calculates a hash for each group of records, then a hash of each pair of hashes, and so on up to one hash at the top. This is a **Merkle tree**. If two machines have the same top hash, their contents match. If not, they compare the two hashes below, and follow only the side that differs.

A **hash**, as in earlier Chapters, is a short number computed from data. Equal data gives an equal hash, so two machines can compare a few short numbers in place of all the records. A different record almost always changes the hash.

![Two trees with eight groups of records at the bottom. The top hashes differ, then only the right half differs, then one quarter, then group 6.](../figures/16-05-merkle.svg "Orange is where the two machines disagree. The three blue branches match, so nobody looks below them.")

**Theoretical estimate.** With 1,024 groups there are 10 levels below the top. For one differing group, each machine sends 1 + 10 × 2 = 21 hashes and not 1,024. Then only that group's records travel. The tree says *where* the copies differ. It does not say which one is right. For that you need the versions.

**Learn who is there.** In a **gossip protocol**, each machine contacts another one every second or so and they exchange what they know: who belongs to the group, and how recently each one was heard. What one machine knows then spreads through the others. If the number that know doubles each round, all of 1,024 machines know after 10 rounds. That is the best case, because later contacts often reach machines that already know.

Gossip is news and not proof. "I have not heard from C" can still mean that only the path to C is broken, as in Chapter 14, Lesson 02.

## 5. Trade-offs and misconceptions

- **Two names, often mixed up.** The Dynamo paper says **vector clock**. Many authors use that name for ordering *events* in different processes, and version vector for comparing *copies of data*. The lists look alike. Here you compare copies.
- **"Every store like this keeps both versions."** Cassandra took many ideas from Dynamo, but not this one. It stamps every change with a time, and the latest wins. That is simpler, and it can lose an edit when clocks disagree.
- **"DynamoDB works like the Dynamo paper."** The names are similar and the designs are not. Inside one region, each part of a DynamoDB table has a leader, chosen by a majority.
- **Keeping both versions moves the work.** Now the application has to join them, and only the application knows what a wish list means. For the last unit in stock no joining rule helps.
- **This simple list has a blind spot.** Two devices read `[A1]`, and both send a change through A. Both results would be called `[A2]`, with different contents. So a machine must check whether the author had read its newest version. If not, it keeps both and marks them as different.
- **A deletion needs a record of its own.** Without one, an old copy can bring the item back. That record must be kept until every copy has seen it.

**What to remember.** Version vectors tell you that two versions diverged, Merkle trees tell you where two copies differ and gossip spreads news about who is in the group. None of them decides what the correct data is. That remains a rule of the application.

## 6. Knowledge Check

1. Compare `[A3, B1]` with `[A2, B4]`, then `[A4, B2]` with `[A4, B1]`. For each pair, say whether one can be dropped.
2. Two machines compare 4,096 groups and exactly one differs. How many hashes does each send? How many if nothing differs?
3. Machine D has not heard from C for 20 seconds. Then E tells D that it heard from C one second ago. What should D believe about C, and what about its own link to C?

## 7. Micro-exercise

Extend the trace after step 5, when A, B and C all hold `[A3, B1]`. A laptop has read that version and removes the mug through C, while the phone, which has also read it, adds a pen through B. Write both new versions with their lists of numbers, decide whether they are concurrent, and join them so that the mug stays away. Say what extra fact had to be stored to make that possible.

## 8. Feedback and correction

Send the trace and your answers if you did this Lesson. The instructor will change one number in a list and ask which version may be dropped. Correct any answer that uses the size of a number, or a clock, to decide who was right.
