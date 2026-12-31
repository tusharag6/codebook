---
sidebar_label: "01 · A read that waits for one"
mdx:
  format: md
---

# Lesson 01 — One silent door stops the hall

> **Chapter 25** · **Phase 1** · **Estimated time**: 20 min

## 1. Three seconds for a badge

Hall 4 is new, and its doors have a network of their own. They cannot reach `web-03`. Only `web-04` stands in both networks. So Tomas writes a small program for `web-04`, the relay. It accepts a connection from a door, reads the question, and passes it on.

On the first morning, people wait in front of doors 2 and 3. He measures:

```text
door 2: answer after 2901 ms
door 3: answer after 2801 ms
```

Nothing is overloaded. The computer is idle. Door 1 was the first to connect, and it has said nothing at all. After three seconds it gives up, and in the same moment the other two get their answers.

## 2. A read waits for one descriptor

The relay looks like this:

```text
for ever:
    fd = accept(…)
    while read(fd, …) gives bytes: answer them
    close(fd)
```

Door 1 connects, and `accept` returns. Then the program calls `read` for door 1. There is nothing to read, so the kernel puts the program to sleep (state `S`, Chapter 13). It wakes up when door 1 sends something or hangs up. A call that sleeps until it can do its work is a **blocking call**.

Doors 2 and 3 are connected as well. Their questions lie in the kernel, and `ss` shows `ESTAB`. But the only one who could read them sleeps, and it sleeps **for door 1**. The fault is not the waiting. The fault is that `read` names one descriptor, and the program needs to wait for several.

You met this in Chapter 24. `nc` had to wait for the keyboard and for the partner, and you needed a second process or a second thread.

## 3. One helper for each wait

So give every wait its own thread. Then door 1 puts only its own thread to sleep. This works, it is easy to read, and many good servers do it. What does it cost?

This is a program before and after it starts 1,000 threads which all sleep in `read`:

| | Threads | `VmSize`, reserved | `VmRSS`, really there |
| --- | ---: | ---: | ---: |
| before | 1 | 2,780 kB | 1,944 kB |
| after | 1,001 | 8,199,044 kB | 14,356 kB |

Each thread reserves 8,192 kB for its stack. That makes 1,000 × 8,192 kB = 8,192,000 kB, or about 8 GB. It sounds terrible, but Chapter 15 taught you to look at the other column. Memory is given when it is touched. Really there are (14,356 − 1,944) / 1,000 = 12.4 kB per thread. The kernel has its own notes for each thread, and these are not in the table.

So 1,000 sleeping threads are no problem today. The price rises with three things:

- **Number.** A relay has two directions per door, and so two waits. 10,000 doors would need 20,000 threads. Systems have limits for this.
- **Used stack.** If each thread has once used 400 kB of its stack, this memory stays there.
- **Changes.** When many threads have a little to do, the processor changes from one to the next all the time. One change was measured at 1.2 to 1.5 millionths of a second on a computer of 2018. The data in the CPU caches (Chapter 20) has to be collected again on top of that.

And all of this buys only **waiting**. Almost all the threads sleep, almost all the time.

## 4. What one thread would need

![On the left, three doors with one thread each. Two threads sleep and one works. On the right, three doors and one thread. It sleeps in one place, and any of the three doors can wake it.](../figures/25-01-waiting.svg "The left side has three places to sleep. The right side has one.")

Look at the picture on the right. One thread serves all doors. It can do that because each door needs only a few millionths of a second of work, and then nothing for minutes. But two things must change:

1. **No call may put the program to sleep for one door alone.** If there is nothing to read, `read` must say so and return. This is Lesson 02.
2. **There must be one place to sleep for all doors.** The program has to say "wake me when anything happens at any of these". This is Lesson 03.

With both, a silent door costs one descriptor and a few notes, but no thread and no time.

Around the year 2000, this question got a name. A web page called "The C10K problem" collected the ways in which one computer could serve 10,000 clients at the same time. Most fast web servers of today use one of them.

## 5. Trade-offs and misconceptions

- **"Threads are slow, one thread is fast."** For 20 doors you will measure no difference. Then the version that is easier to read is the better one.
- **"A silent client does nothing, so it costs nothing."** With one thread per client it costs a thread. A stranger who opens many connections and says nothing can use up all of them. This is a known attack with the name Slowloris.
- **"A time limit solves it."** With `SO_RCVTIMEO` from Chapter 24, door 1 would cost each round 2 seconds in place of 3. The others still wait for it.
- **One thread uses one processor core.** For waiting that is enough. For calculating it is not, and Lesson 05 comes back to that.

**Limit.** The table counts sleeping threads on one computer with 8 MB stacks. Other systems choose other sizes, and threads that work need more than 12.4 kB. Measure your own program before you decide.

## 6. Knowledge Check

1. A relay works as in section 2, one door after the other. Door A connects at second 0, and sends its question at second 5. Door B connects and asks at second 1, door C at second 2. Each door closes the connection as soon as it has its answer, and the work itself takes no time. When does each door get its answer?
2. The relay gets two threads for each door, and there are 3,000 doors, all silent. Calculate the reserved memory and the memory that is really there, with the values from section 3. Which of the two has to fit into the computer?
3. A program from Chapter 22 has a pool of 8 threads. Each thread serves one door until it hangs up. Eight doors connect and say nothing. What does the ninth door notice, and at which moment? What does `ss` show for it?

## 7. Micro-exercise

Look at how the programs on your Ubuntu wait. Run `ps -eo nlwp,stat,rss,comm --sort=-nlwp | head`: `nlwp` is the number of threads. Take the program with the most threads. List its threads with `ps -T -o tid,stat,comm -p PID`, and count how many are running and how many sleep. Then choose one sleeping thread of a program that belongs to you, and read `/proc/PID/task/TID/wchan` to see what it waits for. If you have nothing suitable, use `python3 -m http.server 0 --bind 127.0.0.1`. A good answer names the program, the two numbers, and one sentence on what it would mean if all of these threads were ready to work at the same time.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will let a different door be the silent one and ask you for the new times. If you wrote that the relay was too slow, look at section 1 again: for almost three seconds it did not do anything.
