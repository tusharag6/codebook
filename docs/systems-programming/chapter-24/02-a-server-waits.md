---
sidebar_label: "02 · A server waits"
mdx:
  format: md
---

# Lesson 02 — Connected to nobody

> **Chapter 24** · **Phase 1** · **Estimated time**: 20 min

## 1. Six successes

The badge service on `web-04` hangs. It is stopped in the middle of its work and does nothing at all. Tomas wants to see the effect and lets eight clients call it, one after the other. Each may wait one second:

```text
1: Connection to 127.0.0.1 59759 port [tcp/*] succeeded!
2: Connection to 127.0.0.1 59759 port [tcp/*] succeeded!
3: Connection to 127.0.0.1 59759 port [tcp/*] succeeded!
4: Connection to 127.0.0.1 59759 port [tcp/*] succeeded!
5: Connection to 127.0.0.1 59759 port [tcp/*] succeeded!
6: Connection to 127.0.0.1 59759 port [tcp/*] succeeded!
7: nc: connect to 127.0.0.1 port 59759 (tcp) timed out: Operation now in progress
8: nc: connect to 127.0.0.1 port 59759 (tcp) timed out: Operation now in progress
```

Six calls succeeded with a program that does not move. Why six? And who has answered them?

## 2. Calls do not wait for your convenience

A server works on one client, and in this moment a second one calls. If the call were lost, every client would need luck. The server program cannot pick up while it is busy, so somebody else has to do it: the kernel. It completes the connection on its own and puts it into a **waiting line**. Your program takes connections out of this line whenever it has time.

## 3. Four calls until the first byte

```c
int door = socket(AF_INET, SOCK_STREAM, 0);
bind(door, (struct sockaddr *)&me, sizeof me);
listen(door, 5);
int fd = accept(door, NULL, NULL);
```

- **`bind`** gives the socket an address and a port. Here you decide who can reach you. With port 0 the kernel chooses a free one, and `getsockname` tells you which.
- **`listen`** opens the port and makes the waiting line. From this moment on, calls succeed. The number is the **backlog**, the wanted length of the line. The kernel cuts it to a system limit, 4,096 on this computer.
- **`accept`** takes the oldest connection out of the line and returns a **new** descriptor for it. If the line is empty, it waits.

So a server holds two kinds of sockets. The **listening socket** never carries a byte of data. It only produces new descriptors. Each of these is one connection, and `read`, `write` and `close` work on it. After `close(fd)` the door is still open, and the next `accept` can follow.

## 4. The hanging server, from inside

The service had called `listen(door, 5)` and stopped before `accept`. During the test, `ss` showed this:

```text
State    Recv-Q Send-Q Local Address:Port   Peer Address:Port
LISTEN   6      5          127.0.0.1:59759       0.0.0.0:*
ESTAB    8      0          127.0.0.1:59759     127.0.0.1:52086
…                                  (5 more like this, and the 6 ends of the clients)
SYN-SENT 0      1          127.0.0.1:52156     127.0.0.1:59759
SYN-SENT 0      1          127.0.0.1:52164     127.0.0.1:59759
```

For a listener, `Send-Q` is the backlog and `Recv-Q` is the number of connections that wait. Linux lets one more in than the backlog says, so 5 means 6 places.

For a connection, `Recv-Q` counts bytes that have arrived and that nobody has read. The line `badge 1` with its line end has 8 bytes. It lies in the kernel of `web-04`, and the client believes that all is well.

Clients 7 and 8 found the line full. The kernel did not refuse them. It did not answer at all, in the hope that there will be room when they try again. `SYN-SENT` means: I have called, and nobody has replied yet.

![The kernel of web-04 with a waiting line of six places, all taken by clients 1 to 6, and a program that has not called accept. Clients 7 and 8 stand outside and get no answer.](../figures/24-02-waiting-line.svg "All six are connected. None of them has been seen by the program.")

## 5. Trade-offs and misconceptions

- **"It connects, so the service is healthy" is wrong.** A successful connection proves that the kernel is alive and that somebody once called `listen`. A useful check asks a question and waits for the right answer.
- **A longer line is not more speed.** It helps with a short rush. If more clients come every second than are served, any line becomes full, and those at the end wait longest.
- **`127.0.0.1` or all addresses.** With the address `0.0.0.0` you listen on every address of the computer, also those that face the Internet. Databases have been opened to the whole world like that, by accident. Begin with the narrowest address that works.

**The restart that fails.** Another surprise of `bind`: a server closes its last connection, ends, and is started again at once.

```text
$ ./restart 41511
bind: Address already in use
$ ss -tan
TIME-WAIT 0      0           127.0.0.1:41511    127.0.0.1:45460
```

No process is left, but the kernel keeps a note for 60 seconds about the connection. Late bytes of the old connection must not end up in a new one. The end that closes **first** gets this note, which is called `TIME-WAIT`. A server may say that it knows about this, with the option `SO_REUSEADDR`, set with `setsockopt` before `bind`. It must do so at every start, including the one before the restart. Two servers at the same time on one port remain forbidden. Its neighbour `SO_REUSEPORT` permits exactly that, so do not confuse the two.

**Limit.** The numbers in this Lesson are Linux's. The rule "one more than the backlog" and the silence when the line is full are decisions of its kernel. Other systems may refuse instead.

## 6. Knowledge Check

1. A server calls `listen(door, 2)` and then hangs. Five clients call within one second, and each waits for at most one second. What does each of them see?
2. A server prints a line after each `accept`. A client complains: "Connected at 10:00:00", but the server's line says 10:00:07. Is one of them wrong? Say what happened in the seven seconds.
3. A server is talking with three clients and listens for more. How many descriptors does it have at least, including 0, 1 and 2? Which of them would you close to stop new clients without disturbing the three?

## 7. Micro-exercise

There are at least four mistakes in this plan for a server. Find them, and say what a user would notice for each. "First `socket`, then `listen`, then `bind` to `0.0.0.0` port 4000, because the clients are on this same computer. Then once `accept`. In a loop, `read` a question from `door` and `write` the answer. At the end, close the descriptor." Then write the plan again in the right order, with the name of the descriptor for each step. A good answer names, for each call, on which of the two kinds of sockets it works.

## 8. Feedback and correction

Send your repaired plan and answers with `READY`. The instructor will change the backlog or the time at which `accept` is called, and ask what the clients see. If you wrote that `accept` creates the connection, look at client 3 in section 1. It was connected, and `accept` had never been called.
