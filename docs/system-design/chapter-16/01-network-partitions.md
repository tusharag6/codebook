---
sidebar_label: "01 · Network partitions"
mdx:
  format: md
---

# Lesson 01 — What can the isolated site know?

> **Chapter 16** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

PulseShop stores the pickup desk number for an order in two buildings. Staff at the north building change it from 4 to 7. The seller sees “Saved.” A driver asks the south building for the current number. Both buildings have power and both answer local requests, but messages between them have stopped arriving.

The driver has a working connection to the south building. Does that building have enough information to promise the latest desk number?

The difficulty is not that south is broken. It works and it answers. It just cannot know whether its answer is still right.

## 2. Why this failure differs from a slow query

A **network partition** is a communication failure that prevents some participants from exchanging the messages they need. For this Lesson, every message crossing between the buildings can be lost in both directions for an arbitrarily long time. Inside each building everything works. Real failures can be asymmetric, so one direction might work while the other fails.

This use of partition describes lost communication. In the previous Chapter, partitioning data described deliberate placement. Here both buildings hold a copy of the same record. Neither needs the other’s disk space. What south lacks is evidence of what north has done.

A timeout can trigger a response policy. South cannot infer from silence whether north crashed, a cable broke or messages are badly delayed. In particular, it cannot assume that nobody at north received a successful response.

## 3. State the three terms precisely

The **CAP theorem** concerns the guarantees possible for a shared object under these network failures. Imagine a single value that supports reads and replacement writes. Ignore caches, dishonest participants and disk loss.

A **theorem** is a statement that has been proved from its assumptions. So CAP is exact, and it applies only to what those assumptions describe. A **shared object** is one piece of data that several callers use.

- **C, consistency**, means linearizability here. Calls must fit one legal order, with each call taking effect between its start and finish. A read beginning after a successful write must reflect it or a later write. This differs from a database constraint that a desk number be positive.
- **A, availability**, requires every request received by a non-failing participant to eventually get a valid operation response. A generic error refusing to perform a read does not satisfy this demand. The formal definition specifies no 200 ms deadline.
- **P, partition tolerance**, means the reasoning must allow the network to lose messages across a split. You cannot assume that waiting long enough will always restore contact.

The theorem says you cannot guarantee both C and A across every such execution. To see why, put yourself in the position of the person answering the phone at south.

## 4. Two worlds with identical evidence

**Theoretical estimate.** These are synthetic offsets on one observer’s clock. There are no later edits. Assume north accepts a local update without hearing from south.

| Time | World A | World B |
| --- | --- | --- |
| 0 ms | Both have desk 4 | Both have desk 4 |
| 5 ms | Link fails | Link fails |
| 20 ms | No change | North confirms desk 7 |
| 40 ms | South receives read | South receives read |
| 240 ms | Still no messages | Still no messages |

South sees the same initial value and the same silence in both worlds. Returning 4 fits world A but violates real-time order in world B. Guessing 7 invents a write in world A. The problem persists at any finite time if the network remains split.

**How to read the two worlds.** They are two possible stories about the same morning. In one, nothing changed. In the other, north saved 7. South cannot tell which story it is living in, so whatever it answers must be judged against both.

![Two worlds. In world A the north building still has desk 4. In world B it has confirmed desk 7. In both worlds the south building last heard desk 4 and then silence.](../figures/16-01-two-worlds.svg "Cover the upper row with your hand. The two lower boxes are identical, and south has nothing else to decide with.")

South could wait for reliable evidence. If contact never returns, that read never completes. You could instead require north to coordinate before confirming a write. Then the write might never finish. Moving the wait changes which person is affected. It cannot guarantee completion for everyone in every allowed execution.

## 5. Trade-offs and misconceptions

You will read the labels **CP** and **AP**. CP means that during a split the answers stay linearizable and some calls do not finish. AP means that both sides keep answering and the promise about consistency is weaker. Use the labels for one operation at a time. A real system can refuse some calls and give old answers to others. Then it is neither.

- **CAP is not about your monthly uptime.** Its “available” means that every request to a working machine gets an answer in the end, in every possible run. An answer after 30 seconds satisfies the theorem and annoys the customer.
- **CAP does not say how often the network splits.** It says what you cannot have while it is split.
- **CAP does not choose for you.** Ask what it costs to send a driver to the wrong desk. Ask also whether “desk 4, last confirmed at 14:05” would be good enough.

**Using the theorem well.** Do not ask "is our database CP or AP?" Ask, for one operation: "if the two sites cannot talk, do we want this call to wait or fail, or to answer with what we have?" A desk number for a driver and a product description may get different answers from the same system.

## 6. Knowledge Check

1. Move the successful change in world B to 250 ms. Would a completed read of 4 at 200 ms still contradict that history? Explain.
2. A site sends an immediate service error. Which customer promise might this protect and which CAP demand remains unsatisfied?
3. If north also refuses reads that need no information from south, does the theorem require that refusal? State your assumptions.

## 7. Micro-exercise

Draw the two worlds again with a third building connected only to north. Mark which sites can distinguish the worlds and whether the third copy alone resolves the isolated driver’s request. State your assumption about the driver’s network access.

## 8. Feedback and correction

Send your diagram and answers with `READY`. The instructor checks the order of completed calls and what each site can observe. Revise any conclusion that treats an error as a successful read or assumes a guaranteed repair time.
