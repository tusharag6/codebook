---
sidebar_label: "03 · One place to sleep"
mdx:
  format: md
---

# Lesson 03 — One place to sleep

> **Chapter 25** · **Phase 1** · **Estimated time**: 25 min

## 1. Who knows it already?

500 doors, and the relay asks each of them 3,300 times per second. "Not now", say 499 of them, and mostly all 500.

"Who knows first that door 12 has sent something?" asks Ines. The bytes come from the network, and the kernel puts them into the store of this connection. So the kernel knows it. The kernel could simply say it.

## 2. A list in the kernel

You give the kernel a list of descriptors once, and then you ask only one question: "Is there anything for me?" If there is not, you sleep. Linux calls this **epoll**, and it consists of three calls:

```c
int list = epoll_create1(0);

struct epoll_event wish = {.events = EPOLLIN, .data.fd = door};
epoll_ctl(list, EPOLL_CTL_ADD, door, &wish);

struct epoll_event ready[64];
int n = epoll_wait(list, ready, 64, -1);
```

- `epoll_create1` makes the list. It is a descriptor itself, and you close it like any other.
- `epoll_ctl` changes the list: `EPOLL_CTL_ADD`, `EPOLL_CTL_MOD` for a new wish, `EPOLL_CTL_DEL`. The wish `EPOLLIN` means "when I can read", and `EPOLLOUT` means "when I can write".
- `epoll_wait` sleeps until at least one descriptor is ready. It fills `ready` with up to 64 entries and returns their number. The last argument is a time limit in milliseconds, and -1 means none. If the program was stopped and goes on, the call can return -1 with `EINTR` (Chapter 12). Then simply call it again.

In `data` you give the kernel a note of your own, a number or a pointer. It comes back unchanged with each entry. That is how you know whose turn it is.

A descriptor is **ready** if the call would not sleep now. That does not promise bytes. The end of the connection also makes a descriptor ready for reading, because `read` can return 0 at once.

With this, 500 silent doors cost 0.04 ms of computing time per second in our measurement, instead of 1,000.

## 3. The program becomes a loop

```text
for ever:
    n = epoll_wait(…)          the only place to sleep
    for each of the n entries:
        do what is possible for it now, without sleeping
```

This shape is called an **event loop**. You have used one for years: Node.js runs your JavaScript in exactly such a loop, and on Linux it is `epoll` that wakes it up.

![A circle of three stations: sleep in epoll_wait, get a list with door 12 and door 31, serve each of them briefly, then back to sleep. Beside it 500 doors, of which two are marked.](../figures/25-03-loop.svg "Everything happens between two visits to the same place. As long as one door is being served, all others wait.")

## 4. Ready, and still ready

Door 12 sends 26 bytes, `door-12 open\ndoor-12 shut\n`. The program reads at most 10 bytes per entry. Its descriptor is 21:

```text
wait: fd 21 IN    read = 10
wait: fd 21 IN    read = 10
wait: fd 21 IN    read = 6
wait: nothing for 1001 ms
```

You did not read everything, so the kernel reports it again. It reports a **state**: as long as something is there, the descriptor is ready. This is called **level-triggered**, and it is what you get without asking.

The other way reports a **change**. With the flag `EPOLLET`, the same 26 bytes look like this. Here the descriptor is 31:

```text
wait: fd 31 IN    read = 10
wait: nothing for 1008 ms
```

There are 16 bytes left, and nobody tells you. The kernel has reported the arrival, once. This is **edge-triggered**. If you use it, you have to read after each report until `EAGAIN` comes. It saves reports, and it punishes every forgotten byte with a connection that hangs.

**Level-triggered has a trap of its own.** A connection with free space in the kernel can be written to, and that is almost always. Here a program wishes for `EPOLLOUT` although it has nothing to write:

```text
OUT with nothing to write: 1256223 wake-ups in one second
```

That is busy waiting again, this time with `epoll`. The rule: **wish only for what you could use at this moment.** You have bytes for this partner? Then wish for `EPOLLOUT`. Are they gone? Take the wish back. The same is true for `EPOLLIN` after a `read` of 0: the end stays ready for ever.

**Two reports come without a wish.** `EPOLLERR` says that the connection is broken, and `EPOLLHUP` that both directions have ended. Even with the wish 0, you get them. If you cannot do anything about it now, only `EPOLL_CTL_DEL` helps.

## 5. Trade-offs and misconceptions

- **An entry can be out of date.** `epoll_wait` gives you two entries, for a door and for its partner. While you serve the first one, you close both. The second entry is still in your array, and its pointer leads to memory that you have given back. So check whether the connection still lives, and release its memory only after the round.
- **"Ready means that `read` cannot fail or wait."** Rarely, the reason disappears between the report and your call. So use non-blocking descriptors as well, always.
- **`close` cleans up the list, but not in every case.** The entry disappears when the last copy of the connection is closed. If a child process still has a copy after `fork`, the reports go on.
- **An ordinary file does not belong into the list.** `epoll_ctl` answers `EPERM`, "Operation not permitted". Files always count as ready.
- **`select` and `poll` do the same job.** They are older and get the complete list with every call. For three descriptors `poll` is simpler. For 10,000 it is slow, because the kernel looks through all of them each time.
- **It exists only on Linux.** macOS and the BSD systems have `kqueue`.

**Limit.** `epoll` tells you **when** you can do something. It does not do it, and it does not make it fair: if you serve one door until it falls silent, and it never does, nobody else gets a turn. How much you do per entry is your decision.

## 6. Knowledge Check

1. A pipe holds 100 bytes, and nothing more will be written. The program reads at most 40 bytes per entry. How many times does `epoll_wait` report the descriptor with level-triggered, and how many times with edge-triggered? Give the size of each `read`. The other end stays open.
2. The relay is idle, but one core is at 100 percent. `strace` shows `epoll_wait` returning 1 with `EPOLLIN` for descriptor 9, then `read(9, …) = 0`, then the same again without end. What has happened at the other end of 9, and what did the programmer forget?
3. `epoll_wait` returns entries for descriptor 7 and descriptor 8. While the program serves 7, it closes both and accepts a new client. Which number does the new client very probably get? What does the program do wrong if it now serves the entry for 8? Chapter 06 explains how the kernel chooses numbers.

## 7. Micro-exercise

Write a program that watches two named pipes. Make them with `mkfifo a b`, open both with `O_RDWR | O_NONBLOCK`, and put them on a list. For each report, print the name of the pipe and the size of a `read` of at most 5 bytes. Leave it running and write from a second terminal: `echo hi > a`, then `echo "good morning" > b`. Predict every line before you press Enter. Then add `EPOLLET` and repeat it. A good answer shows both outputs beside each other, and says which later action makes the missing bytes appear in the second one.

## 8. Feedback and correction

Send the outputs and answers with `READY`. The instructor will name a state of a connection, such as "partner has finished, 300 bytes still wait for the other side", and you give the wish for each descriptor. If you wished for everything all the time, count the wake-ups in section 4.
