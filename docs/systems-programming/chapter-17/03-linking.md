---
sidebar_label: "03 · Linking"
mdx:
  format: md
---

# Lesson 03 — The same words in another order

> **Chapter 17** · **Phase 1** · **Estimated time**: 20 min

## 1. It is in there, I can see it

Tomas has put his tax function into a library, `libshop.a`, so that all programs can use it. The build fails (the path of `ld` is shortened here):

```text
$ gcc -L. -lshop price.o -o p
ld: price.o: in function `main':
price.c:(.text+0xe): undefined reference to `with_tax'
$ nm libshop.a

tax.o:
0000000000000000 T with_tax
```

The function is in the library, `nm` proves it. Ines moves one word to the end of the line. `gcc -L. price.o -lshop -o p` works.

## 2. What does the linker have to do?

`price.o` was made alone. The compiler saw only the declaration of `with_tax`, so it could not know the address. It left a hole:

```text
d:   e8 00 00 00 00    call   ????
```

`e8` means "call", and the four bytes behind it should say how far to jump. They are 0. In addition, `price.o` carries a note, visible with `readelf -r price.o`: "at offset 0xe, fill in the way to `with_tax`". Such a note is a **relocation**.

So the linker has two jobs. **Find**: for each undefined name, one definition. **Place and fill**: decide where each piece of code lies, then fill all the holes.

## 3. Finding, from left to right

The linker reads your command line once, from left to right. It keeps a list of names that are wanted and not yet found.

- **An object file** (`.o`) is always taken, completely. Its definitions go in, and its undefined names go on the list.
- **A static library** (`.a`) is an archive of object files, close to the `tar` of Chapter 09. The linker takes a member only if it defines a name that is on the list **at this moment**. The others are left out. Then it goes on and does not come back.

`-lshop` means "the library `libshop`", and `-L.` means "look for it in this folder too". The rule for you is short: **who needs something stands before whoever has it.**

![Two runs. In the first, the library comes first, the list of wanted names is empty, and nothing is taken. Then price.o wants with_tax and nobody is left. In the second, price.o comes first and the library fills the gap.](../figures/17-03-order.svg "Look at the list of wanted names at the moment when the library is read.")

The library of the C language is added at the very end by `gcc` itself. Its static version has 2,233 object files, **measured** here with `ar t`. A small program takes only the few it needs.

**Three rules about names:**

1. No definition of a wanted name: `undefined reference`.
2. Two global definitions of one name in object files: `multiple definition`, and no program.
3. A `static` function or variable is local. Two files can each have their own `static int helper(int)`, and neither the linker nor the other file cares.

## 4. Filling the hole

The linker puts `main` at 0x1129 and `with_tax` directly behind it, at 0x1140. The hole in `main` is now filled:

```text
1136:   e8 05 00 00 00    call   1140 <with_tax>
113b:   48 83 c4 08       add    rsp,0x8
```

The 5 is not an address but a **distance**, counted from the next instruction: 0x113b + 5 = 0x1140. That looks complicated and has a great advantage. If the whole program is moved by a million bytes, the distance is still 5.

Compare the two object files with the finished program:

```text
price.o:  0000000000000000 T main          price:  0000000000001129 T main
                         U with_tax                0000000000001140 T with_tax
tax.o:    0000000000000000 T with_tax
```

In an object file, each address counts from the start of its section, so both begin at 0. Only the linker gives them places next to each other.

## 5. Trade-offs and misconceptions

A program with everything inside is **statically linked**. Built with `gcc -static`, our `price` has 816,816 bytes instead of 15,832, **measured result**. In return it needs nothing on the target computer, no library and no particular version. For the tools on `door-07` that is worth a lot. The other side: if a bug is found in the library, every program that contains it must be linked again.

- **"The header is there, so the function is there" is wrong.** The header is a promise for the compiler. The library is the delivery.
- **The linker checks names, not types.** If `price.c` believes that `with_tax` takes a `double`, and `tax.c` takes an `int`, both files are translated and linked without a word. The result is nonsense. That is why the same header belongs in both files: then the compiler can compare.
- **Your own function can replace one of the library.** If you write a global `read` or `index` of your own, the linker finds yours first, and other parts of the program may suddenly call it.
- **Two libraries that need each other** are a circle. With `ld`, naming the first one again at the end is a usual way out.

**Limit.** These are the rules of the GNU linker for static libraries. Other linkers remember what they have seen, and then the order matters less. A build that works for you with one of them can fail for somebody else.

## 6. Knowledge Check

1. `a.o` wants `f`. `liba.a` has `f`, and its member wants `g`. `libb.a` has `g`. Which of these work: `a.o -la -lb`, `a.o -lb -la`, `-la a.o -lb`? Write the list of wanted names after each word.
2. Tomas writes a `static int count` in `one.c` and another in `two.c`, and adds to both. The program prints 3, he expected 7. No tool complained. Explain it with rule 3, and give the smallest repair.
3. An instruction `e8 f0 ff ff ff` stands at 0x2000 and has 5 bytes. Where does it jump? Remember negative numbers from Chapter 02.

## 7. Micro-exercise

Build three small files: `main.c` calls `price_of(1)`, `a.c` defines it, and `b.c` defines it differently. Try, with a prediction for each: linking `main.o a.o b.o`; putting `a.o` and `b.o` into one library with `ar rcs libp.a a.o b.o` and linking `main.o` with it; the same with `b.o` first in the library. Delete `libp.a` before you build it again, because `ar` keeps the old order of a library that exists. A good answer shows three results, says which function was called, and explains why the second case gives no error although two definitions exist.

## 8. Feedback and correction

Send your results and answers with `READY`. The instructor will give you a build line with four words and an error, and ask for the state of the list at each word. If you repaired such an error by trying different orders, now explain why the working one works.
