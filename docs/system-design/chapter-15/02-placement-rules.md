---
sidebar_label: "02 · Placement rules"
mdx:
  format: md
---

# Lesson 02 — Where should a request go?

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

Support enters seller 407 in the PulseShop console. The old tool asked one database for all that seller’s returns. The new tool asks every database, even though each return has exactly one owner. Adding a machine made every search send another request.

You are given the seller number before sending the query. What else would you need to know to send it to the right place on the first try?

A search that asks every database is not wrong, only expensive. It is what you are left with when the caller cannot tell where the answer lives.

## 2. Why a routing rule must work twice

The code recording a return and the code reading it tomorrow must agree about where it lives. Simply picking the least busy database each time could send the read somewhere else. Even if the original choice was excellent, you need a way to reproduce or recover that decision.

Call the collection of possible key values the **key space**. Assume each seller has a permanent integer identifier and each seller’s returns stay together. A placement rule assigns each valid identifier to exactly one current owner. We ignore copies in this Lesson. A read that knows only the return number may be a different problem if it doesn’t reveal the seller.

## 3. Three ways to find the owner

| Rule | How it finds the owner | Good at | Weak at |
| --- | --- | --- | --- |
| **Range placement** | Neighbouring keys stay together. Each owner has an interval | Asking for a row of nearby keys | New, ever larger IDs all arrive at the last owner |
| **Hash placement** | A repeatable calculation turns the key into a number, and the number decides | Spreading neighbours apart | Asking for an interval, because it is scattered |
| **Directory placement** | A stored list names the owner of each key or group | Moving one seller without touching the others | The list must be reachable, kept correct and looked up |

In everyday terms: range placement is an encyclopedia split into volumes A to F, G to M and so on. Hash placement deals cards to players by a fixed calculation. A directory is the list at a building's front desk that says which office each company is in.

Each rule has one detail that people get wrong.

- **Ranges need a rule for the edges.** `[200, 400)` includes 200 and excludes 400. The next interval starts with exactly 400. So every key has one owner, and none has two.
- **Hashes need the same input everywhere.** If one program hashes the text “407” and another hashes the number 407, they can get different owners.
- **Directories get copied.** A program may keep a local copy of the list to save a lookup. During a move that copy is out of date. Decide how the wrong request is noticed.

All three need to know the current owners. All three also need an answer for the moment when the right owner cannot be reached.

**How to choose.** If you often ask for keys in a row, such as one day's orders, ranges keep them together. If writes arrive in key order and would all hit one end, hashing spreads them. If a few large sellers need to be placed by hand, a directory lets you move them one at a time.

## 4. Trace a point and an interval

**Theoretical estimate.** Use synthetic seller numbers 0 through 599 and owners A, B and C. A **point lookup** asks for one exact key. The following are three alternative layouts of the same records. The hash outputs are given as a fixture, so no hash calculation is needed.

| Seller | Range owner | Owner from hash | Directory entry |
| --- | --- | --- | --- |
| 398 | B | C | A |
| 399 | B | A | A |
| 400 | C | B | A |
| 401 | C | C | B |
| 407 | C | A | B |

For ranges, A owns 0 through 199, B owns 200 through 399 and C owns the remainder. For seller 407 each policy identifies one data owner. The directory policy might require an extra request to learn that owner.

**Using each rule for seller 401.** Range: 401 lies between 400 and 599, so C. Hash: the given result is C. Directory: look up 401 in the stored list, which says B. The three layouts are alternatives, so they need not agree with each other.

For the inclusive interval 398 through 401, the range policy needs B and C. The supplied hash placements touch all three. The listed directory entries need A and B. These counts describe distinct data destinations if each can answer for several keys in one request. Counting the actual messages also requires knowing whether the caller groups requests and whether it needs remote routing information.

![The owners of sellers 398, 399, 400, 401 and 407 under three rules. Range: B, B, C, C, C. Hash: C, A, B, C, A. Directory: A, A, A, B, B.](../figures/15-02-interval.svg "Each colour is one owner. Count the colours inside the dashed box to see how many machines the interval 398 to 401 needs.")

## 5. Trade-offs and misconceptions

- **A rule helps only questions that contain its key.** Placement by seller is excellent for “all returns of seller 407”. It does nothing for “all purchases of this buyer”. Look at what each important query knows when it starts. A second lookup table can help, but it has to stay correct when records change.
- **No rule splits a single key.** A hash spreads different sellers. A thousand requests for the same seller still go to one owner.
- **Changing the list moves no data.** Point seller 407 to a new machine before the returns are there, and you get a fast wrong answer.
- **Choose a key that never changes.** If placement depends on the display name, renaming a shop means moving it.

**Picking the shard key matters more than picking the rule.** A good key appears in the frequent queries, has many different values, spreads the work evenly and never changes. Few keys do all four, so write down which questions become expensive with the one you choose.

## 6. Knowledge Check

1. B splits its interval. Sellers in B from 300 upward move to a new owner D. Write all four intervals using the Lesson’s endpoint convention and name the owners of 299, 300 and 399.
2. How many data owners does the interval 399 through 400 touch under each layout?
3. Suppose return number 407-88 encodes seller 407, but number 5509 has no seller information. Compare the destinations you can identify immediately.

## 7. Micro-exercise

On paper assign sellers 0 through 11 to three owners using ranges, then make a directory that moves just seller 7. List the information each caller needs to locate seller 7 and the requests needed for sellers 6 through 8.

## 8. Feedback and correction

Send your layouts and answers with `READY`. The instructor will check coverage at the endpoints and distinguish directory lookups from data requests. Fix any placement that loses a key or allows two ordinary write owners.
