---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 24 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — address and port

- **[What happens if you write a TCP stack in Python?](https://jvns.ca/blog/2014/08/12/what-happens-if-you-write-a-tcp-stack-in-python/)** — Julia Evans, 2014. **What happened.** To understand networks, the author built the rules of TCP herself and called a web server with them. Somebody on her own computer ended each connection at once. **Why it matters here.** It shows that the kernel answers, and not the program. **Look for** who sent the `RST`, and compare it with "Who refused" in the Lesson.

- **[The story of getting SSH port 22](https://www.ssh.com/academy/ssh/port)** — Tatu Ylonen, 2017. **What happened.** In 1995 the author wrote a program for remote login and wanted a number that people trust. He sent one e-mail. **Why it matters here.** It shows that a port number is an agreement between people and nothing technical. **Look for** the reason why he wanted exactly this number.

## Lesson 02 — servers

- **[SYN packet handling in the wild](https://blog.cloudflare.com/syn-packet-handling-in-the-wild/)** — Marek Majkowski, Cloudflare, 2018. **What happened.** An engineer describes what the Linux kernel does with a call before a program sees it. **Why it matters here.** There are two waiting lines and not one. You saw the second. **Look for** what happens in each of them when it is full.
- **[A few things about Redis security](https://antirez.com/news/96)** — Salvatore Sanfilippo, 2015. **What happened.** The author of the database Redis often received reports about security, and showed how easily a stranger takes over a computer if Redis listens to the whole Internet. It is his own computer. **Why it matters here.** One address in `bind` makes the difference. **Look for** his reasons for shipping it without a password, and decide whether you agree.
- **[Coping with the TCP TIME-WAIT state](https://vincent.bernat.ch/en/blog/2014-tcp-time-wait-state-linux)** — Vincent Bernat, 2014. **What happened.** Many guides recommended a kernel setting against `TIME-WAIT`. It broke connections in a way that was hard to find. **Why it matters here.** It explains the restart that fails. **Look for** the two purposes of the minute.

## Lesson 03 — messages

- **[Message Framing](https://blog.stephencleary.com/2009/04/message-framing.html)** — Stephen Cleary, 2009. **What happened.** A company used software for 20 years that expected one message per `read`. Rare failures were blamed on other things. **Why it matters here.** It is Tomas's fault from section 1, in real life. **Look for** the change that finally made the fault visible.
- **[HTTP Desync Attacks](https://portswigger.net/research/http-desync-attacks-request-smuggling-reborn)** — James Kettle, PortSwigger, 2019. **What happened.** A researcher looked for websites on which two programs see the end of a request in different places, with permission of the companies. He found them at large ones, among them PayPal. **Why it matters here.** Two readers and one unclear length are enough. **Look for** the two ways in which HTTP can give a length.
- **[It's always TCP_NODELAY](https://brooker.co.za/blog/2024/05/09/nagle.html)** — Marc Brooker, 2024. **What happened.** Two good ideas from the 1980s, both against waste, make each other slow. **Why it matters here.** It explains why length and content belong into one `write`. **Look for** who waits for whom.

## Lesson 04 — closing

- **[The ultimate SO_LINGER page, or: why is my tcp not reliable](https://blog.netherlabs.nl/articles/2009/01/18/the-ultimate-so_linger-page-or-why-is-my-tcp-not-reliable)** — Bert Hubert, 2009. **What happened.** Program A sends a million bytes, every call succeeds, and program B gets fewer. The author asked the people who write the kernel. **Why it matters here.** It is question 3 of the Knowledge Check, so answer that first. **Look for** the role of the short welcome message that nobody read.
- **[This is strictly a violation of the TCP specification](https://blog.cloudflare.com/this-is-strictly-a-violation-of-the-tcp-specification/)** — Marek Majkowski, Cloudflare, 2016. **What happened.** Once in thousands of runs, a connection inside of one computer timed out. The cause was an older connection that a program had never closed. **Why it matters here.** A forgotten descriptor can disturb a stranger. **Look for** the word `CLOSE-WAIT`, and say which side has work to do.

## Lesson 05 — silence

- **[When TCP sockets refuse to die](https://blog.cloudflare.com/when-tcp-sockets-refuse-to-die/)** — Marek Majkowski, Cloudflare, 2019. **What happened.** Connections that should have ended were still there. The author tested each phase of a connection with a partner who falls silent. **Why it matters here.** It is Ines's Monday, measured. **Look for** the heading "Idle ESTAB is forever".
- **[Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)** — Marc Brooker, Amazon, 2019. **What happened.** The article collects how Amazon's teams choose time limits and repeat requests. **Why it matters here.** It gives you a method in place of a guess. **Look for** what they say about `SO_RCVTIMEO`, and compare it with question 2.
- **[TCP Keepalive is a lie](https://codearcana.com/posts/2015/08/28/tcp-keepalive-is-a-lie.html)** — the blog Code Arcana, 2015. **What happened.** A database should notice within 30 seconds that its partner is gone. In the test it did not, even after minutes. **Why it matters here.** The option was set, and still something was missing. **Look for** the state in which a connection must be so that keep-alive works.
- **[Some things about getaddrinfo that surprised me](https://jvns.ca/blog/2022/02/23/getaddrinfo-is-kind-of-weird/)** — Julia Evans, 2022. **What happened.** Two programs on one computer got different answers for the same name. **Why it matters here.** You use this function in Task 1. **Look for** the tool that does not read `/etc/hosts`.

## After the Tasks

- **[netcat.c](https://github.com/openbsd/src/blob/master/usr.bin/nc/netcat.c)** — OpenBSD. **What happened.** This is the `nc` that is installed on your Ubuntu, in the version of its authors. **Why it matters here.** It serves both directions in one process, with the call `poll`, which waits for several descriptors at once. Chapter 25 is about its successor. **Look for** the function `readwrite` and the flag `Nflag`.
- **[Beej's Guide to Network Programming](https://beej.us/guide/bgnet/html/)** — Brian Hall, still kept up to date. **What happened.** The author wrote down everything that cost him time with sockets, with jokes and complete programs. **Why it matters here.** Much of it is your Tasks 1 and 2, solved by somebody else. **Look for** the section "Son of Data Encapsulation", and compare its message with your `frame`.
