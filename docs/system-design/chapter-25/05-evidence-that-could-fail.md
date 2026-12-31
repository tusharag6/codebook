---
sidebar_label: "05 · Evidence that could fail"
mdx:
  format: md
---

# Lesson 05 — What would you see if you were wrong?

> **Chapter 25** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A team stopped its reminder worker during a test, started it again and reported "no reminders lost". Two weeks later 140 customers had received nothing after a real crash. The old test had stopped the worker while it was idle. The fault was real and harmless, and the report never said so.

**Idle** means that it had no job in hand. Stopping a worker that holds nothing cannot lose anything, so the test could not have failed.

## 2. Why break things on purpose?

Your system has code that runs only on bad days. Without a bad day it is untested. **Failure injection** means causing a chosen fault at a chosen time, while watching facts you wrote down before.

A fire drill is the same idea. You do not wait for a fire to learn whether the door at the back opens.

The word that matters is *before*. If you look first and explain later, almost any output can be made to fit. A prediction can be wrong, and that is its value.

## 3. Five parts of an honest experiment

1. **Normal state.** Show the system working before the fault, with numbers. Otherwise a failure may have been there all along.
2. **Prediction.** Name the facts that must hold, those that may bend and by how much.
3. **Fault, with proof that it hit.** Show that something was really interrupted. An idle worker proves nothing.
4. **Check at the deciding record.** Compare records that were written independently of each other.
5. **Recovery.** Remove the fault. Show that the system returns to normal without help, or note exactly which help it needed.

A **deciding record**, as in Lesson 01, is the place whose content settles the question. Two records are **written independently** when one can be wrong without the other being wrong in the same way.

A useful trick for part 4: let the test keep its own **receipts**. Each time a caller is told "accepted", the test writes that down. Later every receipt must have a matching row. The system cannot make this look good by forgetting both the row and the log line. It is like keeping your own stubs when you post parcels: if the post office loses a parcel and its own entry, your stub still shows that it was accepted.

Evidence has strengths. From weak to strong:

| Evidence | What it shows | What it cannot show |
| --- | --- | --- |
| "Tests passed" | An exit code | Which conditions were met |
| A log line | The code reached that line | That the work after it was saved |
| A counter | How often something was counted | Whether it was the right thing |
| Rows in the deciding record | What the business now believes | That the outside world agrees |
| Two independent records that match | Both sides agree for this run | Runs with a different order of events |

## 4. Worked example: reading a transcript

This is an invented transcript of a better reminder test, not a real run. PulseShop hands reminders to a queue. A mail company keeps its own list.

```text
 0.0s 200 reminders requested, 200 receipts
 3.1s mail company list 38, queue 162, worker busy with 4
 3.2s FAULT worker killed
 4.2s worker started
 9.8s queue 0, reminders marked sent 200
 9.9s mail company list 204, distinct reminders 200
```

Read it line by line and ask what each one excludes.

- **3.1s** shows that work was in progress. Without this line the kill might have hit an idle worker.
- **9.8s** is the team's own book. It says 200 were sent. Alone it is weak, because the worker that marks them is the thing being tested.
- **9.9s** is somebody else's book, and it disagrees in an interesting way. Every reminder arrived, and there are four extra copies.

![The test keeps 200 receipts. The team's own table marks 200 reminders as sent. The mail company's list has 204 entries for 200 distinct reminders.](../figures/25-05-books.svg "Three books about the same event. The two outer ones are kept by somebody other than the system under test.")

Is 204 a failure? The transcript cannot tell you. The invariant can. If the rule is "nobody misses a reminder", the test passed. If the rule is "nobody gets two", it failed. Four copies also fit the four reminders that were in progress at the kill. That is a good explanation, and still only a guess until you compare the names.

`204 − 200 = 4` extra copies. A mail that arrives twice is a repeat delivery, which Chapter 17 told you to expect when a worker dies between doing the work and confirming it.

**Can your check fail at all?** A check that has never been red might be looking at an empty table. Break the system on purpose in the way the check should notice. For example, let the worker confirm a message before it sends the mail. Run again. If the check stays green, repair the check first.

It is the same rule as for a regression test in Chapter 24: see it fail once before you trust it.

**What one run leaves open.** This run killed one process at one moment. It says nothing about a lost disk, a full queue, a mail company that is slow, or a kill between two other lines of code. Write that sentence into the report yourself, before a reader does.

## 5. Trade-offs and misconceptions

- **"Nothing broke, so it is reliable."** One run is one order of events. Repeat it, move the moment and vary the load.
- **"Chaos means random damage."** Random faults come after planned ones. Begin with one fault you understand, on a system you may break.
- **"The simulation proved it."** A simulation can try thousands of orders in a second and lets you control time. It has no real network, disk or operating system. The containers have those and give you far fewer runs. Use both and label each result.
- **"All faults should be invisible."** Some should be visible. A shop that says "try again in a moment" is telling the truth.
- **"We fixed what the prediction missed, so delete it."** Keep it. The wrong prediction is the most instructive line of the report.

## 6. Knowledge Check

1. Change one line of the transcript so that it no longer proves the worker was hit during work. Which later lines lose their meaning?
2. The queue is empty, no reminder is marked failed, and three receipts have no row. Which of your own components are now suspects, and which record would you read next?
3. You plant a bug and the check stays green. Give two different explanations, and say how you would tell them apart.

## 7. Micro-exercise

Pick one fault from the four listed in EXPERIMENTS.md and write its five parts for the sale in one line each, including the output line that would prove the fault hit something that mattered.

## 8. Feedback and correction

Submit your five lines and answers with `READY`. The instructor will ask what your evidence would look like if the system were broken. Correct any check that reads the same either way. After this review go on with Milestone 2.
