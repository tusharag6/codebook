---
sidebar_label: "02 · Transports"
mdx:
  format: md
---

# Lesson 02 — What survives a lost packet?

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 40 min

## 1. PulseShop incident

A product image arrives with a missing middle piece. Meanwhile, a live display of site visitors has newer samples waiting behind an old one. Should both transfers wait for their missing data?

## 2. Why an address is only a start

In Lesson 01 the browser turned a name into an IP address. Knowing the address does not move any data yet. Three more questions are open.

### How does data travel?

Computers store everything as **bytes**. One byte is a small unit, enough for one English letter. A product image might be 500,000 bytes.

The network does not send that as one block. The image travels in many small pieces. For a TCP connection, TCP (section 3) cuts the outgoing data into pieces called **segments**. **Internet Protocol (IP)** carries each one inside a small, separately addressed bundle called a **packet**. A **protocol** is an agreed set of rules, so that both ends understand each other.

A **router** is a machine that receives a packet and passes it one step closer to its destination. It does not plan the whole journey. It only chooses the next step.

Picture mailing a book as 300 numbered postcards. Each card travels alone. Some may take a different road, arrive late or never arrive.

IP promises **best effort** only: it tries, and it does not guarantee. No promise of arrival, order or a single copy.

### Which program gets it?

One server can run a web service, a database and an email service at the same address. A **port** is a number that says which one. If the IP address is the building, the port is the flat number.

HTTPS commonly uses port 443.

A **socket** is what the operating system gives a program so it can send and receive: the program's end of the line.

### Who deals with lost packets?

Not IP. A second layer of rules sits on top of it, called the **transport**. There are two you need: TCP and UDP.

## 3. Two different promises

### TCP: everything, in order

**Transmission Control Protocol (TCP)** gives the program a **stream**: bytes that come out in the same order they went in, in each direction.

How it manages that:

1. It numbers the bytes. These are **sequence numbers**.
2. The receiver reports back how far it has got with no holes. This report is an **acknowledgment (ACK)**.
3. If the sender concludes something was lost, it sends it again. This is **retransmission**.

How does the sender conclude that? It has two clues.

- **A timer runs out.** No ACK arrived in time.
- **The same ACK keeps repeating.** Say bytes 1–50 arrived and 51–60 went missing. Each later piece that arrives makes the receiver say again "I am still waiting for byte 51". After three such repeats, TCP resends without waiting for the timer.

Neither clue is proof. The data may only be late. If the network stays broken, TCP gives up and the connection fails.

One surprise: a stream has no message boundaries. If the sender writes `HELLO` and then `BYE`, the receiver may read `HELLOBYE` in one go, or `HEL` then `LOBYE`. The programs need their own rule for where a message ends, such as "first send the length".

A **TCP connection** is a conversation that each end keeps track of separately: which bytes it sent, received and heard acknowledged. The two records can disagree for a while when messages are late or lost. It is identified by four values: client address, client port, server address, server port. That is why thousands of shoppers can all use server port 443 at once. Their address and port differ.

### UDP: send and hope

**User Datagram Protocol (UDP)** sends separate messages called **datagrams**. It has no setup, no resending and no ordering.

Each datagram that arrives is whole, with its boundary kept. But some may be missing, doubled or out of order. If a program needs reliability on top of UDP, it has to build it.

| Question | TCP | UDP |
| --- | --- | --- |
| Setup before sending? | Yes | No |
| Lost data resent? | Yes | No |
| Arrives in order? | Yes | Not promised |
| Message boundaries kept? | No | Yes |

## 4. Follow one connection

### The handshake

Before TCP carries data, both ends agree on their starting numbers. This is the **handshake**. It has three messages. `SYN` means "here is my starting number". `ACK` means "the next number I expect from you is".

The starting numbers below are made up for the example.

| Step | Who sends | Message | Plain words |
| --- | --- | --- | --- |
| 1 | Client | `SYN`, sequence 40 | "I want to talk. I start at 40." |
| 2 | Server | `SYN`, sequence 90, `ACK` 41 | "Heard 40, so 41 is next. I start at 90." |
| 3 | Client | `ACK` 91 | "Heard 90, so 91 is next." |

Why 41 and not 40? The `SYN` itself counts as one sequence number.

![The client at 192.0.2.5 port 51000 sends SYN with sequence 40. The server at 192.0.2.9 port 443 replies with SYN, sequence 90, and ACK 41. The client sends ACK 91 and can then send data.](../figures/02-02-handshake.svg "Client 192.0.2.5:51000 and server 192.0.2.9:443. The client waits for one trip out and back before it can send data.")

### The cost of the handshake

The time for a message to go there and for the reply to come back is the **round-trip time (RTT)**. It is measured in **milliseconds (ms)**: thousandths of a second.

The client must wait for step 2 before it can send its data. So a new connection costs about one RTT before anything useful leaves. With an RTT of 40 ms, that is 40 ms of waiting. The server receives step 3 about half an RTT after the client sends it.

### A hole in the stream

Suppose the receiver has bytes 41–50 and 61–70. Bytes 51–60 were lost.

1. The program can read 41–50.
2. Bytes 61–70 are on the machine, in a waiting area called a **buffer**.
3. The program cannot read them yet. TCP promised order.
4. The receiver keeps replying `ACK` 51: "I am still waiting from 51".
5. The sender resends 51–60.
6. Now the program can read 51–70 at once.

![Three blocks of bytes. 41 to 50 have arrived and the application can read them. 51 to 60 are missing. 61 to 70 have arrived but wait in the buffer.](../figures/02-02-gap.svg "The right block is already on the machine. TCP still holds it back, because the application reads bytes in order.")

An ACK means only "these bytes reached the other computer's TCP". It does not say the program read them, decoded the image or saved a purchase.

## 5. Choose the cost you can tolerate

### Two kinds of slowing down

- **Flow control** stops a sender from sending more than the **receiver** can accept.
- **Congestion control** adjusts the sending rate as the sender learns how much the **network** can carry. It can still send too much for a while.

TCP does both. A program that sends a lot over UDP has to provide its own.

### Is the lost piece still worth having?

Ask that question about your data.

| What you send | What a lost piece does | What fits |
| --- | --- | --- |
| A file | Ruins the result | Wait for the missing piece |
| A fresh total every second, “37 visitors” | Little. The next total replaces it | Skip it and move on |
| A series of changes, “add five” | Every later total is wrong | Do not lose any |

Compare rows two and three. Start at 30. The changes are +5, then +2. The true total is 37. Lose the "+5" and you show 32, and you stay wrong. If you had sent totals (35, then 37), losing 35 would not matter once 37 arrives.

**Misconception: "UDP is faster, TCP is slow."** UDP skips the setup and does not hold data back behind a hole. It does not make packets travel faster.

### Newer is not the same as recent

A sensor numbers its samples. Sample 42 was made after sample 41, if the counter never restarted. Both may still have sat in a queue for a minute.

To know the age you need the time it was created, and how far the two computers' clocks can disagree. Suppose they differ by at most 100 ms. A sample that looks 950 ms old may really be 1,050 ms old:

```text
apparent age            950 ms
possible clock error  + 100 ms
oldest it may be      1,050 ms
```

A timer started when the sample arrives only tells you how long you have had it.

One limit on your choices: a web page cannot send raw UDP. It can only use what the browser offers.

## 6. Knowledge Check

1. What state does the third message of the TCP handshake confirm for the server?
2. A client receives a TCP acknowledgment for all its purchase bytes, then the connection fails. What is known about the purchase outcome?
3. Why might a lost update matter differently for a stream of complete positions and a stream of position changes?
4. A count is stamped 10:00:00.000. It arrives when the phone reads 10:00:01.900, and the two clocks differ by at most 200 ms. Can the app promise that the count is under two seconds old? Show the arithmetic.

## 7. Micro-exercise

Draw arrival order `1, 3, 2` for three consecutive byte ranges on TCP and for three independent numbered UDP messages, mark the earliest point the program can see item 3 in each case, then repeat with item 2 lost forever and write what the program sees.

## 8. Feedback and correction

Send the two traces, your answers and `READY`; if you treated every packet as a message the program receives, redraw which byte range TCP can hand over before attempting the next Lesson. Evidence for this Lesson
