---
sidebar_label: "04 · Slices"
mdx:
  format: md
---

# Lesson 04 — A card that knows too much

> **Chapter 30** · **Phase 1** · **Estimated time**: 25 min

## 1. Sixty letters for Mia

An access card holds 16 bytes: first the length of the name, then the name. `door-07` prints the name. Somebody has written the number 60 into the first byte of a card. The door prints this, and the bytes that no terminal shows appear here as dots:

```text
Mia....................1.......key of the server room: 7731.
```

The card contains "Mia" and nothing else.

## 2. A pointer has no end

```c
fwrite(card + 1, 1, card[0], stdout);
```

`card` is an address. It does not know that 16 bytes belong to it. So `fwrite` prints 60, and behind the card another block lies on the heap. You met such reports in Chapter 04 and the rule in Chapter 09: never believe a length. The rule is right, but nobody enforces it. The sanitizer would, but it is not built into the program on the door.

## 3. An address with a length

Rust has pointers without a length too, but you hardly ever need them. For a piece of memory you use a **slice**, written `&[u8]`. It is a reference of two numbers: the address and the length. `&card[1..4]` is the slice with the bytes 1, 2 and 3. The end is not included.

```text
fn name(card: &[u8]) -> &[u8] {
    let length = usize::from(card[0]);
    &card[1..1 + length]
}
```

`usize` is the type for sizes and positions, like `size_t`. `usize::from` turns a byte into one. With an honest card the function returns `[77, 105, 97]`, the bytes of "Mia". (`println!("{:?}", x)` prints such lists, and an `Option` too.) With the 60 it ends here:

```text
thread 'main' panicked at card.rs:3:10:
range end index 61 out of range for slice of length 16
```

Before each access the program compares the position with the length. This is a comparison **at run time**, in the finished program, on the door. It cannot happen in the compiler, because nobody knew the 60 at that time.

![A card of 16 bytes with the length 60 in front, and behind it the text key of the server room. The C program reads 60 bytes, over the end of the card. In Rust the slice carries the length 16, and the comparison of 61 with 16 stops the program before the first byte is read.](../figures/30-04-slice.svg "The slice knows its end. The pointer does not.")

A panic is better than a leaked key. But a door that stops because of one bad card is not good either. So ask politely:

```text
card.get(1..1 + length)
```

`get` returns an `Option`: `Some` with the slice, or `None` if it does not fit. No panic, and the caller decides.

## 4. Numbers that turn over

Chapter 02 showed it, and Chapter 09 again: a sum can become too large for its type and start again at 0. A check such as `start + length <= size` then says yes to a huge length. With 32 bits, 16 and 4,294,967,290 make 10.

In Rust, an ordinary `+` behaves in **two** ways. In a normal build it is checked:

```text
attempt to add with overflow
```

That is a panic. In an optimised build with `-O`, the check is left out by default, and the result is 10. It is the documented result, not undefined behaviour as with `int` in C. But it is wrong, and nobody says a word. The option `-C overflow-checks=on` keeps the check.

For numbers from outside, do not depend on the build. Say what you mean:

```text
start.checked_add(length)
```

This returns `Some(76)` for the length 60, and `None` for the huge one, in every build. `checked_mul` and `checked_sub` exist too. With `?` behind it, a function that returns an `Option` ends at once with `None`. In place of overflow you now have a case, as in Lesson 03.

**One more trap.** `size as i32` cuts a number to the smaller type without a check and without a warning, as C does. `i32::try_from(size)` returns a `Result`, and `u64::from(byte)` works only where nothing can be lost.

## 5. Trade-offs and misconceptions

- **"Rust has no bugs of memory" is almost true, with one word as the exception: `unsafe`.** Inside `unsafe { … }` you may follow a raw pointer and call C functions, and the compiler believes you. `unsafe { *card.as_ptr().add(60) }` compiles and read the value 217 in one build and 0 in another. The library itself needs such blocks to talk to the kernel. The gain is that you can **search** for the word and look there first. You will not need it in this Chapter.
- **The comparisons cost time, usually little.** In a simple loop the compiler can often prove that they are not needed. One company switched them off in its database and could not find a difference larger than the noise.
- **A panic is a clean stop, not a repair.** If a stranger can cause it with a file, they can stop your service with a file.
- **Text is not bytes.** A `String` must be valid UTF-8, and creating one is checked. File names and archives contain any bytes. Keep them as `Vec<u8>` and write them out as bytes. Otherwise you get an error, or a name that has silently changed.

**What stays.** In October 2025 a hole with the name TARmageddon became known in several `tar` libraries, all written in Rust. An archive can state the size of a file in two places. The library used the wrong one for its jump, landed inside of the content and took the bytes there for headers. So a stranger could smuggle in files that no check had seen. Every access was inside its slice. No number turned over. The program did exactly what was written, and that was wrong.

**Limit.** The compiler and the run-time checks know what memory is allowed. They do not know the format of an archive, the rules of a folder or the meaning of a zero. For that you still need Chapter 09, and tests.

## 6. Knowledge Check

1. A slice has 10 bytes, with the positions 0 to 9. For each expression, say what happens: `bytes[9]`, `bytes[10]`, `&bytes[4..10]`, `bytes.get(10)`, `&bytes[10..10]`. For the last one, think of the length of the result.
2. `left` is a `u64` that was read from a file and holds 100. Then comes `let rest = left - 512;`. What happens in a normal build, and what with `-O`? Give the approximate size of the wrong result. Which function from section 4 would you use, and what would you get?
3. A program reads records into one buffer of 64 bytes again and again. A record says "20 bytes", but only 5 have arrived. The program prints `&buffer[..20]`. Will Rust stop it? What does the user see, and which bug from section 5 is a relative of it?

## 7. Micro-exercise

Write a function `fn field(block: &[u8], start: usize, length: usize) -> Option<&[u8]>`, which returns `length` bytes from `start`, or `None` if they are not all inside. It must never panic, whatever the numbers are. First write a table with at least seven calls on a block of 16 bytes and the expected answers. Among them: a length of 0, a field that ends exactly at the end, one byte more, a start behind the end, and `usize::MAX` as length. Then write the function and run the table in a normal build and with `-O`. A good answer has the same results in both builds, and one version that you tried first and that did not.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will take one bug from your `journal/mistakes.md`, and you say whether it would be stopped by the compiler, stopped at run time, or not at all. If your sentence began with "Rust prevents overflow", divide it into three: normal build, `-O`, and `checked_add`.
