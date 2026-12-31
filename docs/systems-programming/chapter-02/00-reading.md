---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 02 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — bytes and hex

- **[Some possible reasons for 8-bit bytes](https://jvns.ca/blog/2023/03/06/possible-reasons-8-bit-bytes/)** — Julia Evans, 2023. **What happened.** The author asked why a byte has eight bits and collected answers from people who remember other sizes. **Why it matters here.** What looks like a law of nature was a decision. **Look for** the reason that has to do with text.
- **[Configuring Git to handle line endings](https://docs.github.com/en/get-started/git-basics/configuring-git-to-handle-line-endings)** — GitHub documentation, undated. **What happened.** People on Windows and Linux work on the same files, and every line can end in two ways. **Why it matters here.** It is the invisible byte from section 1. This repository has a rule for it too, in `.gitattributes`. **Look for** what Git does to your file without telling you.

## Lesson 02 — numbers that do not fit

- **[Postmortem on the read-only outage of Basecamp](https://signalvnoise.com/svn3/postmortem-on-the-read-only-outage-of-basecamp-on-november-9th-2018/)** — Basecamp, 2018. **What happened.** A table ran out of numbers at 2,147,483,647. For almost five hours nobody could write anything. **Why it matters here.** You know this number. **Look for** what the team had known in advance.
- **[Approaching the kernel year-2038 end game](https://lwn.net/Articles/776435/)** — LWN, 2019. **What happened.** Many systems count seconds since 1970 in 32 bits. That counter ends in January 2038. **Why it matters here.** It is your calculation "when does it run out?" for half of the world's devices. **Look for** which part the kernel cannot repair alone.

## Lesson 03 — negative numbers

- **[Would you like signs with those chars?](https://lwn.net/Articles/911914/)** — LWN, 2022. **What happened.** A programmer of the Linux kernel found a mistake that existed only on some processors, because `char` is signed on one and unsigned on another. **Why it matters here.** The trap from section 4 catches experts too. **Look for** which of the two meanings they want to choose for everybody.
- **[Extra, Extra: Nearly All Binary Searches and Mergesorts are Broken](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/)** — Google, 2006. **What happened.** A search routine that had been proven correct in a famous book failed after two decades, on very large arrays. **Why it matters here.** A sum turned negative. **Look for** how long the same mistake stayed hidden in Java.

## Lesson 04 — text is bytes

- **[The Absolute Minimum Every Software Developer Must Know About Unicode](https://www.joelonsoftware.com/2003/10/08/the-absolute-minimum-every-software-developer-absolutely-positively-must-know-about-unicode-and-character-sets-no-excuses/)** — Joel Spolsky, 2003. **What happened.** The author met too many programmers who believed that text is simple. **Why it matters here.** It tells the history that this Lesson skipped. **Look for** the sentence about text without a known encoding.
- **[It's not wrong that "🤦🏼‍♂️".length == 7](https://hsivonen.fi/string-length/)** — Henri Sivonen, 2019. **What happened.** One emoji has the length 7, 5, 17 or 1, depending on the programming language. **Why it matters here.** You work with JavaScript, and this explains its answer. **Look for** which length the author finds most useful, and for what.

## Lesson 05 — byte order

- **[On Holy Wars and a Plea for Peace](https://www.rfc-editor.org/ien/ien137.txt)** — Danny Cohen, 1980. **What happened.** Engineers fought about the order of bytes, and one of them compared it to a war in *Gulliver's Travels* about how to open an egg. **Why it matters here.** This text gave the two orders their names. **Look for** what the author thinks is more important than the right choice.
- **[Encoding](https://protobuf.dev/programming-guides/encoding/)** — Google documentation, undated. **What happened.** Google describes byte by byte how its programs send numbers to each other. **Why it matters here.** It is a real answer to this Chapter's design part. **Look for** how a small number gets by with one byte.

## After the Tasks

- **[The byte order fallacy](https://commandcenter.blogspot.com/2012/04/byte-order-fallacy.html)** — Rob Pike, 2012. **What happened.** The author was tired of programs that ask "am I on a big-endian computer?" and explained why nobody needs to. **Why it matters here.** It solves Task 1 with shifts. Compare it with your version. **Look for** why he calls swapping bytes a sign of trouble.
- **[xxd.c](https://github.com/vim/vim/blob/master/src/xxd/xxd.c)** — part of the editor Vim, since 1990. **What happened.** One small tool has collected options and repairs for more than 30 years. **Why it matters here.** You built its heart. **Look for** the long list of changes at the top, and one that you would have needed as well.
