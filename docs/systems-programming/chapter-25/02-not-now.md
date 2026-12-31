---
sidebar_label: "02 · Not now"
mdx:
  format: md
---

# Lesson 02 — A read that answers "not now"

> **Chapter 25** · **Phase 1** · **Estimated time**: 20 min

## 1. The first repair makes it worse

Tomas has understood that `read` must not sleep for door 1. He finds a switch for it, and he changes the relay: it goes round all 500 doors and asks each one. Door 1 no longer stops anybody.

An hour later Ines calls. "What is `web-04` calculating?" All doors are silent, it is lunch time, and one processor core is at 100 percent.

## 2. A flag on the descriptor

The switch is a flag with the name `O_NONBLOCK`:

```c
int flags = fcntl(fd, F_GETFL);
fcntl(fd, F_SETFL, flags | O_NONBLOCK);
```

`fcntl` reads and changes settings of an open descriptor. First you fetch the old flags, so that you add one and lose none. From now on the descriptor is **non-blocking**: a call that would have to sleep returns at once with -1, and `errno` is `EAGAIN`. (On Linux, `EWOULDBLOCK` is another name for the same number.)

This is a connection, asked four times. Between the first and the second call the partner sends `badge\n`, and before the last one it says that it has finished:

```text
read = -1   Resource temporarily unavailable
read = 6
read = -1   Resource temporarily unavailable
read = 0
```

So `read` now has four kinds of answers, and each means something different:

| Answer | Meaning | What to do |
| --- | --- | --- |
| above 0 | bytes | use them |
| 0 | the partner sends nothing more, ever | this direction has ended |
| -1, `EAGAIN` | nothing **now** | come back later |
| -1, another reason | the connection is broken | give it up |

The second and the third row are easy to confuse. One says "never again", and the other says "not yet".

You know `EAGAIN` from Chapter 24, after a time limit. There it meant "you have waited long enough". Here nobody has waited at all.

## 3. Writing can say it too

`write` also has a reason to sleep. The kernel keeps a store for each connection, and if the partner does not read, it fills up. Until now, your `write` waited then. A non-blocking one takes what fits:

```text
write = 1000000
write = 1000000
write = 729067
write = -1   Resource temporarily unavailable
```

The partner has read nothing. Four times the program offered 1,000,000 bytes. The kernels have taken 1,000,000 + 1,000,000 + 729,067 = 2,729,067 bytes, and then nothing more.

![Four offers of one million bytes each as bars. The first two are taken completely, of the third 729,067 bytes, of the fourth nothing. The part that was not taken is drawn in orange.](../figures/25-02-write.svg "The orange part is still yours. The kernel has not taken it, and it will not ask for it.")

Look at the third call. It was a success, but only for 729,067 bytes. The other 270,933 are still in your program. Your `write_all` from Chapter 06 would try again at once, get `EAGAIN`, and report an error. With a non-blocking descriptor it is no longer the right tool.

This changes the shape of the whole program. A blocking program keeps its place in the code: when `write` returns, the next line follows. A non-blocking program has to leave in the middle of a job and serve somebody else. So it must **write down where it was**: which bytes are left, and for whom. For every connection you need such a note. In JavaScript the language does this for you behind `await`. In C you do it yourself.

Later the partner reads 1,060,789 bytes. Then the next `write` of 1,000,000 bytes goes through completely.

## 4. Asking 1,650,000 times

Now the lunch break. This is a program that goes round 500 silent descriptors without a pause, for one second:

```text
500 silent descriptors: 1650000 calls in one second, cpu 1000 ms
```

1,650,000 / 500 = 3,300 rounds, and each answer was "not now". The program used 1,000 ms of computing time in 1,000 ms. This is **busy waiting**, which Chapter 22 showed you with threads.

Could it sleep 10 ms after each round? Then it computes less, but a question waits up to 10 ms longer. And it still makes 100 × 500 = 50,000 calls per second for nothing. Any pause is either too long or too short. The program should not guess when to look again. Somebody should tell it. That is Lesson 03.

## 5. Trade-offs and misconceptions

- **`EAGAIN` is no failure.** Print it as an error, and your log is full on the first quiet day. Close the connection because of it, and you throw out every client who thinks for a moment.
- **"Non-blocking is faster."** No byte travels faster. Only your program is free in the meantime.
- **It does nothing for files on a disk.** On an ordinary file, `read` never says `EAGAIN`, with or without the flag. It waits for the disk. Lesson 05 returns to this.
- **The flag belongs to the open connection, not to the number.** If two processes share a descriptor after `fork`, both get the flag. Set it on a terminal, and after your program the next one may stumble over `EAGAIN`. So take care with descriptors 0, 1 and 2.
- **`accept` gives a fresh descriptor.** On Linux it does not inherit the flag from the listening socket. `accept` itself obeys it: if nobody is waiting, it says `EAGAIN`.

**Calling somebody can also wait.** On a non-blocking socket, `connect` does not wait for the answer. It returns -1 with `EINPROGRESS`, "in progress". The connection is there when the socket can be written to. Whether it worked, you ask with `getsockopt` and `SO_ERROR`: 0 means yes, and any other number is the reason. The optional Task needs this.

**Limit.** 2,729,067 bytes is a measured result of one computer, with both ends in one kernel. The kernel changes the size of its stores while a connection lives. Never build on such a number.

## 6. Knowledge Check

1. A program handles every -1 from `read` like the end of the connection. It worked for months with blocking descriptors. Now Tomas switches on `O_NONBLOCK`. What do the users of the 500 doors notice, and when?
2. A program offers 300,000 bytes. The answers of three calls, with some time in between, are 180,000, then -1 with `EAGAIN`, then 90,000. How many bytes does it have to offer in the next call, and from which position? What happens if it starts at the beginning each time?
3. The relay sleeps 50 ms after each round over 500 doors. How many calls per second does it make for nothing? A question and its answer both pass through the relay. How much longer does a person wait in the worst case?

## 7. Micro-exercise

Find out what your terminal does. Write a program of about ten lines: it switches descriptor 0 to non-blocking, then calls `read(0, …)` five times with `sleep(1)` in between, and prints each result with its `errno`. Before you run it, predict the output for three cases: you type nothing, you press Enter after two seconds, and the input is `/etc/hostname` with `<`. Switch the flag back before the program ends. A good answer has the three predictions beside the three outputs, and explains why the third case never shows `EAGAIN`.

## 8. Feedback and correction

Send the outputs and answers with `READY`. The instructor will give you a list of return values and ask for each one what the program must remember. If your loop from question 2 has no position in it, look at the orange part of the figure: somebody has to know where it begins.
