---
sidebar_label: "02 · Borrowing"
mdx:
  format: md
---

# Lesson 02 — 817,965,784 decibels

> **Chapter 30** · **Phase 1** · **Estimated time**: 20 min

## 1. The fifth sensor

The machine hall in the north wing has noise sensors. A program prints the loudest one. With four sensors it is right. On Monday a fifth one is connected, a quiet one with 40 decibels:

```text
loudest of 4: 85
loudest of 5: 817965784
```

Tomas starts it once more and gets `-1511970088`. "The new sensor is broken," he says. Ines reads its value. It is 40, as it should be.

## 2. The address of something that moved

```c
int *loudest = &level[0];
...
level = realloc(level, room * sizeof level[0]);
...
printf("%d\n", *loudest);
```

The list had room for four. For the fifth value it moved, and `loudest` points to the place where it was. You know this from Chapter 04.

Ownership alone does not prevent it. `level` owns the block all the time, and `loudest` never wanted to free anything. It only wanted to **look**. So looking needs rules too.

## 3. Lend it, but not to everybody at once

In Rust you can use a value without owning it. That is called **borrowing**, and the address that you get is a **reference**. There are two kinds:

- `&level` is a **shared** reference. You may read through it, and there may be as many as you like.
- `&mut level` is an **exclusive** reference. You may change the value through it. As long as it is in use, there is no other reference, and the owner itself may not touch the value.

So at any moment there are either many readers or one writer, never both. A borrow lasts from the line where it is made to the line where it is used for the last time.

Now the compiler has a second question for each line: "Is somebody still looking at this?" Here is Tomas's program in Rust. `vec![…]` makes a `Vec` with these values:

```text
1  fn main() {
2      let mut level = vec![85, 40, 40, 40];
3      let loudest = &level[0];
4      level.push(40);
5      println!("loudest: {loudest}");
6  }
```

`push` may have to move the list, so it needs the exclusive reference:

```text
error[E0502]: cannot borrow `level` as mutable because it is also borrowed as immutable
3 |     let loudest = &level[0];
  |                    ----- immutable borrow occurs here
4 |     level.push(40);
  |     ^^^^^^^^^^^^^^ mutable borrow occurs here
5 |     println!("loudest: {loudest}");
  |                         ------- immutable borrow later used here
```

The compiler calls the shared kind "immutable" and the exclusive kind "mutable".

![The lines 3 to 5 of the program. The shared borrow of loudest lasts from line 3 to line 5. The exclusive borrow of push lies in line 4, inside of it. Beside it, a version in which line 3 copies the number: there is no borrow left when push comes.](../figures/30-02-borrows.svg "The error is an overlap. Each line alone would be fine.")

The repair is the one from Chapter 04: do not keep an address. `let loudest = level[0];` without the `&` copies the number, and nothing is borrowed any more. The position would do as well.

## 4. References must not live longer than the value

There is a third way to look at something that is gone. This function returns the first word of a line. It copies nothing. `&str` is a reference to some text, with its length:

```text
fn first_word(line: &str) -> &str
```

Its answer points into the line of the caller. In Chapter 03 a function returned the address of a dead variable. Here the function is right, and the caller makes the mistake:

```text
let word;
{
    let line = String::from("Leonhard Maier");
    word = first_word(&line);
}
println!("{word}");
```

```text
error[E0597]: `line` does not live long enough
 9 |         let line = String::from("Leonhard Maier");
   |             ---- binding `line` declared here
10 |         word = first_word(&line);
   |                           ^^^^^ borrowed value does not live long enough
11 |     }
   |     - `line` dropped here while still borrowed
12 |     println!("{word}");
   |                ---- borrow later used here
```

The compiler did not look into `first_word`. The first line of a function is enough: a reference goes in, a reference comes out, so the answer lives at most as long as `line`. The part of the program in which a reference is good is called its **lifetime**. If two references go in, the compiler cannot know which one comes out. Then you have to write it, with names such as `'a`. You do not need that in this Chapter. If you meet an error that asks for a "lifetime specifier", first ask yourself whether the function should not simply return an owned `String` or `Vec`.

**And the threads?** In Chapter 21 two threads added to the same number, and additions got lost. Each of them needs the exclusive reference at the same time. The rule of section 3 forbids that, so the program does not compile. One rule stops both.

## 5. Trade-offs and misconceptions

- **"References are checked while the program runs" is wrong.** All of this happens in the compiler. In the finished program a reference is an address, as in C.
- **The compiler also refuses correct programs.** With room for a thousand sensors, `push` would never move the list, and your C program would be right. The compiler sees only that `push` **could** move it, and forbids that. So the bug cannot hide in a test with four sensors, and you sometimes rewrite code that was right.
- **`mut` in a type is a message to the reader.** `fn add(guests: &mut Vec<String>, …)` says that your list may change, and `fn print(guests: &Vec<String>)` says that it does not.

**Limit.** The rule holds for references. If you store the position `0` in place of an address, and somebody then sorts the list, your position is still allowed and shows another sensor. The program is safe and wrong.

## 6. Knowledge Check

1. For each pair, say whether both may be in use at the same time: two shared references to one list; one shared and one exclusive; two exclusive ones to **different** lists. Give a reason for each.
2. In the program of section 3, Tomas moves line 5 in front of line 4. Does it compile now? Use the sentence about how long a borrow lasts.
3. A tool reads a file line by line into **one** buffer that is cleared before each line. It wants to keep the longest line and remembers a reference to it. What would go wrong in C, and which two uses of the buffer collide in Rust? What should the tool keep in place of the reference?

## 7. Micro-exercise

Take this function, which has nothing to do with memory at first sight: `fn remove_quiet(level: &mut Vec<i32>)`. It shall remove every value below 50. Write a first version that goes through the list with `for value in level.iter()` and calls `level.remove(…)` inside the loop. Predict what the compiler says, and in which line. Then ask yourself what this loop would do in C with the values 40, 40, 85: write down the position and the list after each round. Repair it in any way you like, for example with a second list or with `level.retain(|value| *value >= 50)`. A good answer has the two borrows with their first and last line, the trace of the C version with the value that it forgets, and a version that works.

## 8. Feedback and correction

Send your trace and answers with `READY`. The instructor will change one `&` into `&mut` in a program of six lines and ask which line is refused now. If you explained the error in section 3 with "the list has moved", correct it: the compiler refuses because it **may** move while somebody looks.
