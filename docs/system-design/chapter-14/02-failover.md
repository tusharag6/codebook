---
sidebar_label: "02 · Failover"
mdx:
  format: md
---

# Lesson 02 — Who can accept the next order?

> **Chapter 14** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

At noon the PulseShop operations team stops receiving messages from the orders leader. A standby still answers. A buyer forwards a confirmation for order 704, but the standby’s newest order is 703. The team wants to put the standby in charge immediately.

Before changing anything, separate two questions. Could the old leader still sell another item? Could the standby recover the missing order even if the old leader never returns?

The pressure in such a moment is to act: the site is down and a machine is ready. A wrong promotion can do damage that lasts far longer than a few more minutes of outage.

## 2. Why a missed heartbeat leaves two questions open

A **heartbeat** is a periodic message used as evidence that another machine is reachable. A missing heartbeat can mean the sender stopped, the network lost the message, or one end spent too long doing other work. A timeout lets you make a decision under uncertainty. It gives you no power to stop a machine on the other side of a broken link.

A **timeout** is the longest you are willing to wait for one. It is a choice. A short timeout reacts quickly and raises more false alarms. A long one is calmer and leaves the service down longer.

**Failover** moves responsibility to another machine. **Promotion** gives a standby the authority to take writes. With the application servers of Chapter 05 you might redirect the next request to any healthy worker. With database writers, a healthy process might hold an incomplete history. Giving it authority changes which history future buyers depend on.

## 3. Separate the right to write from the data you have

**First question: who may write?** **Split brain** means that two machines both believe they are the only writer for the same data. Each one checks that a unit is left, and each one promises it to a buyer. Every local check was correct. Together they sold two units.

Picture two ticket desks that can no longer phone each other, each with a list that says one seat is free.

![Buyer 1 still reaches the old leader A, which sells the last unit. Buyer 2 reaches the promoted standby B, which also sells the last unit. The link between A and B is broken.](../figures/14-02-split.svg "Neither machine can see the other, so neither can know that it made the second promise.")

**Fencing** stops an old owner from making changes that count. One way is to cut its power and make sure that it cannot start again. Another is a storage service that gives each new owner a higher number and rejects writes with a lower one. Fencing has to cover every way to write. A warning sent to a machine you cannot reach does nothing. Neither does a new DNS entry, because connections that are already open stay open.

**Second question: what does the standby have?** Use the three stations from Lesson 01.

| Highest change that is … | What happens to it in a takeover |
| --- | --- |
| only received | May vanish if the standby loses power |
| stored durably | Can be recovered, even if no query shows it yet |
| replayed | Visible now |

So “the newest visible order is 703” does not prove that 704 is lost. It could be on the standby’s disk, waiting to be replayed. It could also be on another machine or in an archive. Look there before you call an order lost.

**A checklist in the order to do it.** First, make sure the old leader can no longer accept writes. Second, find the furthest point each surviving copy has stored. Third, promote a copy. Fourth, compare the receipts given to buyers with what the new leader holds.

## 4. Compare two possible failures

**Theoretical estimate.** These synthetic offsets use one clock. Each order is one change, numbered in commit order for this example. Buyers receive acknowledgements after a local durable commit.

| Time | Leader A | Standby B |
| --- | --- | --- |
| 0 ms | Through 703 | Through 703, applied |
| 10 ms | Commits 704 | Through 703 |
| 15 ms | Buyer has receipt | Through 703 |
| 20 ms | Link breaks before sending 704 | Cannot contact A |
| 220 ms | Unknown to B | Declares timeout |
| 300 ms | Unknown to B | Proposed promotion |

**Reading the table.** The important row is 15 ms: the buyer holds a receipt for order 704, and only A has the order. Everything after that is about a promise that B cannot see.

First suppose A’s disk was destroyed at 20 ms and there are no other copies. The new history lacks one acknowledged order. Waiting another 80 ms after the timeout cannot reconstruct its contents. The receipt is evidence that the buyer was promised something.

Now suppose only the link failed. A could still serve buyers with existing connections. If B starts writing at 300 ms without fencing, both machines can make promises. Reconnecting the link will reveal different histories. Discarding one history could discard a legitimate sale. Preserve the evidence and account for commitments before allowing normal traffic to resume.

## 5. Trade-offs and misconceptions

- **Wait for the standby before confirming a sale.** Fewer confirmed orders are at risk when the leader fails. But if that standby is unreachable, sales wait too. And if you then promote a different copy that lacks the change, the promise is broken anyway.
- **A replica is not a backup.** Delete the wrong rows, and every copy deletes them too. A **backup** is an earlier copy that you can restore on its own. Practise the restore.
- **Two copies can fail together.** Two machines on one power supply are not two independent chances.

Two numbers describe a recovery, and they measure different things.

| Goal | Question | In this example |
| --- | --- | --- |
| **Recovery time objective (RTO)** | How long may the service be down? | Stopped at 20 ms, first new order at 470 ms. That is 450 ms, inside a goal of 500 ms |
| **Recovery point objective (RPO)** | How much recent work may be lost, measured in time? | The 450 ms say nothing about this. You have to look for order 704 |

**Automatic or manual?** Automatic failover is fast and can act on a false alarm. A person is slower and can check more. Many teams automate only what can be fenced reliably, and practise the manual steps before they are needed.

## 6. Knowledge Check

1. A can still receive orders on one open connection at 230 ms. Which assumption in the promotion plan fails, and what evidence could restore confidence?
2. Suppose B stored 704 durably at 18 ms but never applied it. How does that change the investigation?
3. Why might a faster promotion improve one recovery measure and worsen another?

## 7. Micro-exercise

Draw two columns for A and B. Add a buyer connected to A at 310 ms and another connected to B at 320 ms. Give each a request for the last unit. Mark the evidence needed before either side can safely confirm it.

## 8. Feedback and correction

Submit the two columns and answers with `READY`. The instructor will check for a single enforceable writer, a recoverable history and a plan for unresolved receipts. Revise any step that depends on a silent machine cooperating.
