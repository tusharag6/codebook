---
sidebar_label: "03 · Saga orchestration"
mdx:
  format: md
---

# Lesson 03 — What can we promise while an order is pending?

> **Chapter 22** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

PulseShop now sells workshop tickets. The ticket desk can hold a seat for five minutes. The payment service can authorise a charge, meaning it reserves spending capacity for later collection. Neither service offers the prepare protocol from Lesson 02. A buyer wants to know whether a seat showing as unavailable is already sold.

The **ticket desk** here is a service, a program that keeps track of the seats. Here a **hold** is a seat set aside for one buyer that ends by itself if nobody confirms it.

## 2. Why give unfinished work a name?

A hold affects other buyers as soon as the ticket desk commits it. Payment may still be undecided. If the product permits this interval, represent it honestly. “Pending” means a known purchase is still being resolved. “Confirmed” should have a precise meaning that every service can defend.

**Pending** and **confirmed** are words shown to people, so they must match the facts. A page that says "confirmed" while the payment is unanswered makes a promise that the system may have to break.

A **saga** coordinates a business operation through a sequence of local transactions. Each completed step can become visible to other work. If the operation cannot finish as intended, a **compensation** is a new business action that deals with an earlier effect. For example, release a specific hold that is no longer needed. Earlier records and observations still exist.

Booking a trip works this way. You book the flight, then the hotel. No single button saves both or neither. If the hotel is full, you cancel the flight, and for a while the airline really did count you as a passenger.

## 3. Coordinate local decisions and repairs

Somebody has to know what comes next. There are two styles.

| | **Orchestration** | **Choreography** |
| --- | --- | --- |
| Who decides? | One coordinator, the **orchestrator**, asks for each step | Nobody. Each service reacts to the events of the others |
| Example | “Hold seat S.” “Held.” “Now authorise the payment.” | The desk announces `SeatHeld`. Payment answers `PaymentRefused`. The desk announces `SeatReleased` |
| Where do you look when it is stuck? | In the coordinator’s record | In several services |

In the table, an **event** is a message saying that something has happened, such as `SeatHeld`. A command, such as "hold seat S", asks for something to happen.

Lost replies and repeated messages happen in both. The orchestrator therefore needs one fixed name for the purchase, a record of progress that survives a restart, and proof from each participant.

The record might read `purchase A: hold H7 confirmed, payment requested, answer unknown`. After a restart the orchestrator reads this line and knows what to find out next.

A compensation is also called a **semantic rollback**. It repairs the meaning. It does not erase the past. Releasing a hold must release only that hold. A refund is a new entry in the books, and the charge stays visible. A sent email stays read.

A **refund** shows this well. The bank statement has two lines, the charge and the return. A database rollback would leave no line at all.

Before you repair anything, ask what kind of failure you have.

- **A clear refusal without effect:** you know where you stand.
- **A passing problem:** another safe attempt may be enough.
- **Silence:** find out first what happened. If you compensate while the original action is still running, you can create a second mess.

For example, "card declined" is a clear refusal. "Service busy, nothing was done" is a passing problem. A request that was sent and never answered is silence.

## 4. Follow two buyers competing for one seat

**Theoretical estimate using synthetic times.** Assume a single seat S, an authoritative ticket desk that enforces exclusive holds, and a payment refusal that explicitly guarantees no authorisation. The desk commits each action locally. The buyer interface displays the state it last verified.

| Time | Evidence | Who can claim S? |
| --- | --- | --- |
| 0 s | Purchase A begins. | The seat is free. |
| 2 s | Desk commits hold H7 for A. | Only A under H7. |
| 4 s | B asks and sees no free seat. | Still A. |
| 7 s | Payment refuses A. | The desk still holds S for A. |
| 9 s | Desk confirms release of H7. | S is free. |
| 10 s | B obtains hold H8. | Only B under H8. |

A occupied the seat for seven seconds. B’s refusal at 4 s is part of the history even after A’s repair succeeds. This is an **isolation gap**. Another operation saw the intermediate effect. A single atomic transaction that aborted without exposing its changes would have given a different history.

The seven seconds run from the hold at 2 s to the confirmed release at 9 s. B was not wrong to be refused: at 4 s the seat really was held.

Chapter 12 used **isolation** for how much of one unfinished transaction others can see. A saga has no wall around the whole purchase, because each step is committed and visible as soon as it is done.

![Seat S is free until 2 seconds, held for buyer A until 9, free until 10 and then held for buyer B. B asks at 4 and sees no seat. Payment refuses A at 7. A late copy of the release for H7 arrives at 12.](../figures/22-03-hold.svg "Theoretical estimate. The release at 12 s names H7. The seat now belongs to H8.")

At 12 s a delayed copy of the release for H7 arrives. Restoring an old snapshot that simply says “S is free” would destroy B’s legitimate hold. A repair must respect ownership and intervening changes. An expired hold presents the same question. Determine whether the old obligation still exists.

A **snapshot** is a saved copy of how things were at an earlier moment. Putting it back also removes everything that happened since, including other people's work.

## 5. Trade-offs and misconceptions

- **“Undo in reverse order” is only an example.** The business decides the order. Two independent repairs can run together, and an urgent one can go first.
- **Some steps have no way back.** The **pivot** is the point after which you commit to finishing. Once a guest has entered the workshop, cancelling the ticket changes nothing for them. What remains has to be retried or solved by a person. Find that point together with the people who run the business.
- **The coordinator can crash too.** Suppose it asks for a hold and stops before it writes down the answer. Its record is then incomplete. It must be able to find out whether the desk acted, without making a second hold.

The next Lesson looks at a repair that fails itself.

## 6. Knowledge Check

1. At 7 s, which service can truthfully say the seat is free? What evidence is missing?
2. In a different history, H7 expires at 302 s and H8 starts at 303 s. Which evidence should the desk check before applying a release for H7 at 305 s?
3. What changes if the payment reply at 7 s is a timeout instead of a definitive refusal?

## 7. Micro-exercise

Replace the seat with one appointment slot. Give a precise definition of pending and confirmed, identify an action that cannot be undone and describe a safe business response if that action has already occurred. Mark who owns the decision.

## 8. Feedback and correction

Submit the definitions, trace and answers with READY. The instructor will check whether each claim follows from a committed effect and whether your compensation would preserve another buyer’s later work.
