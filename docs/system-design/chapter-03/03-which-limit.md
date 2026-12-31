---
sidebar_label: "03 · Which limit"
mdx:
  format: md
---

# Lesson 03 — Which limit did we hit?

> **Chapter 03** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

During a sale, three alerts arrive within a minute. One app process logs `EMFILE`. Another logs `EADDRNOTAVAIL`. A third logs nothing, but its requests sit still for two seconds. The chat fills with one suggestion, “raise the connection limit.” That could fix one of the three and make another worse.

## 2. Why the word “limit” is not enough

Lesson 02 kept connections open to save setup time. Every open connection uses up something, and there are several different somethings. Each runs out on its own.

Think of a restaurant. It can run out of tables, or out of waiters, or have a queue at the door. "Add more chairs" helps only one of those.

The error you see depends on which thing ran out first. Raising a limit that was not reached improves nothing, and the extra connections may push you into the next one.

So the first question is never “how high should the limit be?” It is “which limit was reached, and who set it?”

The two error names are codes from the operating system. You do not need to memorise them. You need to know what each one says is full.

## 3. Three separate limits

### Limit 1: the process runs out of file descriptors

On Linux, when a program opens something (a file, a socket), the operating system hands it a small number to refer to it by. That number is a **file descriptor**. Think of it as a coat-check ticket.

The system caps how many tickets one process may hold. Asking for one more fails with `EMFILE`. Files and sockets draw from the **same** cap.

### Limit 2: the machine runs out of ports toward one destination

A connection needs a port at **both** ends. The server's port is fixed, such as 443. For the caller's end, the system picks a spare number from a temporary range called **ephemeral ports**.

TCP tells connections apart by four values together:

```text
(local address, local port, remote address, remote port)
```

With one local address and one fixed destination, only the local port can differ. So when all usable local ports are in use toward one remote address and port, the next connection fails with `EADDRNOTAVAIL`.

Closed connections count too. The side that closes first normally remembers the four values for a while, in a state called **`TIME_WAIT`**. This stops a late packet from the old connection being mistaken for part of a new one. During that time the same port cannot be quickly reused toward that destination. It can still be used toward a different one.

### Limit 3: your own library makes the request wait

A library that keeps connections can have a cap on them. A **pool** (a set of connections lent out one at a time, Lesson 04) usually has one. Node's HTTP agent can have one too, but its `maxSockets` and `maxTotalSockets` default to unlimited. Assume here that a cap was set. When the cap is reached, the next request joins a **queue**, a waiting line inside your program.

Nothing has failed, so there may be no error at all.

![A request passes three limits in order. First the pool or agent inside the app, where it waits quietly. Then file descriptors in the process, which fail with EMFILE. Then local ports toward one destination, which fail with EADDRNOTAVAIL.](../figures/03-03-three-limits.svg "One request meets all three. The symptom tells you which one was full.")

This describes ordinary Linux behaviour. Other systems use different names and defaults, and containers (isolated boxes programs often run in) can have their own caps.

## 4. Work through the numbers

**Theoretical estimate.** An app calls one payment address and opens a **new** connection for every call. Assume:

- 28,000 usable local ports
- `TIME_WAIT` lasts 60 seconds
- the app always closes first
- calls take almost no time
- no port is reused during `TIME_WAIT`

### Build the formula

Each call takes one port and keeps it unavailable for 60 seconds. So the ports unavailable right now are all those used in the last 60 seconds.

```text
ports held at any moment ≈ calls per second × 60 s
```

At 100 calls per second: `100 × 60 = 6,000` ports. Far below 28,000, so nobody notices.

At 500 calls per second: `500 × 60 = 30,000` ports needed. That is more than exist.

The range is full when `calls per second × 60 = 28,000`, so at `28,000 / 60 ≈ 467` calls per second. Above that, some connections fail, even though the payment service is perfectly healthy.

![Line chart of local ports held against calls per second. With a new connection for every call the line climbs and reaches the limit of 28,000 at about 467 calls per second. With 20 reused connections the line stays flat at 20.](../figures/03-03-ports.svg "Theoretical estimate. The orange line hits the ceiling at about 467 calls per second. Reuse never gets near it.")

### Now with reuse

Let the app keep 20 connections open. It holds 20 ports at 100 calls per second and still 20 at 500. If all 20 are busy, the next call waits in the app's own queue. The problem has moved from limit 2 to limit 3, where you can count it and choose what happens.

| What you see | Likely limit | First thing to check |
| --- | --- | --- |
| `EMFILE` when opening a socket or file | Descriptors in this process | How many it has open, against its cap |
| `EADDRNOTAVAIL` when connecting | Local ports toward one destination | How many sockets to that address are in `TIME_WAIT` |
| Requests wait with no socket error | Your pool or agent | Its count of waiting requests |

### Look at your own machine

In PowerShell, `netsh int ipv4 show dynamicport tcp` shows the temporary port range Windows uses. `Get-NetTCPConnection -State TimeWait | Measure-Object` counts connections now in `TIME_WAIT`. Windows numbers differ from the Linux ones above.

## 5. Trade-offs and misconceptions

- **“Raise every limit.”** A higher descriptor cap lets the process open more sockets. Each costs memory and adds load at the other end, which has limits of its own.
- **“Reuse has no risks.”** A server may close an idle connection at the same moment the client picks it for a new request. Node can then report `ECONNRESET`, "connection reset". Compare how long connections sit idle with the server's idle limit. A reset alone does not prove this happened, and does not make it safe to send a purchase again.
- **“No errors means no limit.”** The third limit is quiet. Without a waiting count, it looks like a slow server.
- **“The numbers above are universal.”** The port range and reuse rules can be configured. On standard Linux the 60-second wait itself is fixed, while other systems let you change it. Read the real values before you calculate.

## 6. Knowledge Check

1. An app logs `EMFILE` but has only 40 sockets open. What else would you count, and why could that explain the error?
2. Using the assumptions in section 4, an app makes 300 calls per second to one address and 300 per second to a second address, each on a new connection. Is either range full? Which part of the four values makes the difference?
3. A teammate doubles the HTTP agent's connection limit, and requests stop waiting inside the app. Checkout is still slow. Where might the queue be now, and what would you measure to find it?

## 7. Micro-exercise

For a request that spent 85 ms before it received a socket and 12 ms after, sketch two possible causes of the first gap, choose one observation that would tell them apart, and write what you would expect to see for each cause.

## 8. Feedback and correction

Send your answers and sketch with `READY`; the instructor will check that each symptom is matched to the limit that produces it and that your observation could prove you wrong, so if you wrote “increase the limit” as a cause, name the limit and the evidence that it was reached.
