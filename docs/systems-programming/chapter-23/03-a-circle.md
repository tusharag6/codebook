---
sidebar_label: "03 · A circle"
mdx:
  format: md
---

# Lesson 03 — After you. No, after you

> **Chapter 23** · **Phase 1** · **Estimated time**: 20 min

## 1. No error, no work

The program `names` keeps the names of the doors. One thread belongs to the office and gives doors new names. Another one belongs to the printer. At 09:20 the printer stops in the middle of a list, and the office cannot change a name any more. `ps` shows what Ines expected:

```text
STAT     TIME CMD
Sl+  00:00:00 ./names
```

It sleeps and uses no processor time. Tomas wants to start it again. "Then it works, and we know nothing," Ines says. "It is stuck. That is the best moment to ask it."

## 2. Ask each thread what it is waiting for

She stops the program in `gdb` and asks for the call stack of every thread:

```text
(gdb) thread apply all backtrace
```

The answer is long. These are the important lines:

```text
Thread 3 (Thread 0x7ffff73fe6c0 (LWP 130675) "names"):
#3  ___pthread_mutex_lock (mutex=0x555555558080 <doors>)
#4  0x00005555555552e9 in print_page () at names.c:27

Thread 2 (Thread 0x7ffff7bff6c0 (LWP 130674) "names"):
#3  ___pthread_mutex_lock (mutex=0x5555555580c0 <log_>)
#4  0x0000555555555240 in write_log () at names.c:12
#5  0x000055555555529e in rename_door (to=0x555555556004 "harbour") at names.c:20
```

Both threads stand in `pthread_mutex_lock`. Thread 3 wants `doors`, thread 2 wants `log_`. Who has them? The C library writes the owner into the lock:

```text
(gdb) print doors.__data.__owner
$1 = 130674
(gdb) print log_.__data.__owner
$2 = 130675
```

`LWP` is the number that the kernel gives a thread. So thread 2 (130674) has `doors` and wants `log_`. Thread 3 (130675) has `log_` and wants `doors`. Each one waits for the other. Such a circle is a **deadlock**. You met one with pipes in Chapter 11.

![Two threads and two locks form a circle. Thread 2 holds doors and wants log. Thread 3 holds log and wants doors.](../figures/23-03-circle.svg "Follow the arrows, and you come back to where you began.")

## 3. Two harmless functions

Here is the important part of the code:

```c
static void write_log(void)      { lock(&log_);  lines++;  unlock(&log_); }

static void rename_door(const char *to)
{
    lock(&doors);
    strcpy(name, to);
    write_log();                 /* takes log_ while doors is held */
    unlock(&doors);
}
static void print_page(void)
{
    lock(&log_);
    lock(&doors);                /* takes doors while log_ is held */
    strcpy(copy, name);
    unlock(&doors);
    lines++;
    unlock(&log_);
}
```

Each function is correct alone. Every variable has its lock, and each lock is given back. In `rename_door`, the second lock is not even visible. It hides in `write_log`. The error is in no single function. It is in the **pair**.

A deadlock needs four things at the same time:

1. Only one thread can have the thing.
2. A thread keeps what it has while it waits for more.
3. Nobody can take it away from the thread.
4. The waiting forms a circle.

If one of the four is missing, there is no deadlock. So each repair removes one of them.

## 4. How often, and how to make it impossible

If each thread did its work once, 1 of 1,000 runs got stuck. With 100,000 rounds per run, 5 of 5 runs got stuck. **Measured result.** Only the number of chances is different.

| Repair | Removes | Price |
| --- | --- | --- |
| **One order for all locks.** Here for example: whoever needs both takes `doors` first. | the circle | Everybody must know the order. |
| **Hold only one at a time.** Copy the name under `doors`, give it back, then write the log. | keeping while waiting | Between the two sections the world can change. The invariant must allow that. |
| **Try, and give back.** `pthread_mutex_trylock` returns at once with an error if the lock is taken. Then give back what you have, and begin again. | keeping while waiting | Two threads can try and give back again and again in the same rhythm, and nobody gets on. This is a **livelock**. |

The first one is the usual one. Write the order into the code beside the locks, as you did with invariants: `// order: doors before log_`. Then a circle cannot be built, because all arrows lead in the same direction.

The race detector from Chapter 21 also writes down in which order locks are taken. After one round that **went well**, it said:

```text
WARNING: ThreadSanitizer: lock-order-inversion (potential deadlock)
  Cycle in lock order graph: M0 => M1 => M0
```

## 5. Trade-offs and misconceptions

- **"The locks are held only for a microsecond, so it cannot happen."** The time makes it rare, not impossible. A program with 1,000 rounds per second has 86 million chances per day.
- **A single thread is enough.** If a function holds a normal mutex and calls another one that takes the same mutex, the circle has one member. In a study of 105 real errors in four large programs, 7 of the 31 deadlocks needed only one thread.
- **Not only mutexes.** A full pipe, a `pthread_join` or a full queue is also something to wait for. For such a circle the detector is blind, and `gdb` still helps.
- **Do not call foreign code while you hold a lock.** You do not know which locks it takes. `write_log` was only a small helper.
- **A restart is not a repair.** But if you must restart now, take the backtrace first.

**Limit.** The detector knows only orders that it has seen. If `print_page` never runs in your test, it reports nothing. It can also report a circle that a third lock around both makes harmless. And the field `__owner` belongs to the inside of the C library on Linux. Use it for looking, never in a program.

## 6. Knowledge Check

1. A program has the locks A, B and C. Thread 1 takes A, then B. Thread 2 takes B, then C. Thread 3 takes C, then A. Every two of them get on well with each other. Can the three get stuck? Draw who has what. Then change **one** thread so that it cannot happen.
2. Tomas repairs `print_page` in a different way: he gives `log_` back before he takes `doors`, and takes `log_` again after it for `lines++`. Which of the four points has gone? What could a reader of the log see now that was impossible before?
3. In `gdb`, thread 4 has the lock `money`, and its top line is `read` in a function `ask_bank`. Eleven threads wait for `money`. Is this a deadlock? What would you look at next?

## 7. Micro-exercise

Be the debugger. A program with four threads stands still, and you have this list:

```text
T1  has  stock          wants  orders
T2  has  prices         wants  stock
T3  has  nothing        wants  prices
T4  has  orders, mail   wants  prices
```

Draw threads and locks as boxes and the waiting as arrows. Find the circle, and say which thread waits without being a part of it. The code of the four always takes locks in the order in which they stand in this list, first the ones they have, then the one they want. Write a single order for `stock`, `orders`, `prices` and `mail` that would have prevented this, and say which threads must change their code. A good answer has the circle, the order, and a check of all four threads against it. Is there more than one possible order?

## 8. Feedback and correction

Send your drawing and answers with `READY`. The instructor will add a fifth thread and ask whether your order still works. If you proposed "one lock for everything", that is right and often the best repair: say what it costs in this program, and which of the four points it removes.
