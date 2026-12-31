---
sidebar_label: "03 · Leader leader conflicts"
mdx:
  format: md
---

# Lesson 03 — When both edits were allowed

> **Chapter 14** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

A PulseShop seller works from two warehouses. The east team changes a product’s pickup instructions to “Use gate 2.” The west team adds “Call on arrival.” Each sees a successful save. After the sites reconnect, the page shows only the gate instruction. The west team had already promised the seller that drivers would call.

Both sites were authorized to edit the listing. There was no accidental takeover. You need to decide which instructions the next driver should receive and whether the database has enough information to decide.

This is different from Lesson 02. There, one machine should have stopped writing. Here both are meant to write, so the disagreement is expected and needs a rule.

## 2. Why allow edits at both sites?

In **leader-leader** or **multi-leader replication**, several sites can accept writes for the same data by design. A team far from the original leader might need a quick local save. A warehouse might need to record changes during a link outage. Assume each site can commit locally and exchange updates later. Other designs coordinate before confirming a change and pay that waiting cost up front.

A **link outage** means the two sites cannot reach each other, while each still works by itself.

When two writes start from the same information, neither writer can account for what the other just did. A **conflict** arises when applying both edits requires a decision about their combined meaning. That decision depends on what an edit represents.

## 3. Ask what each author had seen

A **version** names one particular state of a record. Each edit can say which version it started from. If West had already seen East’s edit, then East’s edit is part of West’s history, and West’s edit simply follows it. If neither had seen the other, the two edits are **concurrent**. On a clock they can be minutes apart.

A **merge** combines two edits into one state. Whether that is safe depends on what the edits mean.

| East changes | West changes | Can a rule merge them? |
| --- | --- | --- |
| The opening hours | The phone number | Usually yes. The fields are independent |
| The street | The city | No. The mix may be a place that does not exist |
| The gate note | The whole form, gate field empty | Unclear. Did West clear the field, or never see the new note? |

The third row is the common trap. A complete form does not say which fields its author really changed.

Sending only the changed field, such as `{ "directions": "Use gate 2" }`, gives the merge rule much more to work with than sending the whole form back.

Two more words you will read often. **Eventual consistency** promises that the copies agree at some point after the updates stop, with no deadline. Reaching that agreement is called **convergence**. **Weak consistency** is a broader label for “a read may miss a finished write”. It does not even promise convergence. Lesson 05 makes the opposite end, strong consistency, precise.

Convergence is a low bar. “Always keep East’s version” converges, and West’s edit is gone everywhere. Some databases keep the losing version for inspection. CouchDB, which stores records as documents, shows one winner on an ordinary read and hands over the conflicting versions when asked.

## 4. Two clocks and one field

**Theoretical estimate.** These synthetic times are seconds after the link failed. Both sites edit the single field `directions` from version 8. East’s clock runs 40 seconds ahead throughout the trace. West’s clock is accurate. The actual order is known only to our observer.

| Actual time | Action | Recorded time |
| --- | --- | --- |
| 5 s | East saves “Use gate 2” | 45 s |
| 20 s | West saves “Call on arrival” | 20 s |
| 60 s | Sites exchange both edits | No new edit |

**Where 45 comes from.** East saves at actual second 5, and its clock is 40 seconds fast, so it writes down `5 + 40 = 45`. A **timestamp** is that written-down time. It says what a machine's clock showed, which is not always what happened first.

One policy called **last writer wins** chooses the largest recorded timestamp, with a fixed tie rule if stamps match. Both sites using this policy pick the gate directions. The later real edit loses. The 40-second difference between clocks was larger than the 15-second separation between saves.

![Two timelines. In real time East saves at 5 seconds and West at 20. In the recorded times East is at 45 and West at 20, so their order is reversed.](../figures/14-03-clocks.svg "The lines cross because East’s clock is 40 seconds ahead. “Last writer” now means East, who really wrote first.")

Correct both clocks and the other edit wins. Neither choice tells you whether both instructions are essential. Try another case where east says gate 2 and west says gate 5. Joining the text now sends a driver to two gates. The application must know when a person needs to decide.

## 5. Trade-offs and misconceptions

- **Keep both versions.** Nothing is lost, but someone has to decide, and drivers need to see something in the meantime.
- **Let one site decide.** The decision is simple. The other site must refuse some work while the link is down.
- **Coordinate before each save.** There are no conflicts. Every save now waits for the other site, even on a good day.

Some rules cannot be repaired afterwards. An **invariant** is a rule that must always hold, such as “never sell more units than we have”. Two warehouses each sell the last unit. Later both copies agree on a stock of zero, a perfect convergence, and two buyers still wait for one parcel. No rule about the stock field takes back a receipt. Decide in advance which actions are safe without asking the other site.

Do not mix up a conflict with a repeat. If the same edit “add one box” arrives twice, it must still add one box, not two.

**Questions to ask before allowing two writers.** Can two sites change the same record? If so, which fields can be merged by rule, which need a person, and which must never be changed at both? If the last list is long, give each record one home instead, as Chapter 16, Lesson 04 does.

## 6. Knowledge Check

1. West receives the east edit at 18 seconds and bases its save on that version. How would you classify the pair now?
2. What evidence would distinguish an intentional removal from a stale form submission?
3. Give an example where preserving both values is safe and another where doing so breaks a business rule.

## 7. Micro-exercise

Draw a history starting with description 12. East edits 12 to make E. West sees E and edits it to make W. East edits E again without seeing W. Mark which pairs are concurrent and write one question the reviewer should ask the seller.

## 8. Feedback and correction

Submit your history and answers with `READY`. The instructor will check the starting version of every edit and whether your rule preserves the intended business outcome. Revise any argument that uses clock order alone to infer what a writer saw.
