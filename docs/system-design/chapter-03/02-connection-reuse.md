---
sidebar_label: "02 · Connection reuse"
mdx:
  format: md
---

# Lesson 02 — What does a reused connection save?

> **Chapter 03** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

The first product lookup after lunch takes 160 ms. The next one takes 60 ms. Then a small stock response sometimes stalls behind a large catalog download. The team proposes one permanent connection for everything. Which costs would that change?

## 2. Why keep a connection open?

### What opening costs

A **process** is a running program. A **socket** is the operating system's object that a process uses to send and receive data: the program's end of a connection.

From Chapter 02, a new secure connection needs messages back and forth before your request can even leave:

| Step | Why it is needed | Waiting |
| --- | --- | --- |
| DNS lookup | Find the address | Only if not cached |
| TCP handshake | Agree on starting numbers | About one round trip |
| TLS handshake | Verify the server and make keys | About one round trip |

A **round trip** is the time for a message to go there and a reply to come back.

It is like dialling, waiting for an answer and checking who is speaking before you can ask your question. If you have five questions, you do not hang up after each.

**Connection reuse** means keeping the connection open and sending the next request on it. The farther away the other end is, the more each saved round trip is worth.

### One request, one connection: not the same thing

A **request** is the question a client sends and a **response** is the answer. Together they are one **exchange**. A connection can carry many exchanges over its life.

PulseShop has two different kinds of connection, and they are easy to mix up:

| Connection | Between | Speaks |
| --- | --- | --- |
| Front | Browser and app | HTTP |
| Back | App and database | The database's own protocol |

Different owners, different rules, different lifetimes. Changing one does nothing to the other.

## 3. Three decisions that sound alike

The phrase "keep-alive" is used for different things.

| Decision | What it does | What it leaves open |
| --- | --- | --- |
| HTTP persistence, often called keep-alive | Allows another exchange on the same connection. HTTP/1.1 normally allows this unless one side closes it, or nothing marks where a body ends. | Either side can still close. The HTTP/1.1 client must read the whole response body before reusing. |
| TCP keep-alive | Optional small probe messages check whether a quiet other end still responds. | A machine can respond while the program on it is stuck. |
| Connection management in your library | Chooses whether to keep an idle socket and whether a request waits for one. | Each library has its own limits and rules. |

Why must the whole body be read? Both responses arrive as one stream of bytes. If you stop halfway through the first, the leftover bytes would be mistaken for the start of the next.

### An example: Node.js 24

In Node.js, an object called `http.Agent` manages the sockets for **outgoing** HTTP/1.x requests.

| Setting | Plain meaning |
| --- | --- |
| `keepAlive` | Keep idle sockets for reuse. The default agent does this. An agent you create with `new http.Agent()` does not unless you ask. |
| `maxSockets` | How many may be open at once to one destination. Further requests wait. |
| `maxFreeSockets` | How many idle ones to keep per destination. |
| `maxTotalSockets` | The cap for the whole agent. A per-destination cap cannot do this when there are many destinations. |

These settings do not configure the browser, Node's built-in `fetch` or the database library.

## 4. Two traces for the same stock query

**Theoretical estimate.** Fresh DNS costs 20 ms, TCP setup 40 ms, TLS setup 40 ms, and the request with its processing and reply 60 ms. They happen one after another.

```text
cold connection:    20 + 40 + 40 + 60 = 160 ms
reused connection:                  60 =  60 ms
reused, but waited: 130 + 60          = 190 ms
```

A **cold** connection is a new one. The third line is the surprise: if every socket is busy, the request waits for one. Here it waits 130 ms, so reuse ends up slower than opening a new connection would have been. A fair comparison includes that wait.

![Three timelines. A cold connection spends 20 on DNS, 40 on TCP, 40 on TLS and 60 on the request, 160 milliseconds in total. A reused connection takes 60. A reused connection that first waits 130 for a free socket takes 190.](../figures/03-02-cold-or-reused.svg "Reuse removes the grey steps. A long enough wait can cost more than the setup you saved.")

### Sharing has a second effect

Requests on one connection can get in each other's way. Suppose A and B share one. Both only read data. A takes 80 ms to prepare and B takes 5 ms. Ignore transmission time, and assume the server can prepare A and B at the same time. (If one worker had to finish A before starting B, B would wait whatever the HTTP version.) [Chapter 02, Lesson 04](../chapter-02/04-http-versions.md) showed why the HTTP version decides what happens to B.

| How the connection is used | When B's reply can arrive | Why |
| --- | --- | --- |
| HTTP/1.1, one request at a time | About 85 ms | B is sent after A's reply, then needs 5 ms: `80 + 5` |
| HTTP/1.1, both sent ahead (**pipelining**) | About 80 ms | B is prepared early but its reply must follow A's |
| HTTP/2 or HTTP/3 | About 5 ms | Streams are separate, if no lost data holds it back |

![Bar chart of when the reply to B can arrive. About 85 milliseconds with one request at a time, about 80 with pipelining, and about 5 with HTTP/2 or HTTP/3.](../figures/03-02-reply-b.svg "When B’s reply can arrive. B needs only 5 ms of work, and the rest is waiting behind A.")

A limit to remember: if B is waiting for a database connection inside the app, changing the browser's protocol cannot give it one.

## 5. Trade-offs and misconceptions

- **“One permanent connection is best.”** It saves setup, but everything on it shares one path. A long download can delay a small reply under HTTP/1.1, and lost data can delay all streams under HTTP/2.
- **“More connections are always faster.”** They can shorten waiting inside the client. Each one costs memory at both ends, and Lesson 03 shows what runs out.
- **“Keep-alive proves that the service works.”** A TCP probe is answered by the other machine's operating system. The program above it can be stuck.
- **“A kept connection stays open until I close it.”** The other side can close it whenever it likes, often after a quiet period. Your code must cope with a connection that was fine a moment ago.
- **“The second request is fast because the server warmed up.”** That is possible too. Measure setup time separately from processing time before you give reuse the credit.

Keeping connections open costs something even when unused. A shopper who visits once a day saves one setup at the price of memory held all day. An app that calls the same service many times a second saves a setup on almost every call.

## 6. Knowledge Check

1. DNS is cached but the server closed the old socket. Using the trace's assumptions, which costs remain and what is their total?
2. B was ready at 5 ms. Describe one reason it could still wait under HTTP/1.1 pipelining and a different reason under HTTP/2.
3. A healthy TCP keep-alive probe arrives while the Buy button spins. Which stage could still be stuck, and what would you measure?

## 7. Micro-exercise

A shopper opens three product pages at second 0, second 4 and second 90, and the server closes connections that have been idle for 60 seconds; using the costs in section 4 with DNS still cached for the later visits, write the total time for each page and mark which setup steps each one pays for.

## 8. Feedback and correction

Submit the answers and the three totals with `READY`; the instructor will check which connection, queue and protocol your evidence refers to, so correct any claim that moves a symptom to another layer without evidence before continuing.
