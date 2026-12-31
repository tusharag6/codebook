---
sidebar_label: "06 · Electing one leader"
mdx:
  format: md
---

# Lesson 06 — How do five machines agree on one leader?

> **Chapter 14** · **Phase 1** · **Estimated time**: 30 min

## 1. Two people, two right answers

PulseShop keeps its sale settings on five machines. During a network fault, Ravi’s screen says that M1 leads the group. Mei’s screen says M3. Both screens truthfully show what their machine believes. Yet no buyer ever gets a confirmation that is later taken back.

In Lesson 02, a person had to decide who takes over and how to stop the old writer. Here the machines did it alone in about a quarter of a second. How can two machines believe they lead without breaking a single promise?

The answer hinges on what "leading" lets a machine do. Believing is free. Confirming a change needs other machines to agree, and they will not agree with a leader that is out of date.

## 2. Why can’t the first volunteer just lead?

Suppose that the machine that first misses a heartbeat declares itself leader. A broken link makes two sides miss each other, and you get split brain. Suppose instead that one extra machine picks the leader. If that machine stops, nobody can pick.

The group needs a decision that survives missing machines and can never come out two ways. This kind of agreement is called **consensus**.

Lesson 04 has the tool. In a fixed group, two sets that are large enough must share a machine. More than half is large enough. Two majorities of five need 3 + 3 = 6 places, so at least one machine sits in both.

## 3. One vote per term, one log

**Raft** is a widely used consensus algorithm. It uses that shared machine twice.

An **algorithm** is an exact set of steps. In Raft each machine is at any moment a **follower**, a **candidate** asking for votes, or the **leader**.

**To elect.** Time is divided into numbered **terms**. When a follower hears nothing from a leader for a while, it raises the term by one, votes for itself and asks the others. Each machine votes at most once per term and saves its vote on disk before it answers. A majority wins. Two winners in one term would need one machine to vote twice, so there is at most one.

The waiting time is called the **election timeout**. Each machine draws it at random, for example between 150 and 300 ms. Usually one wakes up first and wins before the others start. If the votes do split, that term has no leader, and new random waits lead to another try.

**Why random?** If all followers waited exactly as long, they would all stand for election at once, each vote for itself and nobody would reach a majority. Different waits usually let one start well before the others.

**To keep promises.** The leader writes each change as an entry in its log and sends it to the followers. An entry from the leader’s own term is **committed** when a majority has stored it durably. Only then does the leader confirm it to the caller.

An **entry** is one numbered line of the log. Entry 9 in the next section is the change that switches the sale on.

What if the next leader lacks that entry? A voter prevents it. It refuses any candidate whose log is less **up to date** than its own. Compare the terms of the two last entries first, and the later term wins. If they are equal, the longer log wins.

A committed entry sits on a majority. A new leader needs votes from a majority. The machine in both sets has the entry and refuses anyone behind it. (The Raft paper proves that a later last term cannot hide a missing entry.)

**Checking it on five.** Say an entry is stored on M1, M2 and M3. Any three voters drawn from five must include at least one of those three, since only two machines, M4 and M5, lack it.

## 4. Follow one broken link

**Theoretical estimate.** One observer’s clock, message travel left out. All five logs match through entry 8. M1 leads term 3.

```text
  0 ms   M1 writes entry 9, “sale on”. M1, M2 and M3 store it.
         3 of 5, so it is committed. The caller gets success.
 10 ms   Last heartbeat. The link breaks. M1, M2 | M3, M4, M5.
 12 ms   M1 writes entry 10, “40% off”. M1 and M2 store it.
         2 of 5. The caller gets no answer.
180 ms   M4 wakes first and starts term 4. Its log ends at 8.
         M5 votes yes. M3 ends at 9 and refuses. 2 of 5. No leader.
250 ms   M3 wakes and starts term 5. M4 and M5 vote yes.
         3 of 5. M3 leads.
400 ms   The link returns. M1 sees term 5 and becomes a follower.
         Its entry 10 is replaced once M3 sends its own entry 10.
```

**Reading the trace.** The `|` marks who can still reach whom. The left group has two machines and can never gather three. The right group has three.

![Five logs at 250 milliseconds. M1 and M2 hold entries 8, 9 and 10 and cannot be reached. M3 holds 8 and 9. M4 and M5 hold only 8. M3 gets its own vote and those of M4 and M5.](../figures/14-06-votes.svg "M3 is the only machine on this side that has entry 9, and the only one that can win.")

Between 250 and 400 ms, two machines call themselves leader. M1 still leads term 3 in its own eyes. But it reaches only itself and M2, so it can commit nothing. The new leader has everything that was confirmed.

![A timeline from 0 to 420 milliseconds. M1 believes it leads term 3 until 400. M3 leads term 5 from 250. Between 250 and 400 both believe they lead.](../figures/14-06-two-leaders.svg "The overlap is allowed. Believing costs nothing. Committing needs three machines.")

## 5. Trade-offs and misconceptions

| Machines | Votes needed | Losses it survives |
| ---: | ---: | ---: |
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |

- **Without a majority, nothing new is confirmed.** Every change waits until a majority has stored it. Slower machines do not hold it up.
- **An unconfirmed change is not a failed change.** Here entry 10 vanished. With other timing it could have survived. Silence means unknown, as in Chapter 08.
- **An old leader can give an old answer.** M1 could still show the settings through entry 9 after M3 has changed them. For a current answer, a leader first makes sure that it has committed an entry of its own term (next point) and applied everything committed, and then checks with a majority that it still leads.
- **Counting copies has one exception.** A new leader does not count copies of an entry left over from an earlier term. It commits an entry of its own term first, and that settles everything before it. Many systems write an empty one for this.
- **Machines may stop, but not lie.** Raft expects a machine to answer correctly or not at all.

**Paxos** is the older, famous family. Its basic form uses numbered rounds and majorities to choose one value. Raft aims for the same result in a form that is easier to learn.

Do not build this yourself for a shop. **etcd**, **Consul** and **ZooKeeper** are services that keep a little important data by majority. Etcd and Consul use Raft, and ZooKeeper has its own protocol. Let one of them remember who leads, and keep orders in the database.

**What you do with this as an application developer.** You will rarely write consensus code. You will choose a service that uses it, run an odd number of its machines in places that fail separately, and handle the case where it cannot reach a majority and therefore refuses your request.

## 6. Knowledge Check

1. PulseShop adds a sixth machine to the five “for safety”. How many votes does a leader need now, how many losses can the group survive, and what became worse?
2. A candidate’s last entry is number 14 from term 4. A voter’s last entry is number 12 from term 6. Does the voter agree? Explain why the length alone would be a dangerous rule.
3. Five machines break into groups of 2, 2 and 1 for an hour. What can callers still get confirmed, and how many machines may believe they lead?

## 7. Micro-exercise

Two machines that wake up almost together can split the votes. Write down a guess first: if five machines each draw a wait between 150 and 200 ms, how often are the first two less than 10 ms apart, and how often with 150 to 300 ms? Save the line `const near = (max) => { let n = 0; for (let i = 0; i < 10000; i++) { const t = Array.from({ length: 5 }, () => 150 + Math.random() * (max - 150)).sort((a, b) => a - b); if (t[1] - t[0] < 10) n++; } return n / 100; }; console.log(near(200), near(300));` in a scratch file `waits.mjs` and run `node waits.mjs`. It prints two percentages. Try a third range, then say what a wider range costs after a real crash. A good answer labels the numbers as simulated results and names one thing this model leaves out.

## 8. Feedback and correction

Send your answers, your guess and the output with `READY`. The instructor will take away one machine at a time and ask who can win and which entries are safe. Correct any answer that calls an entry safe because the leader has it, or that says there can never be two machines that believe they lead.
