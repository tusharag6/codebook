---
sidebar_label: "03 · Bounded queue"
mdx:
  format: md
---

# Lesson 03 — The bell from three minutes ago

> **Chapter 22** · **Phase 1** · **Estimated time**: 20 min

## 1. The courier has left

A courier stands before a door at 18:13, rings and waits. Nothing. After half a minute the courier drives on, with the parcel. At 18:16 a phone upstairs rings: "Somebody is at the door."

Nothing was lost, and nothing crashed. The program did its work in the right order, one press after the other. That was the problem.

## 2. One more every second

On Friday evening the 60 houses together send 5 presses per second. The company that delivers messages to phones needs 250 ms for each one, and `bell` has one sender:

```text
arriving:  5 per second
leaving:   1,000 ms / 250 ms = 4 per second
```

So every second one press stays behind. The presses wait in a **queue**: whoever comes first leaves first. After 800 seconds, 4,000 presses have come and 3,200 are done. 800 are waiting. The last one has to wait for all of them:

```text
800 * 0.25 s = 200 s = 3 minutes 20 seconds
```

These are theoretical estimates. A test program with the same rates, but 20 times as fast, had 212 seconds for press number 4,000, calculated back to real time. **Simulated result.** The small rest is the extra time of each sleep.

A queue is good at something else: **a burst**. If 12 people ring within one second and then nobody for five, the queue takes them, and three seconds later all are done. But if more arrives than leaves, and it stays like this, no queue is long enough. A longer one only hides the trouble for longer, and makes everybody in it wait longer.

## 3. A queue that can say no

Give the queue a fixed **room**: at most 8 presses may wait. A queue like this is called a **bounded queue**. Now there are two reasons to wait instead of one:

| State | Who has to wait | What wakes them |
| --- | --- | --- |
| Empty | Whoever wants to take | Somebody has put something in |
| Full | Whoever wants to put | Somebody has taken something out |

Two different reasons, so two condition variables: one for "there is something", one for "there is space". The rules of Lesson 02 hold for both. The invariant is short: *the number of waiting entries is never below 0 and never above the room.*

If the queue is full, the thread that wants to put something in sleeps. So it cannot accept the next press. The slowness of the sender has moved one step back, to the panel. This is called **backpressure**: a slow part makes the part before it slow down, too, instead of letting work pile up in between. A full pipe from Chapter 11 does the same with its writer.

**How much room?** Decide first how long somebody may wait. Then calculate:

```text
longest wait  =  room * time for one / number of senders
              =  8 * 0.25 s / 1  =  2 s
```

If 30 seconds are acceptable, 30 / 0.25 = 120 is the largest useful room for one sender.

## 4. The same evening, twice

| Press number | Delay without a limit | Delay with room for 8 |
| ---: | ---: | ---: |
| 800 | 43 s | 2.2 s |
| 1,600 | 86 s | 2.2 s |
| 4,000 | 212 s | 2.2 s |

**Simulated results**, 20 times as fast and calculated back.

![Delay against the number of the press. Without a limit the line rises steadily to 212 seconds at press 4,000. With room for 8 it stays flat near 2 seconds.](../figures/22-03-delay.svg "Both programs send 4 messages per second. Only the waiting is different.")

Both versions send 4 messages per second. The limit does not make the sender faster. Something had to give: in the second version it is the panel, which now accepts only 4 presses per second. So at some houses the button does nothing for a moment. The person at the door notices it at once and presses again. In the first version nobody noticed anything, until it was too late.

## 5. Trade-offs and misconceptions

Waiting is not the only thing you can do when the queue is full:

| When it is full | Good for | Price |
| --- | --- | --- |
| The putter waits | Copying files, building, anything where all work must be done | The part before it stands still. It must be allowed to. |
| Refuse at once, and say so | People who can try again | Somebody has to handle the "no" |
| Throw away the oldest | Values that are replaced soon, such as a temperature | Something is gone, so count it |

- **"A full queue is an error" is wrong.** It is information: right now more comes in than goes out. Measure how often it is full. An unlimited queue has the same problem and does not tell you.
- **"The queue is nearly always full or nearly always empty" is normal.** One side is usually faster. The room is for the moments in between.
- **Backpressure must end at somebody who can wait.** If the thread that waits is the same one that opens the door in a fire, you have moved the problem to a worse place.
- **The real repair is more capacity or less work.** Two senders deliver 8 messages per second, and then 5 are no problem. The next Lesson does that.

**Limit.** The calculation takes steady rates. Real people come in groups. With 3.9 presses per second on average and 4 possible, there is a long queue again and again, although the average says that it fits. So leave some capacity free.

## 6. Knowledge Check

1. A printer for badges gets 6 jobs per minute and needs 12 seconds for each. The queue has no limit. How many jobs are waiting after two hours? How long does the job wait that arrives at this moment?
2. A queue has room for 50 messages, each takes 250 ms, and there is one sender. What is the longest wait? What does it become with two senders? Somebody proposes room for 5,000, "to be safe". Safe against what, and at which price?
3. Choose for each one: wait, refuse, or throw away the oldest. (a) A room sends its temperature every second to a screen. (b) A program reads a list of 9,000 invoices from the disk and prints them. (c) A web page lets visitors order a taxi. Give your reason from the table.

## 7. Micro-exercise

A queue has room for 2. The putter wants to put in A, B, C, D and E as quickly as possible. The taker starts at second 0, needs exactly 2 seconds for each entry, and an entry leaves the queue when the taker begins with it. Fill in a table with the columns second, taker works on, in the queue, putter. The row for second 0 is: `0 | A | B, C | sleeps with D`. Continue until everything is done. A good answer says at which second the putter is free, how long D has waited since the putter first tried to put it in, and how the table changes with room for 100: which time gets better, and which stays the same?

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will change one rate and ask for the delay after ten minutes, and then who has to wait now. If your repair for section 1 is a longer queue, calculate the courier's delay with it. If it is a faster processor, look at what the 250 ms are spent on.
