---
sidebar_label: "01 · Structs"
mdx:
  format: md
---

# Lesson 01 — Fourteen bytes that are twenty-four

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. The cards that did not fit

`door-07` stores each access card as a record: one byte for the kind, four for the number, one for "open or not", and eight for the time. Tomas adds: 14 bytes. With 64 KB of memory for cards, there is room for 4,681 of them. At card number 2,731 the memory is full. The colleague who reads the file on another computer has trouble too: after the first record, everything is shifted, and between the fields there are bytes that nobody wrote.

## 2. Is a struct not simply the sum of its fields?

You used a `struct` in Chapter 04 to keep three values together. In memory it is one piece, with the fields in the order in which you declared them. This much is guaranteed. But C allows **gaps** between them, and the compiler uses that:

```c
struct card {
    char kind;
    int32_t number;
    char open;
    int64_t since;
};
```

`sizeof(struct card)` is 24 here, not 14. Ten bytes are gaps. They are called **padding**.

## 3. Why does the compiler leave gaps?

Processors read 4 or 8 bytes at once. That works best if the address is a multiple of the size. An `int32_t` should lie at an address that can be divided by 4, an `int64_t` at one that can be divided by 8. This wish is called **alignment**. Some processors need it, others only prefer it.

So the compiler places each field at the next address that suits it:

```text
kind    at 0
        gap of 3
number  at 4 to 7
open    at 8
        gap of 7
since   at 16 to 23
```

You can ask for each position with `offsetof(struct card, number)` from `<stddef.h>`.

At the end there can be a gap too. In an array the next record follows directly, and it must be aligned as well. So the size of a `struct` is always a multiple of its most demanding field, here 8.

**The order decides.** Put the large fields first:

```c
struct card { int64_t since; int32_t number; char kind; char open; };
```

Now `sizeof` is 16: 8 + 4 + 1 + 1, and a gap of 2 at the end. The same content needs a third less memory. C may not change the order for you, because it is guaranteed.

![Two rows of 24 boxes, one per byte. Above, kind takes one box and is followed by three empty ones, number takes four, open one with seven empty ones after it, since eight. Below, in the new order, since, number, kind and open lie together, with two empty boxes at the end of 16.](../figures/05-01-padding.svg "The same four fields. Only the order is different.")

## 4. What lies in the gaps?

We filled the memory of a card with the byte `ee` first, then set all four fields, and wrote the record into a file with `fwrite`:

```text
00000000: 56ee eeee 4111 0000 01ee eeee eeee eeee  V...A...........
00000010: 00f1 5365 0000 0000                      ..Se....
```

You can find the fields: `56` is the letter V, and `4111 0000` is 4,417 in little-endian. In between, the old `ee` are still there. The gaps contain whatever lay in memory before. In a real program that could be a part of a password.

This is the second reason, announced in Chapter 02, for not writing memory straight into a file. The first was the byte order. The second is that the gaps depend on the compiler and the system, and they give away old data. Write each field by itself, with a stated size and order, as in your format for the thermometers.

## 5. Trade-offs and misconceptions

With ten cards, nobody cares about gaps. Sort the fields for a reader then: what belongs together stands together. With ten million records the order is worth 80 MB, and in a file or a network message a fixed layout is a must.

- **"`==` compares two structs" is wrong.** It does not compile. And comparing the memory with `memcmp` can say "different" for equal cards, because the gaps differ. Compare field by field.
- **Assigning copies everything.** `struct card b = a;` copies every field. If a field is a pointer, only the address is copied. Then two structs point to one block, and you know the question that follows: who owns it?
- **You can switch the gaps off, but should not lightly.** There are compiler options for "packed" structs. Access may be slower, and the address of such a field can surprise other code.
- **`sizeof` is always right.** So write `malloc(n * sizeof cards[0])`, and never a number that you added up yourself.

**Limit.** The numbers here are for a 64-bit Linux system. On a small 32-bit device, a pointer has 4 bytes, and many a gap disappears.

## 6. Knowledge Check

1. Draw `struct seat { char row; int64_t guest; char paid; int32_t price; };` byte by byte. What is its size? Which order would make it smallest, and how small?
2. Why does a gap at the **end** of a struct make sense? What would happen in an array without it?
3. A colleague sends a struct over the network with one call and says: "Both computers have the same processor." Which problem is solved by that, and which two are not?

## 7. Micro-exercise

Write down a struct for a visitor: a one-byte flag, the number of the door as `short`, the time in 8 bytes, an address of the name, and a number of minutes as `int`. Predict every position and the size, first in this order and then in your best order. Check it with `offsetof` and `sizeof`. A good answer shows both drawings with the gaps marked, and says how many megabytes the better order saves for five million visitors.

## 8. Feedback and correction

Send your drawings and answers with `READY`. The instructor will add one more field and ask whether the size grows. If a field in your drawing lies at a position that cannot be divided by its size, move it to the next one that can.
