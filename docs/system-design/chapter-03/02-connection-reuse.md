---
mdx:
  format: md
---

# Lesson 02 — What does a reused connection save?

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

The first product lookup after lunch takes 160 ms. The next one takes 60 ms. Then a small stock response sometimes stalls behind a large catalog download. The team proposes one permanent connection for everything. Which costs would that change?

## 2. Why keep a connection open?

A **socket** is an operating-system endpoint that a process uses to send and receive data. Opening a fresh protected TCP connection usually requires exchanging several messages before the application gets a response. Reuse can avoid that work, especially when messages take a long time to cross the network.

A request is one operation. A connection can carry many operations over its lifetime. A browser-to-app socket and an app-to-database socket have different owners, protocols and lifetimes.

## 3. Three decisions that sound alike

| Decision | What it does | What it leaves open |
| --- | --- | --- |
| HTTP persistence, often called keep-alive | Allows another exchange on the same connection. HTTP/1.1 normally allows this unless closure or message framing, the rules marking where a body ends, prevents it. | Either peer can close. For reuse, the HTTP/1.1 client must read the entire response body. |
| TCP keep-alive | Optional transport probes check whether an idle peer still responds. | A responsive machine can still have a stalled application. |
| Connection management in your own library | Chooses whether to retain an idle socket and whether a request waits for one. | Each library has its own limits and policy. |

For example, in Node.js 24 the core `http.Agent` manages outbound HTTP/1.x sockets.

- `keepAlive` lets it keep idle ones. The default agent does this. An agent you create with `new http.Agent()` does not, unless you ask.
- `maxSockets` limits how many are open at once per destination. Further requests can wait.
- `maxFreeSockets` limits how many idle ones it keeps per destination.
- `maxTotalSockets` limits the whole agent. A cap per destination cannot do that when there are many destinations.

These settings do not configure the browser, Node's built-in `fetch` or the database driver.

## 4. Two traces for the same stock query

**Theoretical estimate.** Assume fresh DNS costs 20 ms, TCP setup 40 ms, TLS setup 40 ms and the request plus processing and reply 60 ms. All occur in sequence. The cold total is 160 ms. Immediate reuse with no queue costs 60 ms. If the client must wait 130 ms for a socket, the reused path costs 190 ms. A useful comparison includes that wait.

![Three timelines. A cold connection spends 20 on DNS, 40 on TCP, 40 on TLS and 60 on the request, 160 milliseconds in total. A reused connection takes 60. A reused connection that first waits 130 for a free socket takes 190.](../figures/03-02-cold-or-reused.svg "Reuse removes the grey steps. A long enough wait can cost more than the setup you saved.")

Reuse also lets requests affect each other. Suppose requests A and B share one connection. Both are safe reads. A takes 80 ms to prepare and B takes 5 ms. Ignore transmission time. [Chapter 02, Lesson 04](../chapter-02/04-http-versions.md) explained why the version decides what B experiences.

| Protocol on the shared connection | When B's reply can arrive |
| --- | --- |
| HTTP/1.1, one request at a time | After A finishes and B is then prepared, at about 85 ms |
| HTTP/1.1, both sent ahead (**pipelining**) | After A's reply, because replies keep request order, at about 80 ms |
| HTTP/2 or HTTP/3 | At about 5 ms, if no lost data holds it back |

If B is still waiting for a database connection inside the app, changing the browser's protocol cannot give it one.

![Bar chart of when the reply to B can arrive. About 85 milliseconds with one request at a time, about 80 with pipelining, and about 5 with HTTP/2 or HTTP/3.](../figures/03-02-reply-b.svg "When B’s reply can arrive. B needs only 5 ms of work, and the rest is waiting behind A.")

## 5. Trade-offs and misconceptions

- **“One permanent connection is best.”** It saves setup, but everything on it shares one path. A long download can delay a small reply under HTTP/1.1, and lost data can delay all streams under HTTP/2.
- **“More connections are always faster.”** They can ease waiting inside the client. Each one costs memory at both ends, and Lesson 03 shows what runs out.
- **“Keep-alive proves that the service works.”** A TCP probe is answered by the other machine's operating system. The application above it can be stuck.
- **“A kept connection stays open until I close it.”** The other side can close it whenever it likes, usually after an idle period. Your code must handle a connection that was usable a moment ago.
- **“The second request is fast because the server warmed up.”** That is possible too. Measure setup time separately from processing time before you give reuse the credit.

Keeping connections open has a price even when nobody uses them. If a shopper visits once a day, holding a socket for hours saves one setup and occupies memory all day. If an app calls the same service many times per second, reuse saves a setup on almost every call.

## 6. Knowledge Check

1. DNS is cached but the server closed the old socket. Using the trace's assumptions, which costs remain and what is their total?
2. B was ready at 5 ms. Describe one reason it could still wait under HTTP/1.1 pipelining and a different reason under HTTP/2.
3. A healthy TCP keep-alive probe arrives while the Buy button spins. Which stage could still be stuck, and what would you measure?

## 7. Micro-exercise

A shopper opens three product pages. The first is at second 0, the second at second 4 and the third at second 90. The server closes connections that have been idle for 60 seconds. Using the costs in section 4 with DNS still cached for the later visits, write the total time for each page and mark which setup steps each one pays for.

## 8. Feedback and correction

Submit the answers and the three totals with `READY`. The instructor will check which connection, queue and protocol your evidence refers to. Correct any claim that moves a symptom to another layer without evidence before continuing.
