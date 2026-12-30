---
mdx:
  format: md
---

# Lesson 03 — Which limit did we hit?

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

During a sale, three alerts arrive within a minute. One app process logs `EMFILE`. Another logs `EADDRNOTAVAIL`. A third logs nothing, but its requests sit still for two seconds. The chat fills with one suggestion, “raise the connection limit.” That could fix one of the three and make another worse.

## 2. Why the word “limit” is not enough

Lesson 02 kept connections open to save setup time. Every open connection uses something, and each of those things runs out separately. The error you see depends on which one ran out first. If you raise a limit that was not reached, nothing improves, and the extra connections may push you into the next one.

So the first question is never “how high should the limit be?” It is “which limit was reached, and who set it?”

## 3. Three separate limits

**The process runs out of file descriptors.** On Linux, a **file descriptor** is a number a process uses to refer to something it has open, such as a file or a socket. The operating system caps how many one process may hold. When a process asks for one more, the call fails with `EMFILE`. Open files count toward the same cap as sockets.

**The machine runs out of ports toward one destination.** Each outgoing connection needs a local port, a number that marks the local end. The system usually picks it from a temporary range called **ephemeral ports**. TCP identifies a connection by four values together: local address, local port, remote address and remote port. When all the usable local ports are already taken for the same remote address and port, a new connection fails with `EADDRNOTAVAIL`.

Closed connections matter here too. The side that closes first normally keeps a record of the old four values for a while, in a state called **`TIME_WAIT`**. It does this so that late packets cannot be mistaken for a new connection. That can stop a quick reuse of the same port toward that destination. The same local port can still be usable toward a different destination.

**Your own library makes the request wait.** A pool or an HTTP agent has a limit that you or its authors chose. When it is reached, the request joins a queue inside your process. Nothing has failed, so there may be no error at all.

![A request passes three limits in order. First the pool or agent inside the app, where it waits quietly. Then file descriptors in the process, which fail with EMFILE. Then local ports toward one destination, which fail with EADDRNOTAVAIL.](../figures/03-03-three-limits.svg "One request meets all three. The symptom tells you which one was full.")

This describes ordinary Linux behaviour. Other systems use different names and defaults, and containers can have their own caps.

## 4. Work through the numbers

**Theoretical estimate.** An app calls one payment address and opens a new connection for every call. Assume 28,000 usable local ports, a `TIME_WAIT` of 60 seconds, the app always closing first, calls that take almost no time, and no port reuse during `TIME_WAIT`.

```text
ports used per second          = new connections per second
ports held at any moment       ≈ connections per second × 60 s
the range is full when           connections per second × 60 = 28,000
                                 connections per second     ≈ 467
```

At 100 calls per second, about 6,000 ports are held and nobody notices. During the sale, 500 calls per second would need about 30,000, so some connections start to fail. The payment service can be perfectly healthy.

![Line chart of local ports held against calls per second. With a new connection for every call the line climbs and reaches the limit of 28,000 at about 467 calls per second. With 20 reused connections the line stays flat at 20.](../figures/03-03-ports.svg "Theoretical estimate. The orange line hits the ceiling at about 467 calls per second. Reuse never gets near it.")

Now let the app keep 20 connections open and reuse them. It holds 20 ports at 100 calls per second and still holds 20 at 500. If those 20 are all busy, the next call waits in the app's own queue. The problem has moved from the second limit to the third, where you can see it and set the policy.

| What you see | Likely limit | First thing to check |
| --- | --- | --- |
| `EMFILE` when opening a socket or file | Descriptors in this process | How many it has open, against its cap |
| `EADDRNOTAVAIL` when connecting | Local ports toward one destination | How many sockets to that address are in `TIME_WAIT` |
| Requests wait with no socket error | Your pool or agent | Its count of waiting requests |

## 5. Trade-offs and misconceptions

- **“Raise every limit.”** A higher descriptor cap lets the process open more sockets. Each one also costs memory and adds load at the other end, which has limits of its own.
- **“Reuse has no risks.”** A server may close an idle connection at the same moment the client picks it for a new request. Node can then report `ECONNRESET`, meaning the connection was reset. Compare how long connections sit idle with the server's own idle limit. A reset alone does not prove this race happened, and it does not make it safe to send a purchase again.
- **“No errors means no limit.”** The third limit is quiet. Without a waiting count, it looks like a slow server.
- **“The numbers above are universal.”** The port range and the reuse rules can be configured. On standard Linux the 60-second wait itself is fixed, while other systems let you change it. Read the real values on your machine before you calculate.

## 6. Knowledge Check

1. An app logs `EMFILE` but has only 40 sockets open. What else would you count, and why could that explain the error?
2. Using the assumptions in section 4, an app makes 300 calls per second to one address and 300 per second to a second address, each on a new connection. Is either range full? Which part of the four values makes the difference?
3. A teammate doubles the HTTP agent's connection limit, and requests stop waiting inside the app. Checkout is still slow. Where might the queue be now, and what would you measure to find it?

## 7. Micro-exercise

For a request that spent 85 ms before it received a socket and 12 ms after, sketch two possible causes of the first gap. Choose one observation that would tell them apart, and write what you would expect to see for each cause.

## 8. Feedback and correction

Send your answers and sketch with `READY`. The instructor will check that each symptom is matched to the limit that produces it, and that your observation could prove you wrong. If you wrote “increase the limit” as a cause, name the limit and the evidence that it was reached.
