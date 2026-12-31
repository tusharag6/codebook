---
sidebar_label: "03 · Messages in a stream"
mdx:
  format: md
---

# Lesson 03 — Three messages, one read

> **Chapter 24** · **Phase 1** · **Estimated time**: 25 min

## 1. The door that opened and nobody saw it

Each door now reports to `web-03`. One event, one `write`. Tomas's receiver does one `read` per event, and it was perfect while he typed the events by hand. On Monday at eight, three events come quickly after each other. The receiver counts one. Its log shows why:

```text
read = 39  "door-07 open\ndoor-12 open\ndoor-07 shut\n"
```

Nothing was lost. Three times 13 bytes were sent, and 39 have arrived. But the sender made three calls, and the receiver needed only one.

## 2. Nobody promised you messages

TCP promises that all bytes arrive, in order, and none twice. It promises nothing about where one `write` ended. You know this from the pipe: Chapter 06 had short reads, and Chapter 11 a store with two ends. A connection is the same, over a longer way.

There are more reasons for it now. The sender's kernel may collect small pieces. The network carries limited pieces, so large ones are cut. The receiver's kernel puts everything into one store until somebody reads. With each step the old borders disappear.

It also goes in the other direction. The same three events, with a receiver that reads at most 20 bytes:

```text
read = 20  "door-07 open\ndoor-12"
read = 19  " open\ndoor-07 shut\n"
```

Now an event is torn in two, and this has nothing to do with a slow network.

## 3. Say where a message ends

If the stream does not carry the borders, the bytes must do it. This is called **framing**, and the description of the bytes is a **protocol**. There are two common ways.

**A separator.** Each message ends with a byte that never occurs inside, such as `\n`. The receiver collects bytes until it sees one. People can read it and type it with `nc`. But what if a message may contain a line end? Then you must write that one differently, and undo it on the other side.

**A length first.** The receiver reads a number of fixed size and then knows how many bytes belong to the message. Any content is allowed. This is "door-07 open" with a length of 4 bytes:

```text
00 00 00 0c   64 6f 6f 72 2d 30 37 20 6f 70 65 6e
12 follow     d  o  o  r  -  0  7     o  p  e  n
```

The number stands in network byte order, as the port did in Lesson 01. For 4 bytes the function is `htonl`, and `ntohl` turns it back. If one side forgets it, 12 becomes 0c 00 00 00, which is 12 × 16,777,216 = 201,326,592 bytes. The receiver would wait for them.

Real protocols mix both. A web server ends each line of its head with `\r\n` and marks the end of the head with an empty line. One of the lines can say `Content-Length: 12`, and then exactly 12 bytes follow, whatever they are.

## 4. Reading with a length

The receiver has one pattern: take exactly 4 bytes, then exactly as many as they say, then begin again. "Exactly" is the important word, because even the four bytes can come in two pieces.

![The same 39 bytes in three rows. First as three writes of 13, 13 and 13 bytes. Then as one read of 39. Then as reads of 20 and 19, where the first cut lies inside the second message.](../figures/24-03-stream.svg "The cuts in the lower rows have nothing to do with the messages.")

Now look at the possible ends. `read` answers 0 when the partner has finished:

| End comes … | Meaning |
| --- | --- |
| before the first byte of a length | The partner has finished properly |
| after 1 to 3 bytes of the length | Something is cut |
| inside the content | Something is cut |

A receiver that treats these cases alike reports a broken transfer as a success.

**The number comes from a stranger.** The four bytes `ff ff ff ff` say that 4,294,967,295 bytes will follow. A program that believes this asks for 4 GB of memory, or waits for years. So a protocol needs a **largest length**, and the receiver checks it before it does anything else. After a forbidden length you cannot go on reading: you do not know where the next message begins. The only honest answer is to close the connection.

## 5. Trade-offs and misconceptions

- **"It works on my computer" proves little here.** On one machine, a small `write` often does arrive as one `read`. The fault shows up with larger messages, a real network or a busy receiver.
- **A pause between two writes is no border.** It makes the fault rarer, and so harder to find.
- **A separator needs a limit too.** A partner who never sends `\n` fills your memory just as well.
- **One `write` for length and content is better than two.** Two are not wrong. But small pieces may be held back and collected, and then the content waits for the answer to the length. On a long way you notice that.
- **"Use a different protocol with borders."** UDP, the other common set of rules, keeps messages apart. In return it may lose them, double them or change their order.

**When two readers disagree.** Suppose two programs on the way of a web request see its end in different places. Then the rest of one request becomes the beginning of the next one, perhaps that of another user. This is a known class of attack. A protocol with two ways to give a length must say which one wins.

**Limit.** Framing finds the borders. It does not say whether the message makes sense, whether it was changed, or who sent it.

## 6. Knowledge Check

1. The three events of section 1 lie complete in the receiver's kernel. The program reads at most 30 bytes per call. What do the first, second and third `read` return, if the sender has already finished? Where are the cuts?
2. Take these bytes apart into messages with a length of 4 bytes in front: `00 00 00 02 6f 6b 00 00 00 00 00 00 00 03 79 65 73`. How many messages are there, and which one is unusual?
3. The door's protocol uses `\n` as its separator. From next month, each event may have a note that a person types, and notes may have several lines. Give two ways to repair the protocol, and one disadvantage for each.

## 7. Micro-exercise

Write the function `int next_line(char *store, size_t *used, char *line)` for a protocol with the separator `\n`. `store` holds the bytes that have arrived so far. If there is a complete line in it, the function copies it to `line`, removes it from `store` and returns 1. Otherwise it changes nothing and returns 0. Test it without a network: add the pieces `"do"`, `"or-07\ndoor"` and `"-12\n\n"` one after the other, and after each piece call it until it returns 0. Predict all lines first. A good answer shows the content of `store` after each piece, and says what should happen when the store is full.

## 8. Feedback and correction

Send your function, the predictions and the answers with `READY`. The instructor will cut the same bytes at other places, and your lines must stay the same. If your solution depends on `read` returning one message, count the calls in section 1 on both sides.
