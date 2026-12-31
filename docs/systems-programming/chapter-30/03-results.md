---
sidebar_label: "03 · Results"
mdx:
  format: md
---

# Lesson 03 — Forty-one keys

> **Chapter 30** · **Phase 1** · **Estimated time**: 20 min

## 1. One key is missing

Each building of a customer has a file with its keys, one per line. North has 12 keys and east has 30. South was closed last week, and its file is gone. A program on `web-03` adds the three files every night:

```text
41 keys
```

The customer owns 42 and calls the police.

## 2. An error that is a number

```c
// The number of lines, or -1 if the file cannot be opened.
int count_lines(const char *path);

total += count_lines("keys/north");
total += count_lines("keys/south");
total += count_lines("keys/east");
```

12 − 1 + 30 = 41. No line crashed, the sanitizers are silent, and the exit code is 0.

In C, a function has one place for its answer, and the error must share it: -1 for `read`, `NULL` for `fopen`, a text beside it in `errno`. The caller has to know this, and has to think of it at every call. The type `int` says nothing. Your `cat` and your `cp` are full of such checks, and you know how easily one is forgotten.

What would a type look like that cannot be added by accident?

## 3. Two boxes with labels

Rust has types whose value is **one of several cases**. Such a type is called an **enum**, and each case can carry something. Two of them are used everywhere:

- `Result<i32, Error>` is either `Ok(12)` with the answer, or `Err(reason)` with the error.
- `Option<i32>` is either `Some(12)` or `None`. It is for "there is nothing", when that is no error. It replaces `NULL`.

The type in the middle can be any type. Now the same function in Rust. `fs::read` reads a whole file into a `Vec<u8>`:

```text
fn count_lines(path: &str) -> Result<i32, std::io::Error> {
    let bytes = std::fs::read(path)?;
    let mut lines = 0;
    for byte in bytes {
        if byte == b'\n' {
            lines += 1;
        }
    }
    Ok(lines)
}
```

`b'\n'` is the byte of this letter, as `'\n'` in C. The new sign is the `?` in the second line. It means: if this is `Ok`, take out what is inside and go on. If it is `Err`, **return** from the function at once and hand the error to the caller. It is the `if (fd == -1) return -1;` that you have written so many times, as one sign that you can see.

## 4. The compiler asks what you meant

Tomas adds the results as before, with `total += count_lines(path);` in a loop over the three files:

```text
error[E0277]: cannot add-assign `Result<i32, std::io::Error>` to `{integer}`
15 |         total += count_lines(path);
   |               ^^ no implementation for `{integer} += Result<i32, std::io::Error>`
```

A `Result` is not a number. You must open it first, and `match` does that. It is a `switch` that takes the value out as well:

```text
match count_lines(path) {
    Ok(lines) => total += lines,
    Err(reason) => println!("{path}: {reason}"),
}
```

```text
keys/south: No such file or directory (os error 2)
42 keys
```

If you leave out the line with `Err`, the compiler refuses: a `match` must cover every case.

![Three answers arrive at the total. In C they are 12, -1 and 30, all of the same type, and all three go into the sum, which becomes 41. In Rust they are Ok 12, Err and Ok 30. A match stands before the sum. The two Ok go into the sum, which becomes 42, and Err goes to a message.](../figures/30-03-results.svg "The error has its own way. It cannot take part in a sum.")

**The third way out.** Sometimes you are sure that nothing can go wrong, or you do not want to think about it now. `count_lines(path).unwrap()` takes out the number, and if there is none, it stops the program:

```text
thread 'main' panicked at count.rs:15:36:
called `Result::unwrap()` on an `Err` value: Os { code: 2, kind: NotFound, … }
```

This stop is called a **panic**. The program prints the place, drops what it owns and ends with exit code 101. It does not go on with a wrong number, and it does not write into foreign memory. But it does stop. In November 2025 a file with settings at Cloudflare became larger than a program allowed. The check worked and returned an `Err`. An `unwrap` stood behind it. The program that passes on the traffic of many websites panicked on machine after machine.

So `unwrap` is a sentence: "If this happens, I want the program to end here." In a test program that is fine. For data that comes from outside it is nearly always wrong.

## 5. Trade-offs and misconceptions

- **"Now all errors are handled" is wrong.** They are **visible**. In the first version with `match`, a missing file leads to a message, and the program still prints "42 keys" and returns 0. Whether 42 is a good answer when a file is missing is your decision.
- **You can still throw an error away.** If you ignore a `Result` completely, you get a warning, not an error. With `let _ = close_door();` the warning is gone too. But now everybody can see that you did it on purpose.
- **`Option` and `Result` cost almost nothing.** They are a value and a small label. There is no search for a handler, as in languages with exceptions.
- **`?` hides no exit.** Look for the sign when you search for all places where a function can end. In C you look for `return`.
- **The end of a file is not the same as an error.** `read` had three kinds of answers in Chapter 06. Rust's `read` gives `Ok(0)` at the end. `read_exact`, which fills a whole block or fails, gives an `Err` of the kind `UnexpectedEof` if the bytes run out. You decide which of them is damage.

**Limit.** Only the functions that return a `Result` can remind you. If a function returns `0` for "I do not know", Rust adds it like any other number. The type protects you only when somebody has used it.

## 6. Knowledge Check

1. For each function, choose the type of the answer, and say what the cases mean: the first line of a text that may be empty; the size of a file by its name; the length of a text that you already have.
2. A function calls `std::fs::read(a)?` and then `std::fs::read(b)?`, and returns `Ok(1)` at the end. File `a` can be read, `b` does not exist. In which order do things happen, and what does the caller get?
3. The nightly program must send a number to the customer only if it is complete. Change the behaviour of the `match` version in words: what must be remembered, what is printed at the end, and which exit code? Why would `unwrap` be a poor way to get it?

## 7. Micro-exercise

Build the program from sections 3 and 4 with files of your own for `keys/north` and `keys/east`, and none for `keys/south`. Then change it, so that `main` begins with `fn main() -> Result<(), std::io::Error>`, uses `?` in place of the `match`, and ends with `Ok(())`. `()` is Rust's `void`. Predict before you run it: is "keys" printed, and what does `echo $?` say? Try it with all three files and with one missing. A good answer has both versions, both predictions, and a sentence about which version you would give to the customer.

## 8. Feedback and correction

Send your versions and answers with `READY`. The instructor will name one of your C tools and one of its system calls, and you say whether its answer becomes a `Result`, an `Option` or neither. If you wrote "in Rust errors cannot be forgotten", correct it with the two ways from section 5 that throw one away.
