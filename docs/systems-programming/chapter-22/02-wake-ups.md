---
sidebar_label: "02 · Wake ups"
mdx:
  format: md
---

# Lesson 02 — One press, and it never stops ringing

> **Chapter 22** · **Phase 1** · **Estimated time**: 20 min

## 1. Sixty million messages

In the evening many people ring at the same time, so Tomas gives `bell` three senders instead of one. Before it goes to `web-03`, he tests it with 300,000 presses. One second after the last press he counts:

```text
pressed 300000, sent 59847791, waiting -59547791
```

Almost 60 million messages, and the program was still sending.

He had also changed one word. `while` had looked wrong to him, because the sender takes only one press. He wrote `if`:

```c
pthread_mutex_lock(&lock);
if (waiting == 0) pthread_cond_wait(&more, &lock);
waiting--;
pthread_mutex_unlock(&lock);
send_message();
```

## 2. It happened only once

The test program also counted how often a sender came back from `wait` and found 0 presses. In three runs, each with 55 to 60 million wrong messages, the answer was each time: **once**.

Once is enough. The sender takes a press that is not there, and `waiting` becomes -1. From now on `waiting == 0` is false. No sender ever sleeps again. Each one takes away 1 and sends, as fast as it can.

So the question is: how can `wait` return, and there is nothing?

## 3. A call is not a promise

Remember what happens after a `signal`. The sleeper is awake, but it has to get the lock like everybody else. Sender B was not sleeping. It has just finished its message and comes back for more:

| Step | Panel | Sender A | Sender B | `waiting` |
| ---: | --- | --- | --- | ---: |
| 1 | | finds 0, sleeps | sends a message | 0 |
| 2 | adds 1, calls | | | 1 |
| 3 | | awake, wants the lock | | 1 |
| 4 | | | is faster, takes the press | 0 |
| 5 | | gets the lock, `wait` returns | | 0 |
| 6 | | takes a press | | **-1** |

This is a **stolen wake-up**. Nobody did anything forbidden.

There is a second way. The POSIX page for `pthread_cond_wait` allows the function to return although nobody has called at all. This is a **spurious wakeup**. It makes some implementations simpler and faster. How often it happens on your computer, the page does not say.

The answer to both is the same. When `wait` returns, it says only: **look again**. So the thread looks again, and if there is nothing, it sleeps again:

```c
while (waiting == 0) pthread_cond_wait(&more, &lock);
```

With this one word, the same test ended with 300,000 messages, and `waiting` was 0. Read the line as a sentence about what comes after it: *here `waiting` is not 0, and I have the lock.*

## 4. The call that nobody heard

Tomas is careful now. He also wants to hold the lock as briefly as possible, and cuts the sender into two critical sections:

```c
pthread_mutex_lock(&lock);
bool nothing = waiting == 0;
pthread_mutex_unlock(&lock);
/* here */
if (nothing) {
    pthread_mutex_lock(&lock);
    pthread_cond_wait(&more, &lock);
    pthread_mutex_unlock(&lock);
}
```

After that, the sender takes a press if there is one, and begins again. He tests with one sender. The panel gives the next press only when the last one has been sent. Six runs, and each one stands still after a while, at press number:

```text
86   252   146   64   36   49
```

Each time `waiting` was 1 and the sender was asleep. The press had come at the place marked `/* here */`. The sender had decided to sleep, but it did not sleep yet. So the call found nobody, and it was forgotten. This is a **lost wake-up**.

![Two timelines. Above, sender A is called, but B takes the press first, and A finds nothing. Below, the sender looks, the panel adds a press and calls, and only then the sender falls asleep, with one press waiting.](../figures/22-02-wakeups.svg "Above, the call comes and the press is gone. Below, the press is there and the call is gone.")

That is why `pthread_cond_wait` gets the lock as its second value. Checking and falling asleep must be **one** critical section. If the panel needs the same lock to add a press, it can do so before the check or after the sleeper lies down. It never fits in between.

Together this gives three rules:

1. Check the condition with the lock held, and call `wait` without giving the lock back.
2. Check it in a `while`.
3. Change the data with the same lock held, and call afterwards.

## 5. Trade-offs and misconceptions

- **"Then I use `sleep` or a time limit as a safety net" hides the error.** A wait that ends by itself after one second repairs every lost call, one second too late. The bell is slow now and then, and nobody knows why.
- **`signal` before or after `unlock`? Both are right.** The change must be under the lock. The call may come after it.
- **`signal` or `broadcast`?** Use `signal` if one more thing is there and any one of the sleepers can deal with it. Use `broadcast` if the news is for all, or if the sleepers wait for different things. When in doubt, `broadcast` is never wrong with a `while`. It only costs time: all wake up, one finds something, the others lie down again.
- **"It worked 251 times" proves nothing.** The gap was there each time. Only the press was not.
- **The race detector is silent** in the run with -59,547,791. Every access has the lock. It is a race condition without a data race, as in Chapter 21.

**Limit.** The numbers in section 4 come from a test in which presses come very quickly after each other. With one press per minute, the gap may be hit once in a year. That does not make the program better. It makes the error harder to find, and Chapter 23 gives you such a case.

## 6. Knowledge Check

1. Three senders sleep and `waiting` is 0. One press arrives, and the panel calls `broadcast` instead of `signal`. What is `waiting` after all three have woken up, once with `if` and once with `while`? How many messages have they sent by then?
2. In section 4, the sender sleeps and one press is waiting. Forty seconds later the next person rings. Tell what happens to both presses. What will the first person say about this bell?
3. A colleague's sender follows all the rules. Their panel does `waiting++` without the lock and then `signal`, "because it is only one line". Find an order of steps in which the sender sleeps although `waiting` is 1. There is another error in this line, too. Which one?

## 7. Micro-exercise

A car park has a gate. `int places = 0;` says how many places are free. Cars that find none sleep. This is the code, and the lock is right everywhere:

```c
void enter(void) { pthread_mutex_lock(&lock); while (places == 0) pthread_cond_wait(&space, &lock); places--; pthread_mutex_unlock(&lock); }
void leave(void) { pthread_mutex_lock(&lock); places++; if (places == 1) pthread_cond_signal(&space); pthread_mutex_unlock(&lock); }
```

The author says: "I need to call only when there was no place before. Otherwise nobody can be sleeping." Two cars sleep at the gate, and two cars leave quickly, one after the other. Make a table like the one in section 3, with the columns car A, car B, leaving, `places`. A good answer shows a final state in which a car sleeps beside a free place, names the wrong half of the author's sentence, and gives a repair that changes only one line.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will move one `lock` or one `signal` in your repaired version and ask whether a call can be lost now. If you repaired section 1 with "check that `waiting` does not go below 0", that is close: say where a thread goes when the check fails, and you have the `while`.
