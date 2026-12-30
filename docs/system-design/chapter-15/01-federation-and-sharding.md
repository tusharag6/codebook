---
mdx:
  format: md
---

# Lesson 01 — Which part of the database has outgrown its home?

> **Chapter 15** · **Phase 1** · **Estimated time**: 15 min

## 1. PulseShop incident

PulseShop’s reviews team launches photo comments. During the next sale, checkout slows every time a batch of reviews arrives. Both features write to the same database. The catalog has plenty of read capacity on followers, but the leader spends much of each second writing changes.

One engineer wants a reviews database. Another wants to split all orders between two machines. Both proposals add a machine. Before choosing one, identify which operations would actually leave the overloaded writer.

## 2. Why a copy may leave the problem in place

A follower can answer selected reads. The leader still accepts the original writes and the follower must apply their changes. If one machine cannot hold all the necessary records or cannot accept the required writes, making another full copy can leave that limit unchanged.

**Partitioning data** means dividing it into parts with a rule for where each part belongs. Here we are dividing ownership. A database can also partition a table inside one machine for maintenance. That alone provides no extra machine capacity.

Start with a simpler question. Could one expensive query, an unnecessary index or a background job explain the slowdown? Check query plans, as you did in Chapter 13, the timing of work and resource use. Distributing a workload creates new failure cases. First find evidence that a cheaper change cannot meet the goal.

## 3. Compare two kinds of boundary

**Federation**, the Primer’s word, gives each business function its own database. Reviews live in one, orders in another. You know where to go as soon as you know the feature. It is also called functional partitioning.

**Horizontal sharding** splits the rows of one collection. Order 1 and order 2 have the same fields and live on different machines. Each part is a **shard**. The **shard key** is the piece of information that decides the place, such as the buyer’s ID. The **router** is the code that uses it to find the owner.

![Federation puts all reviews on one machine and all orders on another. Sharding puts orders of buyers A to M on one machine and orders of buyers N to Z on another.](../figures/15-01-two-cuts.svg "Federation cuts between kinds of data. Sharding cuts through one kind, so both halves have the same fields.")

You can combine them. The reviews database may need shards of its own one day, and every shard can have followers. Keep owners and copies apart when you count. Four shards with three copies each are twelve copies, but only four owners of writes.

Both kinds cost something when one action needs data from both sides. A **join** matches related rows, such as a review with its product. Across machines that takes extra requests. A transaction that used to change both sides at once needs a new plan as well. Check what your system really guarantees across owners.

## 4. Test the two proposals against the same limit

**Theoretical estimate.** Assume synthetic steady rates. One writer can process 1,000 changes per second at the required latency. Every change costs the same. Ignore reads, copying costs and growth for the first calculation.

| Work | Changes per second |
| --- | ---: |
| Orders | 780 |
| Reviews | 360 |
| Product descriptions | 60 |

Together these demand 1,200 changes per second. Moving reviews to a separate writer leaves 840 on the original and 360 on the new one. Splitting orders evenly instead, while leaving reviews and products on the original, places 810 on the original and 390 on the new one. Both pass this arithmetic. One makes a review and product lookup cross a boundary. The other makes some reports spanning all orders cross a boundary.

Now double only the order rate. Moving reviews alone leaves 1,620 changes per second on the original. Keeping half the orders there with reviews and products leaves 1,200. Even an even split of orders cannot rescue that particular placement. Check both owners after every proposed change.

## 5. Trade-offs and misconceptions

- **Separate databases can still share a bottleneck.** On one overloaded disk, both slow down together. A split isolates a failure only for actions that need nothing from the failed side.
- **The move itself costs a lot.** Someone has to copy the records, handle writes that arrive meanwhile and check the result. Figma, a design tool, first studied which tables were used together in queries and transactions, and then moved those groups together. You can do the same on a small scale with three typical PulseShop requests.
- **More capacity is not more speed for each request.** One heavy change can still take longer than a hundred light ones.

## 6. Knowledge Check

1. One buyer asks for all their orders plus the latest product descriptions. Under which placement could that request cross machines? State the buyer’s placement.
2. At the original rates, how much spare capacity remains on the busier writer under each proposal?
3. Which observation would make you try a query change before moving data?

## 7. Micro-exercise

List the data touched by posting a review, viewing a product and listing a buyer’s orders. Draw one functional split and one row split. Mark each request that must cross a boundary under your stated assumptions.

## 8. Feedback and correction

Send both drawings and your answers with `READY`. The instructor checks whether the work actually leaves the limited resource and whether each request can find its data. Correct any diagram that counts a follower as another independent write owner.
