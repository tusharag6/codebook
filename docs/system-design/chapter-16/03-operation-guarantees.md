---
sidebar_label: "03 · Operation guarantees"
mdx:
  format: md
---

# Lesson 03 — Which histories may a buyer see?

> **Chapter 16** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A buyer updates a gift note on PulseShop. The phone shows the new text, a tablet shows the old text, and the phone then goes back to the old text too. The warehouse prints a packing slip. Support asks for “strong consistency everywhere.”

There are several complaints inside that request. The buyer wants a save to stick. A second device might need the same view. The warehouse needs to know exactly which edits belong on the slip. Write down a promise for each operation before choosing a mechanism.

A single word such as "strong" cannot tell an engineer which of these to fix, or a tester what to check.

## 2. Why one adjective is hard to test

A **history** records calls, their starts and finishes, their callers and their results. A **consistency model** specifies which histories are allowed. You can challenge a proposed guarantee with one history it forbids. Observing a single good history cannot prove the guarantee always holds.

A **model** here is a set of rules about what readers may see. It says nothing about how the system achieves it.

Start with the subject of the promise. Is it one note, one buyer’s sequence of requests, or the note and the decision to print together? Then name the observers. A **session** is a set of related calls that share context. Two signed-in devices may have separate sessions. Even on one device, losing the saved context can matter.

## 3. Write promises you can check

Assume a note has one ordered sequence of versions. A later version can deliberately restore an earlier sentence. Compare version identities when deciding whether a reader went backwards.

| Promise | What to check |
| --- | --- |
| Read your writes | After a successful edit in this session, later reads in the session see that version or a later one. |
| Monotonic reads | Once the session has seen a version, later reads in that session never go back to an earlier version. |
| Bounded staleness | The answer meets a stated limit on how far behind it may be. Specify versions or elapsed time and where the limit is evaluated. |
| Linearizability | All callers’ operations on this note fit one legal order that respects real-time completion before a later start. |
| Eventual consistency | Once updates stop and communication and conflict resolution succeed, copies eventually agree. There is no deadline or guarantee against temporary reversals. |
| Weak consistency | A read may miss a completed write. Ask which guarantees remain. |

In everyday words: **read your writes** means "I see my own change". **Monotonic** means "moving in one direction", so monotonic reads means "what I see never goes back in time". **Bounded** means "no older than a stated limit".

**Strong consistency** is also an informal label. People often mean linearizability, but products use it differently. Ask which history the promise forbids.

A time bound and a version bound differ. One missed edit can remain missing for an hour. A hundred changes can arrive in a second. A session that has read nothing recently has little evidence about another writer’s latest change. A **session token** carries evidence of earlier progress when a phone changes servers. For example, a phone that presents evidence of version 12 can ask the next server to avoid returning 11.

## 4. Separate three complaints

**Theoretical estimate.** Synthetic trace with a common clock. Each event completes before the next begins. The note starts at version 10. No edits occur except the two shown. Phone and tablet are separate sessions.

| Time | Event |
| --- | --- |
| 1 s | Phone saves version 11 successfully. |
| 2 s | Tablet reads 10. |
| 3 s | Phone reads 11. |
| 4 s | Seller saves version 12 successfully. |
| 5 s | Phone reads 12. |
| 6 s | Phone reads 11. |

**Version numbers** name the states of the note in order. Reading 10 after 11 was saved means reading an older state.

The tablet read rules out linearizability. It began after the completed save of 11. Yet the tablet has no previous read or write in this history, so it breaks neither session promise.

**Checking a promise is a two-step habit.** First, which earlier events does the promise refer to: everybody's completed writes, or only what this session did or saw? Second, is the answer older than the newest of those?

![The note goes from version 10 to 11 at 1 second and to 12 at 4 seconds. The tablet reads 10 at 2 seconds. The phone reads 11 at 3, 12 at 5 and 11 at 6 seconds.](../figures/16-03-reads.svg "The grey line is the newest saved version. Every dot below it is a stale answer. Which promise it breaks depends on what that device saw before.")

The last phone read still includes progress through the phone’s own save. It meets read-your-writes for that edit while breaking monotonic reads because the phone already saw 12. For an illustrative bound requiring every edit completed at least three seconds before read start to be reflected, the last answer passes. Version 12 was only two seconds old at that instant.

This finite trace cannot establish eventual convergence. You would need a reason outstanding changes eventually reach the copies and a rule for resolving them.

## 5. Trade-offs and misconceptions

- **A strong promise for each call is not a promise for two calls.** A warehouse worker reads the note and then marks the order as printed. Between the two calls the buyer edits the note. Each call was linearizable, and the slip is still wrong. Decide what has to happen together.
- **Transactions have their own words.** Serializable means that the result matches some order of running the transactions one at a time. Strict serializability adds that this order respects real time. Check which level your database really uses.
- **The world outside does not roll back.** A database can undo its rows. It cannot pull paper back out of a printer.
- **Every promise needs a plan B.** When a server cannot prove that its answer is new enough, it can wait, refuse, or give an older answer and say so. Choose before it happens.

**Choose the weakest promise that keeps the user from being misled.** For a buyer's own note, read-your-writes and monotonic reads usually remove the confusion. A packing slip needs the edits to be settled first, for example by closing editing before printing.

## 6. Knowledge Check

1. Suppose the phone’s last read returns version 10 instead. Which session promises fail, and which earlier events establish each failure?
2. If the tablet shares the phone’s progress after the save, how does your assessment change?
3. How late could a read still omit version 12 under the illustrative three-second rule? Explain the equality case.

## 7. Micro-exercise

Invent a four-call history with a reader who never writes. Make it violate monotonic reads while allowing eventual convergence. Add a different session whose observation would rule out linearizability even if the first session disappeared.

## 8. Feedback and correction

Send the history and answers with `READY`. The instructor checks each claim against the specific caller, version and timing. Recheck any answer that treats a change of device as proof that session context survived.
