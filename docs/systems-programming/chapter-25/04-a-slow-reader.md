---
sidebar_label: "04 · A slow reader"
mdx:
  format: md
---

# Lesson 04 — The laptop that ate the memory

> **Chapter 25** · **Phase 1** · **Estimated time**: 25 min

## 1. One recording, 500 doors offline

The relay now has one thread, non-blocking descriptors and `epoll`. It also carries other connections out of Hall 4, among them the camera archive on `web-03`.

At 14:10 a guard opens a recording of 6 GB on a laptop, at the far end of the hall, with a weak wireless signal. At 14:11 the relay is gone. The kernel has ended it because `web-04` had no memory left. All 500 doors are offline, and none of them had anything to do with the recording.

"It never waited for the laptop," says Tomas. "I took care of that." "That was the problem," says Ines.

## 2. Fast in, slow out

`web-03` delivers 100 MB per second. The laptop takes 2 MB per second. The relay stands in between:

```text
100 MB/s in − 2 MB/s out = 98 MB more per second
4,000 MB of memory / 98 MB per second ≈ 41 seconds
```

When the laptop's connection was full, `write` said "not now", as you saw in Lesson 02. So Tomas put the rest into memory and went on reading from `web-03`, because there was always more to read. The relay had promised the server that it would take everything.

This is a measured result with two versions of a relay. A server sends 200 MB as fast as it can, and the client reads nothing at all:

| Store per direction | The server could send | Memory of the relay |
| --- | ---: | ---: |
| grows as needed | all of the 200 MB, in 190 ms | 197,420 kB |
| 32 KB | 7,368,437 bytes, then `EAGAIN` | 2,052 kB |

## 3. A small store, and the right to stop

The second version has a store of fixed size for each direction. It follows two sentences:

- Read from the sender only while the store has room.
- Write to the receiver only while the store has bytes.

What happens if the store is full? The relay simply does not read any more from this server. The bytes from `web-03` stay in the kernel's store. When that one is full too, TCP tells the kernel of `web-03` that there is no more room. Then the store over there fills up, and in the end the server's own `write` says "not now".

So the slowness of the laptop travels back, from store to store, until it reaches the one who produces the data. Chapter 22 called this **backpressure**. Of the 7,368,437 bytes, 32,768 lie in the relay. All others lie in the kernels' stores on the way. After that, the server is exactly as fast as the laptop.

![A chain from left to right: server, kernel stores, relay with a small store, kernel stores, laptop. The stores are full. Under the chain, an arrow runs from the laptop back to the server.](../figures/25-04-slow.svg "The bytes run to the right. The slowness runs to the left, without a single message from the relay.")

The doors have stores of their own, so the full one does not matter to them.

## 4. A store that goes in a circle

The store gets bytes at one end and gives them away at the other. With an ordinary array, free space would collect at the front, and you would have to move the rest again and again. Instead, you let the array go in a circle: after the last place comes the first one. This is a **ring buffer**.

Here is one with 8 places. First `ABCDEF` comes in. Then `ABCD` goes out. Then `GHIJK` comes in:

```text
place     0 1 2 3 4 5 6 7
          A B C D E F . .     6 bytes wait, from place 0
          . . . . E F . .     2 bytes wait, from place 4
          I J K . E F G H     7 bytes wait, from place 4
```

`G` and `H` still fit at the back, and `I`, `J` and `K` go to the front. No byte was moved. But now the waiting bytes lie in **two pieces**: `EFGH` from place 4, and `IJK` from place 0. `write` takes one piece per call, so you need two calls. The free space can be in two pieces as well.

There is one question to think about before you write it. An empty ring begins and ends at the same place. A full one does too. How does your program tell them apart?

## 5. Trade-offs and misconceptions

- **"A larger store is safer."** It only fails later. If the sender is faster for long enough, every store fills up. A store helps against short bursts, never against a rate.
- **How large, then?** Memory is the store times two directions times the connections. With 32 KB and 500 connections that is 32 KB × 2 × 500 = 32,000 KB, about 32 MB in the worst case. You know this number before the first client comes.
- **"Then we close slow clients."** Sometimes this is right. A live picture from a camera should rather lose old pictures than arrive an hour late. For a file, slow is fine. It is a decision about the data, not about the network.
- **The end has to wait in line.** The server has sent everything and closed. There may still be bytes in your store. If you pass on the end at once, the laptop gets a file without its last part, and it looks complete.

**You know this from JavaScript.** In Node.js, `stream.write()` returns `false` when its store is above the limit. Nothing stops you if you ignore it, and then the memory grows, as it did here. `pipeline` takes care of it for you.

**Limit.** Backpressure works only if everybody on the way passes it on, and if the source can wait. A door that opens cannot be told to open later. There you still need a plan for "full": which events do you drop, and who learns about it?

## 6. Knowledge Check

1. A ring has 10 places and is empty, and the next byte goes to place 0. In come 7 bytes, out go 5, in come 6. How many bytes wait? In which pieces, with the first place and the length of each? How large is the largest single piece of free space?
2. A server sends 50 MB per second. The client reads nothing for 0.1 seconds, and after that 80 MB per second. How large would a store have to be so that the server never notices the pause? For how long after the pause are there still bytes in it?
3. `web-03` has sent its last byte and ended its direction. The relay's store for this direction holds 20,000 bytes, and the laptop's connection says "not now". Which wishes does the relay have for the two descriptors at this moment? When may it pass on the end?

## 7. Micro-exercise

Find the fault. A colleague has written this for one direction, and it passes all tests with small messages:

```text
if from is ready:   n = read(from, block, 4096)
                    m = write(to, block, n)
                    if m == -1 and errno == EAGAIN: wish for EPOLLOUT on `to`
if to is ready:     take back the wish for EPOLLOUT
```

Play it on paper with a receiver that accepts 1,000 bytes, then nothing for a while, then everything, while the sender has 8,192 bytes. A good answer names the bytes that get lost with their numbers, says what is missing in the program's notes, and gives the moment in which `from` must not be read.

## 8. Feedback and correction

Send your play and the answers with `READY`. The instructor will swap the fast and the slow side and ask where the bytes lie then. If you answered "a bigger store" for the guard's laptop, calculate how many such laptops 16 GB would survive.
