---
sidebar_label: "02 · One idea and its enemy"
mdx:
  format: md
---

# Lesson 02 — One idea, and what would refute it

> **Chapter 29** · **Phase 1** · **Estimated time**: 25 min

## 1. Three people, three certain answers

`desk` is broken for the third time. Everybody at the table knows why.

Mia from the parcel desk: "It is December. We have too many customers." Tomas: "Last week's update has lowered the limit." Ines says nothing and writes a third sentence under the two others: "It opens files and does not close them."

All three sentences explain the message `Too many open files`. And all three people can point to something that fits: there **are** many customers, there **was** an update, and programs **do** forget to close. If fitting were enough, everybody would be right.

## 2. Why is a fitting fact worth so little?

Tomas looks for something that supports his idea, and he finds it: the update came on Thursday, the trouble on Monday. He feels better now. But the other two ideas predict the same: December also began before Monday, and a forgotten `close` could have been in the update.

An observation that every idea predicts tells you nothing. The useful ones are those where the ideas **disagree**.

An idea about the cause, stated so clearly that an observation could prove it wrong, is a **hypothesis**. "Something is strange with the files" is none, because nothing could ever contradict it. "The limit is lower than 1,024" is one. You can look, and it can lose.

## 3. Let the ideas make predictions

Give each hypothesis a row, and each observation a column. Then fill in what you **would** see if the hypothesis were true. Do this before you look:

| If this is true ... | `limits` says | The list of descriptors shows | With no customer for 5 seconds |
| --- | --- | --- | --- |
| Too many customers | 1,024 | many different parcels, connections | the number falls |
| The limit was lowered | less than 1,024 | a normal number | it stays the same |
| Files are not closed | 1,024 | the same files several times | it does not fall |

Read the columns. The first one separates row 2 from the others. The second one separates row 1 from row 3. No column separates everything, but two of them together do. This table takes two minutes and saves an hour.

Then choose the observation that is **cheap** and removes the **most** rows. Here all three only read. If one of them needed a restart or a debugger, it would come last.

## 4. The observation decides

Ines uses the small copy from Lesson 01, where one lost file per second makes the waiting short. Its limit was set to 64 on purpose, and nobody asks it for anything:

```text
$ ls /proc/8/fd | grep -c parcels
39
$ ls /proc/8/fd | grep -c parcels          five seconds later
44
$ ls /proc/8/fd | tail -n +3 | head -n 4
lr-x------ 1 root root 64 2026-12-24 18:55 10 -> /srv/parcels/4000.txt
lr-x------ 1 root root 64 2026-12-24 18:55 11 -> /srv/parcels/4001.txt
lr-x------ 1 root root 64 2026-12-24 18:55 12 -> /srv/parcels/4002.txt
lr-x------ 1 root root 64 2026-12-24 18:55 13 -> /srv/parcels/4000.txt
```

![A table with three hypotheses as rows and three observations as columns. The row about customers is struck out by the column with the repeated files and by the growing number. The row about the limit is struck out by the unchanged limit. The row about files that are not closed has no contradiction.](../figures/29-02-three-ideas.svg "One contradiction removes an idea. The last row is not proven. It has survived.")

"Too many customers" is out: the number grew from 39 to 44 with no customer at all. On `web-04`, `limits` said 1,024, so the lowered limit is out as well. And descriptor 10 and descriptor 13 are the same file, opened twice.

Look at the arithmetic too. `(44 - 39) / 5 s = 1` file per second. With 44 parcel files open and a few other descriptors, the limit of 64 is 16 to 20 seconds away. When Ines looked again after 22 seconds, all 64 were in use. A prediction **with a number** that comes true is worth much more than a story that fits.

Notice what Ines may say now. Not "it is proven", but: "Two ideas are contradicted by what I saw, one is left, and it has predicted a number." To be sure, she repairs the code and watches the number stay the same.

## 5. Trade-offs and misconceptions

- **"I found the update in the log, so it was the update."** Two things at the same time may be cause and effect, may have a common cause, or may be chance. "What changed last?" is a good question to **get** a hypothesis. It does not test one.
- **"I was wrong, so I lost time."** A refuted idea makes the search smaller, for you and for everybody who reads your notes. Write it down with the observation. In this Chapter every report asks for one.
- **Changing three things at once** gives you a working server and no knowledge. Change one, look, and put it back if it did not help.
- **One symptom can have two causes,** and one cause can have three symptoms. If an idea explains only half of what you see, write the other half on a list.

How many ideas do you need? One is dangerous, because then you only look for support. Ten cost too much. Two or three that predict different things are a good start. If you cannot think of a second one, ask: "What would have to be true if I am wrong?"

**Limit.** This works if your observation is true. A wrong clock, a tool with a mistake or a look at the wrong computer refutes a correct idea. If a result surprises you, first check the observation in a second way. That is one reason why you have compared your tools with the real ones in each Chapter.

## 6. Knowledge Check

1. A backup takes four hours in place of one. Two hypotheses: "there is more data now", and "the network has become slower". Name one observation that both predict and one that separates them. Say for the second one what each hypothesis predicts.
2. A small copy of another program has a limit of 256 descriptors. You count 130 open files at 10:00:00 and 142 at 10:00:30, and it has 6 other descriptors. If your idea of an even loss is right, at what time will it fail? What do you conclude if it is still running at 10:10?
3. A colleague writes: "The server is slow because of a problem in the kernel." Turn this into a hypothesis that could lose, and name the observation that would make it lose.

## 7. Micro-exercise

Take a real riddle from your own computer or from an earlier Chapter: a test that was red, a program that was slow, a page that did not load. Write the table of section 3 for it with at least two hypotheses and two observations, and fill in every field **before** you look again. Then make the observations. A good answer has the table, marks the column that decided, and contains one sentence about a hypothesis that you had believed and that lost. If you have no riddle, use this one: `ls` in a folder prints nothing, although a friend says that a file was put there.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will play the person who loves the losing hypothesis, and you defend the observation against it. If two rows of your table have the same entry in every column, you have written one idea in two ways, or you still need another observation.
