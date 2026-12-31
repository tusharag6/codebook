---
sidebar_label: "04 · What happened and why"
mdx:
  format: md
---

# Lesson 04 — What happened, and why nobody noticed

> **Chapter 29** · **Phase 1** · **Estimated time**: 25 min

## 1. "Tomas forgot his test"

The copy runs again. Ines asks for a page about the three lost nights. Tomas writes one sentence: "I forgot to end my test on Sunday. I am sorry, I will be more careful."

It is honest, and it repairs nothing. In May somebody else will try the lock. They will be careful too, and the telephone will ring at the wrong moment. Again a customer will tell you.

## 2. Which question leads further?

"Who did it?" ends with a name. After a name there is nothing left to do.

"How could a normal mistake have such a large effect?" leads to things that can be changed. Why may a test take the same lock file as the real copy? Why does the copy wait for ever in silence? Why did a customer notice it, and not a machine?

A written report with this second question is called a **postmortem**. The word means "after death", but most of them are about services that work again. The rule of writing it **without blame** has a practical reason: people who fear a punishment tell you less, and then you repair the wrong thing. It does not mean that nobody did anything. The actions stay in the text. You assume that everybody did what looked right with what they knew at that moment.

Compare:

- "Tomas carelessly forgot his test."
- "On Sunday at 16:40, a test took the lock `/srv/backup.lock` for 83 hours. From inside the test, nothing showed that the nightly copy uses the same file."

The second one is longer, more exact, and it already contains a repair.

## 3. The timeline comes first

Before you write why, write **when**. Each line of a **timeline** has a time, a fact and its source. A guess gets a question mark. Here are Tomas's notes:

| Source | Clock | What it says |
| --- | --- | --- |
| Shell history of Tomas | Berlin | Sun 20 Dec, 16:40, `run-alone /srv/backup.lock sleep 300000 &` |
| List of starts on `web-04` | UTC | Mon, Tue and Wed at 02:00, `copy-shop` started |
| Mail of the customer | Berlin | Wed 23 Dec, 09:15, asks for yesterday's copy |
| Shell history of Ines | Berlin | Wed 23 Dec, 09:50, ends the test, the copy starts |

Two clocks. In winter, Berlin is one hour ahead of **UTC**, the common time that servers use because it has no summer time. So 02:00 on the server is 03:00 in Berlin. **Turn every time into one clock first, and say which one.** If you mix them, a cause can stand after its effect.

Now you can calculate. The first copy was missed on Monday at 03:00, and the first person noticed on Wednesday at 09:15: that is 2 days, 6 hours and 15 minutes, or 54 hours and 15 minutes. From there to the repair it took 35 minutes.

![A time line from Sunday 16:40 to Wednesday 09:50 in Berlin time. The test takes the lock on Sunday. Three copies start at 03:00 on Monday, Tuesday and Wednesday and wait. The customer writes on Wednesday at 09:15 and the repair is at 09:50. A long band is marked as 54 h 15 min without anybody noticing, a very short one as 35 min of repair.](../figures/29-04-timeline.svg "The repair was quick. The long band is the part to work on.")

Being faster at the repair could win some minutes. Noticing earlier could win two days.

## 4. From "why" to a list of things to do

There is rarely one cause. Usually several ordinary things came together, and without any one of them the evening would have been boring. They are called **contributing causes**:

1. The test used the real lock file. No other one was described anywhere.
2. `copy-shop` waits without a limit and without a message.
3. Nobody is told if there is no new copy in the morning.

Each cause can get an **action**. A useful action has an owner, a date, and a check that shows whether it is done:

| Action | Owner | Until | Done when |
| --- | --- | --- | --- |
| The copy gives up after 10 minutes and returns an error | Ines | 8 January | a test with a held lock ends with code 1 |
| A job at 06:00 sends a message if the newest copy is older than 26 hours | Tomas | 5 January | we move a copy away, and the message arrives |

"Be more careful" is not in the table. Nobody can say when it is done. And notice the order: the second action would have helped against this fault **and** against a full disk, a broken network and everything else that prevents a copy. Actions that shorten the long band help against faults that you do not know yet.

## 5. Trade-offs and misconceptions

- **"In the end there must be one root cause."** You can ask "why?" once more after each answer, and stop where it suits you. Different people stop at different places. Richard Cook, a doctor who studied accidents, wrote that a root cause of an accident does not really exist, because several faults were needed.
- **"It was obvious that this would go wrong."** It is obvious now. On Sunday at 16:40 there was no sign. If your text contains "should have seen", ask what exactly was visible at that time, and where.
- **"Without blame" does not mean "without names of things".** Name the tool, the file, the function and the number. Leave out adjectives about people.

Not each small fault needs a postmortem. Agree on a line before: for example lost data, more than 30 minutes without service, or a fault that a customer found first.

**Limit.** A postmortem is a story that you tell afterwards, and a good story feels true. It is as strong as its sources. A line such as "we do not know why the first copy on Monday left no message" is worth more than an invented reason.

## 6. Knowledge Check

1. In a postmortem you read: "The operator typed the wrong number of servers and stopped the whole service." Rewrite it without blame, without hiding the action, and so that a possible repair becomes visible.
2. A log in UTC says: 22:58 update installed. A person in Berlin writes, in summer: "At 00:45 the page became slow." In summer, Berlin is two hours ahead of UTC. What came first, and how many minutes lie between them? What would you have concluded without converting?
3. For the three lost nights, somebody proposes: "We teach everybody how locks work." Judge this action with the three columns owner, date and "done when". Then say which part of the long band it would have shortened.

## 7. Micro-exercise

Take something that went wrong for you in one of the last Chapters and cost you more than half an hour, for example a hunt for a bug. Write its timeline with at least five lines: time, fact, source. Use the times of your files, `history` or your notes, and put a question mark at each guess. Then mark the longest gap between two lines and write one action that would have shortened **this** gap. A good answer names the clock, has no adjective about yourself, and has an action with a check.

## 8. Feedback and correction

Send your timeline, your action and your answers with `READY`. The instructor will take the part of a colleague who asks "so whose fault was it?", and you answer in two sentences. If your action begins with "remember to", look for the place where a machine could remember it.
