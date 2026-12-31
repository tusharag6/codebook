---
sidebar_label: "05 · A silent partner"
mdx:
  format: md
---

# Lesson 05 — How long is never?

> **Chapter 24** · **Phase 1** · **Estimated time**: 20 min

## 1. Connected since Friday

On Friday at 18:40, somebody pulls the plug of `door-07`. On Monday, Ines looks at `web-03`. The program that talks to the door still waits for the answer to its last question, which had arrived in time. `ss` shows its connection: `ESTAB`, established, healthy.

"It is connected," says Tomas. "To a computer without electricity," says Ines.

## 2. Silence has no meaning

In Lesson 04 the partner's kernel always said something at the end: a 0 or a reset. A computer without power says nothing. A cut cable says nothing. A program that calculates for a long time says nothing, and neither does one that hangs.

![Four causes on the left: the partner is slow, the partner hangs, the partner has no power, the cable is cut. All four lead to the same view on the right: a read that does not return.](../figures/24-05-silence.svg "From here, all four look the same. Waiting longer does not tell you which one it is.")

You cannot find out the cause by waiting. And a connection is only a note in two kernels. If nobody sends, nobody notices that the other note is gone. By default Linux lets an idle connection live for ever. So your program has to decide how long it is willing to wait. This limit is a **timeout**.

## 3. A limit for each kind of waiting

**While connecting.** The partner's address does not answer. The kernel tries again and again, with growing pauses. This is a call to a server with a full waiting line, without any limit from us:

```text
$ time nc -v 127.0.0.1 50007
nc: connect to 127.0.0.1 port 50007 (tcp) failed: Connection timed out
real    2m14.877s
```

More than two minutes, and that is already the kernel's own limit. A person at a door does not wait that long.

**While reading.** If your question has arrived, the kernel has no limit at all. (If the other kernel never confirms it, yours sends it again and again. After about 13 to 30 minutes it gives up, and `read` returns an error.) You can set a limit with `setsockopt`:

```c
struct timeval limit = {.tv_sec = 2, .tv_usec = 0};
setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &limit, sizeof limit);
```

From now on a `read` that gets nothing for two seconds returns -1. `SO_SNDTIMEO` does the same for `write`, and on Linux also for `connect`. A limit of 0 means "no limit" again.

**While looking for the name.** People write `web-03` and not an address. `getaddrinfo` asks for the addresses of a name, in files such as `/etc/hosts` and on other computers. It gives you a **list**, because a name can have several addresses, old and new form mixed. You try them in order until one works, and return the list with `freeaddrinfo`. Each address may be the silent one. So each attempt needs its limit.

`getaddrinfo` does not use `errno`. It returns its own error number, and `gai_strerror` turns it into words, for example `Name or service not known`.

## 4. Two seconds of silence

A client asks `badge 4711?` with the limit from above. The server is connected and does not answer:

```text
read = -1   Resource temporarily unavailable   after 2.01 s
```

The error is `EAGAIN`, and the words are not very helpful: "try again". For `connect` it is `EINPROGRESS`, which is no better. Both only mean that **your** time ran out. Nothing has happened to the connection. The answer may arrive a moment later, and it will lie there for the next `read`. If you ask a second question now, you may read the answer to the first one.

That is why most programs close the connection after a timeout. With a new one, question and answer fit together again.

**What do you know after a timeout?** Only that you have no answer. Perhaps the question never arrived. Perhaps it was carried out and only the answer is missing. For "is the door open?" you can simply ask again. For "print one more badge" a second question may print a second badge. A request that you may safely repeat is called **idempotent**. Another way is to give each request its own number, so that the server recognises a repetition.

## 5. Trade-offs and misconceptions

- **Too short is a fault as well.** If 1 answer in 1,000 needs 3 seconds, a limit of 2 seconds makes 1 failure in 1,000 out of a healthy service. Measure real answers first. Then choose the limit above nearly all of them.
- **The limit counts per call.** `SO_RCVTIMEO` begins again with each `read`. A partner who always sends a little can hold you much longer than the limit says.
- **"Keep-alive will notice it."** `SO_KEEPALIVE` lets the kernel ask an idle partner whether it is still there. By default it begins after 7,200 seconds. That is two hours. And it only asks the kernel. A hanging program with a healthy kernel passes this test.
- **A heartbeat asks the program itself.** Both sides agree on a small message, for example every 30 seconds. If three are missing, the connection counts as dead. It costs traffic, and it is one more thing in the protocol.
- **Trying again at once can hurt.** If a server is slow because it has too much to do, 500 clients with a second question make it worse. Wait longer after each failure, and not all at the same time.

**Something on the way may forget you.** Firewalls, computers that decide which traffic may pass, also keep notes about connections and drop them after some minutes without traffic. Then both ends say `ESTAB`, and nothing gets through.

**Limit.** A timeout is a decision, not a discovery. You never learn from it that the partner is dead. You only learn that you stopped waiting.

## 6. Knowledge Check

1. The name `badge-service` has three addresses. The first two are silent, and the third answers in 20 milliseconds. A program allows 5 seconds per attempt. After how long does the user see the answer? How long would it be without a limit, with the value from section 3?
2. A partner sends an answer of 100 bytes, one byte every 1.9 seconds. The program reads with a limit of 2 seconds per `read`. Does the limit ever strike? How long does the whole answer take? What must a program do to keep a limit for the whole answer?
3. `web-03` sends "open door 12" and gets a timeout. Name three possible truths. For which of them is it safe to send the request again, and what would you change so that it is always safe?

## 7. Micro-exercise

Rank these four waits by the time limit that you would give them, from shortest to longest, and defend each with one sentence: a person holds a badge to a door that must ask `web-03`; a nightly transfer of 2 GB; the connection attempt to one of two addresses of the same service; a door that sends one event per day and is otherwise quiet. For each, also say what the program does when the time is over. A good answer names whether the limit counts per call or for the whole job, and for the quiet door it does not only give a number.

## 8. Feedback and correction

Send your ranking and answers with `READY`. The instructor will plead for a different limit, and you say which fact would change your mind. If you wrote that a timeout shows that the partner is dead, look at the figure and name the other causes.
