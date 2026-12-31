---
sidebar_label: "01 · Owners"
mdx:
  format: md
---

# Lesson 01 — A name that nobody owns

> **Chapter 30** · **Phase 1** · **Estimated time**: 20 min

## 1. The first card at the dinner table

Harborline gives a dinner for its customers. Tomas writes a small program on `web-03` that prints the table cards. Card 1 should say `Leonhard Maier, Hall 3`. The printer delivers this:

```text
1: ����
```

`gcc -Wall -Wextra` had printed no warning. The program ended with 0. On the next run the four signs were different ones.

## 2. Which line is wrong?

These are the lines that count:

```c
char *name = strdup("Leonhard Maier, Hall 3");
add(&guests, name);              // stores the address in the list
free(name);
printf("1: %s\n", guests.name[0]);
```

Tomas has learned to free what he allocates. The author of `add` has decided to store the address. Each line makes sense alone, and together they are a use after free, as in Chapter 04.

The mistake lies in a question that no line answers: **who owns the block after `add`?** You wrote such answers into comments: "The caller owns it", "The table keeps its own copy". A C compiler does not read comments. The sanitizer notices the bug, but only if a test runs exactly these lines.

What if the answer were a part of the language, so that the compiler had to check it?

## 3. A compiler that asks for the owner

Rust is a language without garbage collector, like C. Its compiler makes machine code, like `gcc`. But it checks three rules:

1. Each value has exactly one **owner**. This is a variable, or a place inside another value, such as an element of a list.
2. When the owner disappears, usually at the closing `}` of its block, the value is freed. In Rust this is called **drop**. You never write `free`.
3. If you give the value to another owner, that is a **move**. The old name can no longer be used.

Before you see it, a few words of the language:

| In C | In Rust |
| --- | --- |
| `const int limit = 3;` | `let limit = 3;` The compiler finds the type. |
| `int size = 0;` | `let mut size = 0;` Only `mut` allows a change. |
| `int twice(int x) { return 2 * x; }` | `fn twice(x: i32) -> i32 { 2 * x }` The last line without `;` is the answer. |
| `for (int i = 0; i < 3; i++)` | `for i in 0..3` |
| your growing array from Chapter 04 | `Vec<i32>`, and `list.push(7)` |
| your growing text | `String`, and `String::from("Mia")` |
| `printf("%d\n", size)` | `println!("{size}")` The type decides how it is printed. |

`i32` is an `int` with 32 bits, `u64` has 64 bits and no sign, and `u8` is a byte.

## 4. The same mistake again

Tomas translates his program and keeps the mistake. `drop(name)` is Rust's way to free something early:

```text
fn add(guests: &mut Vec<String>, name: String) {
    guests.push(name);
}

fn main() {
    let mut guests: Vec<String> = Vec::new();
    let name = String::from("Leonhard Maier, Hall 3");
    add(&mut guests, name);
    drop(name);
    println!("1: {}", guests[0]);
}
```

`&mut` in front of `guests` means "lend it, so that `add` can change it". Lesson 02 is about that. `name` has no such sign, so it is given away for good. The compiler answers:

```text
error[E0382]: use of moved value: `name`
 --> desk.rs:9:10
  |
7 |     let name = String::from("Leonhard Maier, Hall 3");
  |         ---- move occurs because `name` has type `String`, …
8 |     add(&mut guests, name);
  |                      ---- value moved here
9 |     drop(name);
  |          ^^^^ value used here after move
```

There is no program. Nobody has to run the wrong line first. Read such a message like a report of the sanitizer: line 9 is where it was noticed, and line 8 is the cause. Without line 9 the program prints `1: Leonhard Maier, Hall 3`. The list is the owner now, and at the last `}` the list frees its names and then itself.

![Two rows with three moments each. In C, name and the list both point to the block after add. After free the block is gone and both still point there. In Rust, only the list points to the block after the move, and at the closing brace the list and the block disappear together.](../figures/30-01-owners.svg "In C there are two arrows and no rule. In Rust there is one arrow at any time.")

**Numbers behave differently.** `let same = door;` with `door = 7` makes a copy, and both names stay good. A number owns no block, so nothing can be freed twice.

**If you need two texts**, say so: `name.clone()` makes a second block with the same bytes. It is your `strdup`, and you can see it in the code.

## 5. Trade-offs and misconceptions

- **"A move copies the text" is wrong.** A `String` is an address, a length and the room, together 24 bytes. Only these are moved. The text stays where it is.
- **"So there is a garbage collector" is wrong.** Nothing runs in the background. The compiler puts the `free` where the owner ends. The cost at run time is the cost of your own correct C program.
- **`.clone()` silences the compiler.** The message even suggests it. Sometimes this is right. Often it hides that you have not decided who should own the value.
- **Some shapes become hard.** In the linked list of Chapter 05, a node can be reached from two sides. Which side owns it? In C you write it down in a minute. In Rust you need special types, or another structure.

**Limit.** The rules prevent use after free and double free. They do not promise that memory is returned early enough. If a list lives as long as the program and nobody removes anything, it grows without end, and the compiler is satisfied. The language's own reference lists leaks among the things it does **not** prevent.

## 6. Knowledge Check

1. Chapter 04 had three bugs: use after free, double free, and a leak because a function returned early. For each one, name the rule from section 3 that stops it, and say how.
2. A loop shall print three equal cards. Its body, run three times, is `guests.push(name);`, and `name` was made before the loop. What does the compiler object to, although the word `name` stands in only one line? Which small change makes it right?
3. A function `fn show(name: String)` prints a name and does nothing else. After the call `show(name)`, where has the text gone, and at which moment?

## 7. Micro-exercise

Install the compiler once, with `sudo apt install rustc`. It downloads about 75 MB. Type the program from section 4 into `~/play/desk.rs`, build it with `rustc --edition 2024 desk.rs` and start `./desk`. Then predict and try three versions: with `drop(name)`; with `drop(name)` and `name.clone()` in the call; with `drop(guests)` in place of `drop(name)`. A good answer has a prediction for each version, the number of the error or the output, and one sentence that says who owned which block.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will show you a function of your own C table from Chapter 05 and ask what its first line would look like in Rust. If you wrote "Rust frees it because it is no longer used", correct it: the owner ends, and that is a place in the text, not a moment that somebody finds out at run time.
