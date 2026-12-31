---
sidebar_label: "02 · Ring and virtual nodes"
mdx:
  format: md
---

# Lesson 02 — Which keys should move to a new owner?

> **Chapter 11** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

PulseShop adds C a second time in a rehearsal. This time the team wants a stricter property. If a product used to belong to A, it may remain there or move to C. Sending that product to B would create avoidable work on a machine that was already serving traffic.

The planner also wants each machine to own about a third of the product names. These two requests sound compatible. A small example shows why satisfying the first does not automatically satisfy the second.

## 2. Why keep the old boundaries?

In Lesson 01 the owner depended on the number of servers, so changing that number reshuffled keys. The idea here is to make the owner depend on where things sit, not on how many there are.

With the remainder rule, a new server changes the divisor, and with it the owner of most keys. **Consistent hashing** is a group of methods that keep most owners the same. The version in this Lesson is called a ring. Servers that stay keep their places on it. Only the stretch next to a new or removed place gets a different owner.

“Consistent” is a promise about places and nothing else. It does not mean that the new owner already has a copy, that a read sees the latest write or that all workers learn about the change at the same moment.

## 3. Find the owner on a ring

Picture a clock face with 100 positions, 0 to 99. Clockwise the numbers grow, and after 99 comes 0.

1. Each server gets a position. That mark is called a **token**.
2. Each key gets a position too.
3. Stand on the key’s position. If a token is there, its server is the owner. If not, the first token clockwise decides.

So a token owns its own position and the empty stretch before it, back to the previous token.

One server may have several tokens. Each of them is called a **virtual node**. The server then owns several smaller stretches. Its memory and processor do not grow, and there is no second copy of anything. If the server stops, all its tokens disappear together.

All workers need the same tokens and the same rules. One case needs a decision. Two names can land on the same position, which is called a **collision**. Two keys there are harmless, because each is stored under its full name. Two servers there need a fixed rule for who wins, so that every worker picks the same one. In the example all tokens differ.

**Worked example.** Tokens: A at 20 and B at 80.

- A key at 10: walk clockwise from 10. The first token is at 20, so the owner is A.
- A key at 50: the first token clockwise is at 80, so B.
- A key at 90: no token between 90 and 99. Continue at 0. The first token is at 20, so A.

In a real system the positions come from a hash function, and the circle has billions of positions, not 100. The rule is the same.

**In words.**

```text
position = hash(key) % ring size      (100 on the clock face; the hash in Task 1 already fits its ring)
look for the first token at position or higher
if there is none, take the lowest token of all      (the wrap past 99 to 0)
the owner is the server of that token
```

## 4. Count the positions before counting requests

**Theoretical estimate.** The positions are synthetic. A stands at 20 and B at 80. B owns positions 21 to 80, which is 60. A owns 81 to 99 and 0 to 20, which is 40.

![Three rings with 100 positions. First A at 20 owns 40 positions and B at 80 owns 60. Then C at 35 takes 15 positions from B. With a second token at 95, C takes another 15 from A.](../figures/11-02-ring.svg "White dots are tokens. A token owns the coloured stretch that ends at it, going clockwise. Each orange stretch comes out of one old stretch, and nothing else moves.")

Insert C at 35. It receives positions 21 to 35, which were B’s. Now A has 40, B has 45 and C has 15. A key exactly at 20 stays with A. A key at 35 goes to C. A key at 91 passes 99, starts again at 0 and reaches A. No key moves from A to B or from B to A.

Give C a second token at 95. Positions 81 to 95 change from A to C. A has 25, B has 45 and C has 30. Remove C again, and both stretches return to their earlier owners.

What share can a new server expect? If tokens land independently and evenly at random and every server has equally many, no server is favoured. The fourth of four servers can expect a quarter. That is an average over many rings. For your own ring, add up the real stretches. Then count the real keys, because product names can bunch together. Then count the requests, because some products are far more popular. Even positions, even keys and even requests are three different things.

**Why only one server loses keys when a token is added.** A new token on an empty position cuts one existing stretch in two. The part before the new token now ends at the new token. The part after it still ends where it did. Every other stretch is untouched.

## 5. Trade-offs and misconceptions

- **More tokens smooth the shares.** A token is only a position, but with one per server a single server can easily own most of the circle. Many smaller stretches tend to average out. One long stretch matters less when a server has a hundred of them. When a server fails, its stretches can go to several others instead of one. On a small ring neither is certain. More tokens also mean a longer list to keep and to send around.
- **A ring cannot split one key.** If one product gets half of all requests, its owner gets half of the work, however many tokens there are.
- **Workers do not switch at the same moment.** For a while an old worker may still fill the copy on B while a new worker deletes the one on C. Agree how long that may last and what protects later reads. The ring does not do it for you.

## 6. Knowledge Check

1. Which owner receives positions 0, 80, 81 and 96 after both C tokens arrive?
2. A fourth machine receives one token at 36 in the final example. What is its actual share, and which assumption of the quarter-share estimate fails?
3. If C disappears from the final ring and every other position stays fixed, how many positions does each surviving machine gain? Justify the counts.

## 7. Micro-exercise

Draw a ring of positions 0 through 19 with A at 2 and 12 and B at 7 and 17. Add C at 0 and 14. List exactly the positions that change, total each owner’s share, then put 90 of 100 requests at position 13 and discuss the likely bottleneck.

## 8. Feedback and correction

Send the drawing and answers with `READY`. The instructor checks endpoints, wraparound and ownership by physical machine. Correct any claim that extra positions provide independent replicas or guarantee equal request rates.
