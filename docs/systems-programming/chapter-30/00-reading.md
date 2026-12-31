---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 30 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — ownership

- **[What is Ownership?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)** — The Rust Programming Language. **What happened.** The official book explains the same three rules, more slowly and with drawings of the stack and the heap. **Why it matters here.** It is the best next page if this Chapter was too fast. **Look for** the drawing of two strings that point to one block, and say what C would do at the end of the function.
- **[Rust in Android: move fast and fix things](https://security.googleblog.com/2025/11/rust-in-android-move-fast-fix-things.html)** — Google, Jeff Vander Stoep, 2025. **What happened.** Android has about 5 million lines of Rust. The authors count its holes, compare them with C and C++, and describe their first bug of memory in Rust, found just before it was shipped. **Why it matters here.** It is a report with numbers, written by a team that likes the language. **Look for** the part of the program in which the bug stood, and what else stopped it.

## Lesson 02 — borrowing

- **[What's a reference in Rust?](https://jvns.ca/blog/2017/11/27/rust-ref/)** — Julia Evans, 2017. **What happened.** Somebody who had read the book was still confused, and wrote down what an `&` really is. **Why it matters here.** You know pointers, so you can read it from the other side. **Look for** the difference between a reference to a number and a reference to a text.
- **[Fish 4.0: The Fish Of Theseus](https://fishshell.com/blog/rustport/)** — The fish shell team, 2024. **What happened.** A shell was moved from C++ to Rust, piece by piece, while it went on working. **Why it matters here.** You built a shell, and you will have to decide in the design what is worth a move. **Look for** what they say about threads, and which platform they lost.

## Lesson 03 — Option and Result

- **[Cloudflare outage on November 18, 2025](https://blog.cloudflare.com/18-november-2025-outage/)** — Cloudflare, Matthew Prince, 2025. **What happened.** A file with settings doubled in size, a limit in a Rust program was reached, and an `unwrap` did the rest. **Why it matters here.** The error was noticed, had the right type, and still stopped a network. **Look for** the few lines of Rust in the article, and write them again without the panic. What should the program use in place of the bad file?

- **[Using unwrap() in Rust is Okay](https://burntsushi.net/unwrap/)** — Andrew Gallant, 2022. **What happened.** People told beginners never to use `unwrap`. The author of well-known Rust tools disagrees, and gives a rule for when it is right. **Why it matters here.** It is the other side of the Cloudflare story, and both can be true. **Look for** the difference between a bug in the program and an error in its input.

## Lesson 04 — slices, numbers, unsafe

- **[TARmageddon (CVE-2025-62518)](https://edera.dev/stories/tarmageddon)** — Edera, Alex Zenla, 2025. **What happened.** Two sizes for one entry, and a library that jumps by the wrong one. **Why it matters here.** It is your Task, with a bug that no compiler sees. **Look for** the archive inside of the archive, and draw its blocks.
- **[Myths and Legends about Integer Overflow in Rust](https://huonw.github.io/blog/2016/04/myths-and-legends-about-integer-overflow-in-rust/)** — Huon Wilson, 2016. **What happened.** People believed that overflow is undefined, or that it is always checked. Both are wrong. **Why it matters here.** It explains why the check is missing with `-O`. **Look for** the four families of functions with which you can say what you mean.
- **[How much does Rust's bounds checking actually cost?](https://readyset.io/blog/bounds-checks)** — Readyset, 2022. **What happened.** The makers of a database removed the comparisons and measured. **Why it matters here.** It is a good example of a careful measurement with a boring result. **Look for** the number of checks for one query, and for the word "noise".

## After the Tasks

- **[header.rs of the library tar](https://github.com/composefs/tar-rs/blob/main/src/header.rs)** — the tar-rs project. **What happened.** The most used library for this format does your Task 1, and also writes headers. **Why it matters here.** Compare how its functions for number fields treat a first byte of 128. **Look for** the word `unsafe`, and say whether you agree with each use.
- **[dropping hyper](https://daniel.haxx.se/blog/2024/12/21/dropping-hyper/)** — Daniel Stenberg, 2024. **What happened.** For four years, `curl` could use a part written in Rust. Then the project removed it again. **Why it matters here.** The reason was neither speed nor bugs, and it belongs to part 2 of your design. **Look for** the kind of person who was missing.
