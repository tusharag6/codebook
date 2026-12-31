---
sidebar_label: "01 · Sleep until called"
mdx:
  format: md
---

# Lesson 01 — Very busy with nothing

> **Chapter 22** · **Phase 1** · **Estimated time**: 20 min

## 1. Nobody rang tonight

Harborline has a new customer: 60 apartment houses. Each house gets a panel with bell buttons. Whoever presses one makes a phone ring upstairs. The program `bell` on `web-03` brings the two together.

At 03:10 Ines looks at the server, because it is slow. In the last hour not one person has rung. And `bell` uses a whole processor core, 100 percent of it, without a pause.

## 2. Are we there yet?

`bell` has two threads. The thread `panel` receives each press and adds 1 to `waiting`. The thread `sender` tells the phone. Both use the lock, as in Chapter 21. This is the sender, written by Tomas:

```c
for (;;) {
    bool found = false;
    pthread_mutex_lock(&lock);
    if (waiting > 0) { waiting--; found = true; }
    pthread_mutex_unlock(&lock);
    if (found) send_message();
}
```

It is correct, and it is a child on the back seat: are we there yet, are we there yet. A test program with the same loop received 50 presses in 5 seconds. For these 50 presses it looked **657,948,402 times**. This is called **busy waiting**.

So let it sleep a little after each look that finds nothing, with `usleep`. Then it uses less, but a press that comes during the nap has to wait for its end:

| After a look without success | Processor time in 5 s | Looks | Delay of a press, average | Longest |
| --- | ---: | ---: | ---: | ---: |
| Look again at once | 5,031 ms | 657,948,402 | 0.01 ms | 0.05 ms |
| Sleep 1 ms | 113 ms | 4,555 | 0.5 ms | 1.1 ms |
| Sleep 10 ms | 17 ms | 547 | 5.3 ms | 9.8 ms |
| Sleep 100 ms | 4 ms | 101 | 72 ms | 99 ms |

**Measured results.** In the last row, presses and naps had the same rhythm, so its average is partly luck. Every row is a compromise. A long nap makes the bell late, and a short nap works all night for nothing. Both come from the same mistake: the sender has to **guess** when something happens. But somebody knows it exactly. `panel` knows.

## 3. Sleep until somebody calls

A **condition variable** is a place where threads sleep until another thread calls them. It stands beside a lock and the data that this lock protects:

```c
int waiting = 0;                                    // protected by lock
pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
pthread_cond_t more = PTHREAD_COND_INITIALIZER;     // called when waiting has grown
```

There are three calls:

- **`pthread_cond_wait(&more, &lock)`** sleeps. The thread must hold the lock when it calls this.
- **`pthread_cond_signal(&more)`** wakes one thread that sleeps there. POSIX, the standard, says "at least one". It is not a signal of Chapter 12.
- **`pthread_cond_broadcast(&more)`** wakes all of them.

Now the two threads look like this:

```c
/* panel, for each press */
pthread_mutex_lock(&lock);
waiting++;
pthread_cond_signal(&more);
pthread_mutex_unlock(&lock);

/* sender, for ever */
pthread_mutex_lock(&lock);
while (waiting == 0) pthread_cond_wait(&more, &lock);
waiting--;
pthread_mutex_unlock(&lock);
send_message();
```

**Why does `wait` want the lock?** If the sender slept and kept the lock, `panel` could never add a press. Both would stand still for ever. So `pthread_cond_wait` does three things:

1. It gives the lock back **and** falls asleep, as one step.
2. It sleeps. The kernel does not give it a processor.
3. After the call, it takes the lock again. Only then does it return.

So before and after the line, the sender holds the lock. In between, it does not.

## 4. One press, step by step

```text
sender: lock            waiting is 0
sender: wait            gives the lock back, sleeps
panel:  lock            waiting = 1
panel:  signal          the sender is awake now, but the lock is taken
panel:  unlock
sender: has the lock    wait returns, waiting is 1
sender: waiting = 0, unlock, send
```

![Time from left to right. The sender holds the lock, finds 0 and sleeps. The panel takes the lock, sets waiting to 1, signals and unlocks. The sender wakes, takes the lock, sets waiting to 0 and sends.](../figures/22-01-sleep.svg "Follow the lock. At no moment do both rows hold it.")

The same test, 50 presses in 5 seconds, with this version: **6 ms** of processor time, 100 looks, 0.07 ms average delay, 0.13 ms at the longest. It uses about as little as a nap of 100 ms, and it is a thousand times quicker.

You already know calls that sleep in this way. `waitpid` sleeps until a child ends, and `read` sleeps until a pipe has bytes. The kernel makes the call there, because it knows about children and pipes. It knows nothing about your variable `waiting`. So here one of your own threads has to call.

## 5. Trade-offs and misconceptions

- **"The condition variable knows whether there is a press" is wrong.** It stores nothing. If nobody sleeps there at the moment of a `signal`, nothing happens, and the call is forgotten. The number in `waiting` is what remains.
- **"After `signal`, the sender runs at once" is wrong, too.** It is only allowed to run again. It still needs the lock and a processor, and other threads may be faster.
- **Every change needs its call.** If a new part of the program raises `waiting` and forgets the `signal`, the sender sleeps although there is work. No tool reports it. So write beside the variable who calls when, as in the first code block of section 3.
- **Waking up has a price.** The 0.07 ms are the time until the kernel has the sleeping thread on a processor again. Some programs that must react within a few microseconds look a short time before they sleep. For a bell this would be silly.
- **Looking again and again is right if nobody can call you.** A file on another company's server does not know your lock. There you choose a nap, and the table in section 2 shows what you choose.

**Limit.** These numbers come from one computer with one sender and little to do. And one word in the new code may look strange to you: there is a `while` where an `if` seems to be enough. The next Lesson shows what this word is for.

## 6. Knowledge Check

1. A program looks every 20 ms whether a door has reported. How many looks is that in one hour? How late does it see a report on average, and at worst?
2. Somebody writes their own `my_wait`, which sleeps without giving the lock back. Tell the story of the next press, step by step. Which of the two threads stands still, and at which line?
3. `panel` is quick: it adds three presses and calls `signal` three times, while the sender is busy in `send_message` and nobody sleeps. What does the condition variable know about these three calls? How many messages does the sender send afterwards, and why?

## 7. Micro-exercise

Write a program with one extra thread, the cook. The cook sleeps for 3 seconds, then sets `ready = 1` under a lock. `main` waits for this and prints `eat`. Build three versions of the waiting: look again at once; look with `usleep(500000)` in between; with a condition variable. Predict `real` and `user` for each one, then run each with `time`. A good answer is a table with predicted and measured values, the exact place of your `signal`, and one sentence that says what happens in your third version if the cook is ready **before** `main` looks for the first time.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will take one line out of your third version and ask who sleeps now, and until when. If you wrote that the condition variable remembers a call, look at question 3 again: where is the information that something has happened, and who protects it?
