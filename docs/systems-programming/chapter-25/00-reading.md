---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 25 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — waiting

- **[The C10K problem](https://www.kegel.com/c10k.html)** — Dan Kegel, from 1999 on. **What happened.** The author noticed that computers had become fast enough for 10,000 clients, and that the software had not. He collected every known way. **Why it matters here.** It is the list from which today's servers chose. **Look for** the heading "I/O Strategies" at the beginning, and find the two designs that you know.
- **[Measuring context switching and memory overheads for Linux threads](https://eli.thegreenplace.net/2018/measuring-context-switching-and-memory-overheads-for-linux-threads/)** — Eli Bendersky, 2018. **What happened.** Many people say that threads are expensive. The author measured it, with 10,000 of them. **Why it matters here.** It is section 3 of the Lesson, with more care. **Look for** what happens to the memory after a thread has used much of its stack once.
- **[1 million is so 2011](https://blog.whatsapp.com/1-million-is-so-2011)** — WhatsApp, 2012. **What happened.** One computer held more than 2 million connections at the same time, and the team published its settings. **Why it matters here.** It shows how far a silent connection can be from a thread. **Look for** the limits that had to be raised, and find the one for descriptors.

## Lesson 02 — not now

- **[What Color is Your Function?](https://journal.stuffwithstuff.com/2015/02/01/what-color-is-your-function/)** — Bob Nystrom, 2015. **What happened.** The author describes a strange language with red and blue functions, and in the middle you notice that you know it. **Why it matters here.** It is about the note that each interrupted job needs, and who writes it. **Look for** the place where he says which languages do not have the problem, and why.
- **[How we scaled nginx and saved the world 54 years every day](https://blog.cloudflare.com/how-we-scaled-nginx-and-saved-the-world-54-years-every-day/)** — Ka-Hing Cheung, Cloudflare, 2018. **What happened.** Most answers were fast, and a few were very slow. The descriptors were non-blocking, but the files on the disk were not. **Why it matters here.** It is the third bullet of section 5, on many servers at once. **Look for** the system call that made six reads out of one, and for the way in which the team measured a blocked loop.

## Lesson 03 — epoll

- **[Async IO on Linux: select, poll, and epoll](https://jvns.ca/blog/2017/06/03/async-io-on-linux--select--poll--and-epoll/)** — Julia Evans, 2017. **What happened.** She often saw `epoll_wait` in `strace` and wanted to know why. **Why it matters here.** It shows the older calls beside the new one, and which programs you know use it. **Look for** her numbers for `poll` and `epoll` with 10, 100 and 1,000 descriptors.
- **[Epoll is fundamentally broken 2/2](https://idea.popcount.org/2017-03-20-epoll-is-fundamentally-broken-22/)** — Marek Majkowski, 2017. **What happened.** A program closes a descriptor and still gets reports about it, and it cannot switch them off any more. **Why it matters here.** It explains the bullet about `close` in section 5. **Look for** the difference between a descriptor and the thing behind it. You know it from Chapter 06.

## Lesson 04 — a slow reader

- **[Queues Don't Fix Overload](https://ferd.ca/queues-don-t-fix-overload.html)** — Fred Hebert, 2014. **What happened.** The author has seen many teams put a larger queue in front of a slow system. He draws what happens then, as water in a sink. **Why it matters here.** It is the guard's laptop, for whole systems. **Look for** the two things between which you have to choose in the end.
- **[Backpressuring in Streams](https://nodejs.org/en/learn/modules/backpressuring-in-streams)** — the Node.js project. **What happened.** The project explains what goes wrong if a program ignores the answer of `write()`, with measurements. **Why it matters here.** You see your forwarder's rule in a language that you know well. **Look for** the event that says "you may go on".
- **[Flow control](https://github.com/envoyproxy/envoy/blob/main/source/docs/flow_control.md)** — the Envoy project. **What happened.** The authors of a large forwarder wrote down for themselves how a full store stops the other side. **Why it matters here.** They start reading again only when the store is about half empty. **Look for** the reason, and ask whether your forwarder needs it.

## Lesson 05 — the wrong design

- **[Thread Pools in NGINX Boost Performance 9x!](https://www.f5.com/company/blog/nginx/thread-pools-boost-performance-9x)** — Valentin Bartenev, 2015. **What happened.** A famous event loop stood still whenever a slow disk had to deliver a file. **Why it matters here.** It is the second way of section 4, with a salesperson who runs to the warehouse. **Look for** the part "Still Not a Silver Bullet": who should leave it switched off?
- **[Don't Block the Event Loop (or the Worker Pool)](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop)** — the Node.js project. **What happened.** The project collected the ways in which programs stop themselves. **Why it matters here.** Every one of them can happen to you at work next week. **Look for** the section about regular expressions, and compare it with your matcher from Chapter 08.
- **[Outage Postmortem, July 20, 2016](https://stackstatus.tumblr.com/post/147710624694/outage-postmortem-july-20-2016)** — Stack Exchange. **What happened.** One post with about 20,000 blanks in a row took a large website offline for 34 minutes. **Why it matters here.** A calculation grew with the input of a stranger. **Look for** the number of steps, and calculate it again.

## After the Tasks

- **[I've been writing ring buffers wrong all these years](https://www.snellman.net/blog/archive/2016-12-13-ring-buffers/)** — Juho Snellman, 2016. **What happened.** The author looked again at 20 lines that he had written many times. **Why it matters here.** It answers the question "empty or full?" in three ways. **Contains solutions for Task 1.** **Look for** the way that you chose, and its disadvantage.
- **[Concurrent Servers: Part 3 - Event-driven](https://eli.thegreenplace.net/2017/concurrent-servers-part-3-event-driven/)** — Eli Bendersky, 2017. **What happened.** The author builds the same server in several designs, one per article. **Why it matters here.** It has a complete loop with `epoll`, for one connection per client. **Look for** how he keeps his notes, and compare them with yours.
- **[SOCKMAP - TCP splicing of the future](https://blog.cloudflare.com/sockmap-tcp-splicing-of-the-future/)** — Marek Majkowski, Cloudflare, 2019. **What happened.** Why should the bytes travel through your program at all? The author compares four ways to leave them in the kernel. **Why it matters here.** It is your forwarder, one floor lower. **Look for** the surprise in the results.
