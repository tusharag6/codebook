---
sidebar_label: "05 · Make and tests"
mdx:
  format: md
---

# Lesson 05 — One word to build and check

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. The fix that was never shipped

Friday, 17:40. A tool prints a wrong date. Tomas finds the line, repairs it, tests it, and copies the program to twelve servers. On Monday the date is still wrong on all twelve. The repair is in `date.c`. The program that was copied is from Thursday. Tomas had tested one build and copied another, and nobody noticed because the two files look the same.

## 2. Why does nobody type `gcc` by hand for long?

The command has become long: warnings, sanitizers, the source, the name of the result. You type it 50 times a day and forget an option once. With several source files it gets worse, because you must remember which ones changed.

The computer can answer that question. Every file carries the time of its last change. If the source is newer than the program, the program is old.

## 3. Rules for a tool called make

`make` reads a file called `Makefile` in the current folder. The file is a list of rules:

```text
hello: hello.c
	gcc -Wall -Wextra hello.c -o hello
```

- `hello` is the **target**, the file you want.
- `hello.c` is what it is made **from**. Several names may stand here.
- The second line is the command that makes it. It **must** start with a Tab character, not with spaces.

```text
$ make hello
gcc -Wall -Wextra hello.c -o hello
$ make hello
make: 'hello' is up to date.
```

The second time `make` did nothing. It compared two times: `hello` is newer than `hello.c`, so there is nothing to do. Change `hello.c`, and the next `make` compiles again. `make` with no name builds the first target in the file.

If you use spaces instead of the Tab, `make` stops with `*** missing separator`. It mentions the Tab only if you typed at least eight spaces.

![A time line. hello.c was saved at 10:02 and hello was built at 10:03, so make does nothing at 10:05. At 10:07 hello.c is saved again. At 10:08 make compares the two times, sees that the source is newer and compiles.](../figures/01-05-make.svg "make does not look inside the files. It compares two times.")

Each Chapter of this Track has a `Makefile`. The programs go into a folder called `build/`. You need three commands:

```text
make                  build every program of this Chapter
make test T=echo      build and test one Task
make clean            delete the folder build/
```

## 4. Read a failed test

A **test** starts your program with certain words, and compares what came out with what should come out. Here is a real report for a small tool, `greet`, that has a mistake:

```text
greet
 one name
  ok    greets the name
  FAIL  prints one line only
        Output line 2: expected no more output · received "\n" (tests/greet.test.c:10)
 1 passed, 1 failed
```

Read it in this order:

1. **The name** says which behaviour is missing: "prints one line only".
2. **Expected and received.** `\n` stands for "end of line". The first line was right. Then came a second, empty line that nobody wanted.
3. **The place**, `tests/greet.test.c:10`, is where the test is written, not where your mistake is. Open it to see which words the test used.

Now repeat it by hand: run `build/greet` with the same words, and look. `| xxd` shows line ends and spaces that you cannot see on the screen.

A program with a forbidden memory access gives a different report. It says `Memory error` or `Undefined behaviour at`, followed by the place in **your** file.

## 5. Trade-offs and misconceptions

`make` is old, fast and installed almost everywhere. Its weakness is that it believes your list. If a program also depends on a file you did not name in the rule, `make` will not notice changes there. Chapter 05 comes back to this. Newer tools work out the list themselves, but need more setup.

- **"`make` compiled, so my program is right" is wrong.** It says that `gcc` was satisfied.
- **Do not change the test to make it pass.** The test is the description of the task. If you think it is wrong, show it to your instructor.
- **A green test covers its own case only.** Three tests with short names say nothing about a name of 5,000 characters.
- **Repair one failure at a time.** Start with the first, because later ones are often a consequence of it.

**Limit.** `make` trusts the clock. If a file arrives with a time in the future, for example from another computer, it can rebuild for ever or not at all. `make clean` and a new build remove the doubt. Do that before you ship.

## 6. Knowledge Check

1. `tool` depends on `a.c` and `b.c`. The times are: `a.c` 09:00, `b.c` 09:20, `tool` 09:10. What does `make tool` do, and why? What does it do if you call it once more?
2. A test fails with `expected "a b\n" · received "a b \n"`. Describe the difference in words, and guess what the loop in the program does.
3. Tomas adds a rule that builds and copies to all servers in one step. Which mistake from section 1 does this prevent? Name one new risk it brings.

## 7. Micro-exercise

Write a `Makefile` with two rules for programs you made in earlier Lessons. Build both, change one source, and build again. Then provoke `missing separator`, and repair it. Last, use `touch` on a source file. For a file that exists, it sets the time of the last change to now and leaves the content alone. A good answer shows the output of every `make`, and predicts what the last one does before you run it.

## 8. Feedback and correction

Send your `Makefile`, the outputs and your answers with `READY`. The instructor will give you three file times and ask what `make` does. If you thought that `make` compares the content of the files, look again at your result with `touch`.
