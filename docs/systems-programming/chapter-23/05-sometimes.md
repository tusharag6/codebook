---
sidebar_label: "05 · Sometimes"
mdx:
  format: md
---

# Lesson 05 — Once in a hundred starts

> **Chapter 23** · **Phase 1** · **Estimated time**: 20 min

## 1. Cannot reproduce

"The new door greets some guests in the wrong language, but only until the next start," says a note from the reception. It happens about once in a hundred starts. Tomas starts the program ten times, sees ten correct greetings, and writes "cannot reproduce" on the note.

Two weeks later the note is back. This time Tomas adds a `printf` to see what happens. He starts the program thirty times, and all is well. So he leaves the `printf` in the code and calls it a repair.

"What do you know now that you did not know before?" Ines asks.

## 2. How much is a green test worth?

Suppose that a bug shows itself in 1 of 100 runs. Then one run is good with a chance of 0.99. Ten good runs in a row have the chance 0.99^10 = 0.90. So in 9 of 10 cases, Tomas's ten starts had to look like that. For thirty it is still 0.74.

When may you believe that a repair works? The **rule of three** helps: after `n` good runs and no bad one, you can say with 95 percent confidence that the error comes in fewer than `3 / n` runs.

- After 300 good runs: fewer than 1 in 100. (0.99^300 = 0.05)
- For "fewer than 1 in 10,000" you need 30,000 good runs.

A program that starts 50 times a day needs 600 days for that. You cannot wait for such a bug. You have to make it come.

And the `printf`? A bug that changes when you look at it is called a **heisenbug**. Printing takes time and uses a lock of its own, so all threads move a little. In one test with 10,000 runs each, a bug came 570 times, and with one more line of output only 237 times. **Measured result.**

## 3. Make it come more often

Ines looks for a pair of threads and a moment between two steps. Both door threads ask for the table of greetings, and the first one loads it:

```c
static _Atomic(char *) table;

char *get_table(void)
{
    if (table == NULL)
        table = load_table();
    return table;
}
```

If both find `NULL`, it is loaded twice, and the first thread works with a table that the other one has replaced. Now she tests the idea in three ways:

| How | Loaded twice |
| --- | ---: |
| 10,000 normal runs | 145 |
| 10,000 runs, and 24 other programs keep all cores busy | 2,537 |
| 1,000 runs with `usleep(10000)` between the check and the loading | 1,000 |

**Measured result**, with a small copy of the program that only counts the loading.

![Three bars: 1.45 percent of the runs in the normal case, 25 percent on a busy computer, 100 percent with a pause in the gap.](../figures/23-05-rates.svg "The same bug three times. Only the last line proves where it lies.")

The busy computer makes the bug frequent, because threads are interrupted at more places. That helps you to find it. The pause does more: it is a **proof**. You have said where the gap is, you have made it wide, and the bug came each time. If it had not come, your idea would have been wrong.

## 4. A method in six steps

1. **Do not restart at once.** If the program is still stuck, take the backtrace of all threads. Write down the time, the load, and what came shortly before.
2. **Name the symptom in one sentence, with numbers.** Which thread has not done what? Does it use processor time? All threads or one? Later than usual, or never?
3. **Get the rate up.** More threads, more rounds, a busy computer, tiny pauses at random places.
4. **Make an idea and force it.** Write the order of steps as a table. Then hold a thread at exactly this step, with a pause or better with a test that decides who goes on. Now the bug must come **every time**.
5. **Repair the cause, and run the forced test again.** It must have failed before, and it must be good now. It does not depend on luck any more.
6. **Look for brothers.** The same thought, such as "check, then act", probably stands in other places, too. And write the rule beside the data, so that the next one does not break it.

Step 4 is what separates a repair from a hope. A pause in the program shows the gap. A better test holds the threads from outside, so that nothing in the program must be changed. In the Tasks you will do that yourself.

## 5. Trade-offs and misconceptions

- **Begin with two threads.** In the study from Lesson 03, 101 of the 105 errors needed no more than two threads.
- **"It has gone since I changed something" is not a repair.** If you cannot say which order of steps is impossible now, you have only moved the moment.
- **Tools first, thinking second?** Run the race detector early. It is cheap. But here it is silent: the pointer is atomic. The error is in the thought.
- **A time limit that hides the bug** ("if nothing comes for 5 seconds, try again") can be right as an emergency brake for a customer. Then it must write a line into the log each time, or nobody will ever look for the cause.
- **Sometimes it really is not you.** In 2015, programs on certain servers slept for ever, because the Linux kernel itself could lose a wake-up. But believe that only at the very end.

**Limit.** A forced test proves that **this** order is harmless now. It says nothing about orders that you did not think of. That is why step 6 needs an invariant and not a longer test.

## 6. Knowledge Check

1. A bug comes in 1 of 1,000 runs. A run takes 0.5 seconds. How many good runs do you need after your repair for the rule of three, and how long does that take? What could you do instead with the same time?
2. Tomas finds that the bug never comes if he starts the program with only one core. Is that a repair, a proof, or a hint? What does it tell you, and what not?
3. A colleague puts `usleep(10000)` between two lines, and after 1,000 runs the bug has not come once. Give two different explanations.

## 7. Micro-exercise

Build the program from section 3 yourself, with two threads and `get_table`. Instead of loading, let it count in an `atomic_int` and return the address of any variable. Measure the rate three times: 1,000 normal runs, 1,000 runs while you compile something large or run a few endless loops beside it, and 1,000 runs with a pause. This line counts: `for i in $(seq 1000); do ./once; done | sort | uniq -c`. Then repair it, leave the pause in the code, and run it again. A good answer has the four results, the table of steps for the bug, and a sentence that says which order your repair makes impossible. End your endless loops by their PIDs.

## 8. Feedback and correction

Send your four numbers, the table and the answers with `READY`. The instructor will tell you a symptom in one sentence, and you say which step of the method comes first and what you would write down. If your repair only made the pause harmless, for example by checking a second time without a lock, look for the gap that is left behind the second check.
