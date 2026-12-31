---
sidebar_label: "04 · Closing one direction"
mdx:
  format: md
---

# Lesson 04 — Two programs that wait politely

> **Chapter 24** · **Phase 1** · **Estimated time**: 20 min

## 1. The count that never came

Every night `web-04` sends a list to `web-03`. The server there reads it until the end, counts the bytes, and sends the count back, so that both can compare. Tomas has written the client: send the list, then read the answer. He starts it and goes for coffee. When he comes back, it is still running. So is the server. Neither uses any CPU time.

He adds `close(fd)` after the sending. Now the server finishes at once and prints `end after 14 bytes`. But his client says:

```text
read: Bad file descriptor
```

## 2. Who is waiting for whom?

The server reads until `read` returns 0. The client has sent everything and waits for the answer. Nobody told the server that this was everything. A pause looks the same as the end.

You met this in Chapter 11: the end comes only when the last writer closes. With a pipe that was enough. A connection has two directions behind **one** descriptor. `close` gives up both, and with them the way back.

## 3. Hanging up one half

```c
shutdown(fd, SHUT_WR);
```

This says: "I will send nothing more. I am still listening." The partner reads the rest of the bytes, and then its `read` returns 0. The other direction stays open. The connection is now **half-closed**.

```text
client                                   server
write "one\ntwo\nthree\n"  (14 bytes)
shutdown(fd, SHUT_WR)                    read = 14
read …                                   read = 0      the end of this direction
                                         write "14 bytes\n"
read = 9  "14 bytes\n"                   exits, which closes the other direction
read = 0
```

![The client sends 14 bytes and then the end of its direction. The server reads until 0 and sends its answer on the direction that is still open. Then it ends the second direction.](../figures/24-04-half-close.svg "Two directions, two ends. The client says goodbye first and still gets its answer.")

**Two ways to end, and they differ after `fork`.** `close` gives back one descriptor. If a child still holds a copy, the connection stays open and the partner sees no end. `shutdown` works on the connection itself, however many copies exist. It does not give the descriptor back, so a `close` is needed later as well.

## 4. The hard way: a reset

An end with 0 is a proper farewell. There is another way for a connection to end. This server reads 10 bytes of 1,000 and exits. The client goes on writing:

```text
write 1 = 1000
                              server: read = 10, closes
write 2 = -1  Connection reset by peer
write 3 = -1  Broken pipe
```

The server had closed its descriptor although 990 bytes lay there unread. Its kernel cannot deliver them any more, and says so with a **reset**: this connection is gone, in both directions, at once. The error is `ECONNRESET`. Whoever writes after that gets `EPIPE`, and normally the signal `SIGPIPE`, which ends the program without a message. You know it from Chapters 11 and 12.

So `read` has three answers, and each needs its own reaction:

| `read` | Meaning |
| --- | --- |
| more than 0 | Data, perhaps only a part |
| 0 | The partner has ended its direction properly |
| -1, `ECONNRESET` | The connection broke. Something may be missing. |

And now look at write 1 again. It returned 1000, and the server's program had read 10.

## 5. Trade-offs and misconceptions

- **"`write` returned, so it arrived" is wrong.** The bytes are in your own kernel. After a reset, some of them were never sent, and others lie unread on the other side. This is the network's version of "saved" from Chapter 06.
- **"`shutdown` returned, so it arrived" is wrong too.** Only an answer from the partner's **program** tells you that. This is why the server in section 1 sends its count. A receipt is a part of the protocol, not a politeness.
- **An end with 0 does not mean "complete".** If the sending program crashes, its kernel closes the connection for it, and often you see an ordinary 0. Only the framing of Lesson 03 shows whether a message is missing.
- **Reading until the end is the simplest framing.** One message per connection needs no length and no separator. The price: a new connection for each message, and no way to see that the message was cut.
- **Not every partner understands half-closed.** Some programs take the end of one direction as the end of everything and throw away their answer. For your own protocol, say in writing which it is.

**Read what the partner sends, even if you do not need it.** A client that closes while an unread greeting lies in its kernel causes a reset, and the reset can destroy data of its own that is still on the way. A safe order for the end is: `shutdown`, then read until 0, then `close`.

**Limit.** This Lesson assumes that the partner's kernel is alive and says something, an end or a reset. If the partner loses its power, neither of them is sent. That is the next Lesson.

## 6. Knowledge Check

1. A client sends its request and calls `close` at once. The server reads until the end and then writes an answer of 8 bytes. What does the server's `read` return, and what happens to the answer? What changes with `shutdown(fd, SHUT_WR)` instead?
2. A server uses `fork` for each client. The child talks to the client and calls `close(fd)` when it has finished. The client never sees an end. Which line is missing, and in which process?
3. A script sends 1,000,000 bytes to a backup server. Every `write` succeeds and `close` returns 0. Then the script deletes the original. Describe one way in which the data is lost now. Which single addition to the protocol would you ask for?

## 7. Micro-exercise

Extend this trace on paper. A client wants two answers over one connection: it sends list A, wants the count, then sends list B, and wants the count. The server is the one from section 1, which reads until `read` returns 0. Show why this cannot work with `shutdown`, whatever the order. Then change the protocol with one idea from Lesson 03 and write the new trace with all calls on both sides. A good answer shows each `read` with its return value, and marks the moment at which the server knows that list A is complete.

## 8. Feedback and correction

Send your trace and answers with `READY`. The instructor will let one side crash at a place in your trace, and you say what the other side sees. If you repaired section 1 by closing the descriptor, look at the message that the client printed then.
