---
mdx:
  format: md
---

# Lesson 02 — What survives a lost packet?

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 20 min

## 1. PulseShop incident

A product image arrives with a missing middle piece. Meanwhile, a live display of site visitors has newer samples waiting behind an old one. Should both transfers wait for their missing data?

## 2. Why an address is only a start

**Internet Protocol (IP)** carries packets, individually addressed units of data. A **router** forwards a packet toward its destination using a routing table. Each router makes a local next-hop decision. Packets can disappear, arrive late or take different paths. IP provides best-effort delivery.

The receiving machine may run several services. A **port** selects a communication endpoint within a transport protocol. HTTPS commonly uses port 443. TCP port 443 and UDP port 443 are distinct. A **socket** is the operating system's interface for the program to send and receive data.

## 3. Two different promises

**Transmission Control Protocol (TCP)** exposes an ordered stream of bytes in each direction. It assigns sequence numbers, acknowledges progress and resends data when it infers loss. The application reads contiguous bytes. If a gap cannot be repaired, the connection may fail. Two writes by the sender might arrive in a single read, so the application protocol needs a rule for message boundaries.

A **TCP connection** can be identified within TCP by the local and remote IP addresses and ports. Many clients can share one server port because the other values differ.

**User Datagram Protocol (UDP)** sends separate messages called datagrams. It has no built-in connection handshake, retransmission or ordering. A received datagram keeps its message boundary, but an application may see omissions, duplicates or reordering. A higher-level protocol can add reliability.

## 4. Follow one connection

The **handshake** initializes the state at both ends. `SYN` starts sequence numbering. `ACK` tells the peer the next sequence number expected. Simplified, with illustrative starting numbers and no data in the handshake:

![The client at 192.0.2.5 port 51000 sends SYN with sequence 40. The server at 192.0.2.9 port 443 replies with SYN, sequence 90, and ACK 41. The client sends ACK 91 and can then send data.](../figures/02-02-handshake.svg "Client 192.0.2.5:51000 and server 192.0.2.9:443. The client waits for one trip out and back before it can send data.")

Each SYN occupies one sequence number. Acknowledging both lets each end check that the other heard its starting point. Three messages need roughly one **round-trip time (RTT)** before the client can send its next data under these assumptions. One RTT measures a journey out and back. The server receives the final ACK later.

Suppose the receiver has bytes 41–50 and 61–70. It still needs byte 51. TCP can buffer the later range, but the application cannot read past the gap. An acknowledgment of byte progress says nothing about whether the application decoded the image or saved a purchase.

![Three blocks of bytes. 41 to 50 have arrived and the application can read them. 51 to 60 are missing. 61 to 70 have arrived but wait in the buffer.](../figures/02-02-gap.svg "The right block is already on the machine. TCP still holds it back, because the application reads bytes in order.")

## 5. Choose the cost you can tolerate

**Flow control** stops a sender from sending more than the receiver can accept. **Congestion control** stops it from sending more than the network can carry. TCP has both. A program that sends a lot over UDP has to bring its own.

| What you send | What a lost piece does | What fits |
| --- | --- | --- |
| A file | Ruins the result | Wait for the missing piece |
| A fresh total every second, “37 visitors” | Little. The next total replaces it | Skip it and move on |
| A series of changes, “add five” | Every later total is wrong | Do not lose any |

**Newer is not the same as recent.** A sensor numbers its samples. Sample 42 comes after 41, if the counter never restarted. Both may still have waited in a queue for a minute. To judge the age you need the time of creation, and you need to know how far the two clocks can differ. Suppose they differ by at most 100 ms. A sample that looks 950 ms old may really be 1,050 ms old. A timer that starts on arrival tells you only how long the sample has been with you.

One limit on your choices. A web page cannot send raw UDP. Its options are the transports the browser offers.

## 6. Knowledge Check

1. What state does the third message of the TCP handshake confirm for the server?
2. A client receives a TCP acknowledgment for all its purchase bytes, then the connection fails. What is known about the purchase outcome?
3. Why might a lost update matter differently for a stream of complete positions and a stream of position changes?
4. A count is stamped 10:00:00.000. It arrives when the phone reads 10:00:01.900, and the two clocks differ by at most 200 ms. Can the app promise that the count is under two seconds old? Show the arithmetic.

## 7. Micro-exercise

Draw arrival order `1, 3, 2` for three consecutive byte ranges on TCP and three independent numbered UDP messages. Mark the earliest point the application can see item 3 in each case. Repeat with item 2 lost forever.

## 8. Feedback and correction

Send the two traces and `READY`. If you treated every packet as an application message, redraw the receiver's available byte range before attempting the next Lesson.

Evidence for this Lesson
