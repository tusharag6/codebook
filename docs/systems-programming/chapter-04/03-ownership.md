---
sidebar_label: "03 · Ownership"
mdx:
  format: md
---

# Lesson 03 — Who frees this?

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. Three repairs in one night

For three weeks the greeting display runs well. Then it becomes slow and stops, always after about three weeks. Tomas finds the reason: for each visitor, the program copies the name into a new block and never frees it. Tomas adds `free(name)`. Now the display says "welcome PIN 4417" to Leonhard. Tomas moves the line, and to be sure adds a second one at the end. Now the program ends with `free(): double free detected in tcache 2`. Every one of these repairs seemed reasonable.

## 2. Why is one `free` so hard?

`malloc` is easy: you call it when you need something. `free` has to happen exactly once, after the last use, on every path through the program. If it is missing, too early or too often, there are three different bugs:

| Bug | What happened | What you see |
| --- | --- | --- |
| **Leak** | A block was never freed, and nobody knows its address any more | Nothing at first. Memory use grows. |
| **Use after free** | A block was freed, and somebody still reads or writes it | Wrong values, sometimes a crash, often somewhere else |
| **Double free** | The same block was freed twice | The library notices and stops the program, or it does not notice |

The compiler cannot see in general which `free` belongs to which `malloc`. The rule must come from you.

## 3. Every block has one owner

An **owner** is the part of the program that has the duty to free a block. The word is not part of C. It is an agreement between people, written down in names and comments. Three sentences are enough:

1. Every block has **exactly one owner** at any time.
2. Others may use the block, but only while the owner still has it. They **borrow** it.
3. Ownership can be handed over. Then the old owner must not touch the block again.

You can write this into the comment above a function:

```c
// Returns a new text. The caller owns it and must free it.
char *copy_text(const char *text);

// Prints the greeting. It only borrows the name.
void greet(const char *name);

// Adds the name to the list. From now on the list owns it.
void add_guest(struct list *guests, char *name);
```

The `const` in the second line gives a hint too. Whoever receives a `const char *` should neither change nor free it.

When a function **stores** an address, the question becomes urgent. Does `add_guest` keep the address that it was given, or does it make its own copy? Both are possible. Making a copy costs memory, but afterwards everybody frees what they own, and nobody has to think about the others.

## 4. The three bugs, one after the other

This is the display after the first repair, shortened:

```c
char *name = malloc(16);
strcpy(name, "Leonhard");
char *shown = name;          // borrows the block

free(name);                  // too early
char *pin = malloc(16);
strcpy(pin, "PIN 4417");

printf("welcome %s\n", shown);
```

```text
welcome PIN 4417
```

Why the PIN of all things? `free` does not erase anything. It only puts the block back among the free ones. The next `malloc` of the same size took it, because it was at hand. Now `pin` and `shown` are the same address. You know this picture from Chapter 03, where two calls used the same frame.

![Four moments of one block. First name and shown point to it, and it holds Leonhard. After free it is marked as free, and shown still points to it. After the next malloc the block belongs to pin and holds PIN 4417, and shown points to it as well. In the last picture shown is printed.](../figures/04-03-owner.svg "shown never changed. The block changed its owner twice.")

**How fast does a leak hurt?** Suppose that each visitor costs a block of 1,000 bytes with a photo, and there are 9,000 visitors per day. That is 9 MB per day, and about 190 MB after three weeks. That is a **theoretical estimate**. For a box with 256 MB of memory, it fits the story. Nobody notices it in a test of ten minutes.

## 5. Trade-offs and misconceptions

The simplest program frees nothing. For a tool that runs for a tenth of a second that can even be right, because the kernel takes everything back at the end. Some compilers work like that on purpose. In this Track, your tools free what they allocate anyway. You want to practise the habit, and a report full of harmless leaks would hide a real one.

- **"Set the pointer to `NULL` after `free`" helps, but only a little.** `free(NULL)` does nothing, so a second `free` through the **same** variable becomes harmless. Copies of the address, such as `shown`, stay dangerous.
- **"Free it where it was allocated" is not a rule.** Often it is right. But a function that returns a new block cannot free it. What counts is who owns it.
- **A block inside a block needs its own `free`.** If a list holds addresses of names, free the names first and then the list. The other way round, you have lost the way to the names.
- **Leaving early is where leaks are born.** Look at each `return` in the middle of a function and ask which blocks are owned at that point.

**Limit.** The library's message about a double free is luck. It recognises only simple cases. Writing into freed memory can damage the library's own notes and cause a crash in a completely different place.

## 6. Knowledge Check

1. Which of the three bugs is it? (a) A block is freed inside a loop that runs once more. (b) `name = copy_text(name);` (c) A function returns early because a file is missing. For (b), say which block is concerned.
2. A list grows with `realloc`, and another part of the program holds an address into it. Who owns the block, who borrows, and which rule is broken?
3. A colleague suggests: "Then we never call `free` in the display and restart it every night." When is this a good answer? Name one situation in which it is not.

## 7. Micro-exercise

Write down what happens to every block in this function. `strcat` appends a text to another one: `char *join(const char *a, const char *b) { char *x = copy_text(a); char *y = copy_text(b); if (strlen(x) + strlen(y) > 100) return NULL; char *r = malloc(strlen(x) + strlen(y) + 1); strcpy(r, x); strcat(r, y); free(x); return r; }`. Make a table with one row per block: who owns it, and where it is freed on each of the two paths. Then repair the function, and call it on both paths with the sanitizers. A good answer also says whether `x` and `y` were needed at all.

## 8. Feedback and correction

Send your table, the repaired function and your answers with `READY`. The instructor will add a new `return` to your function and ask what leaks. If a block in your table has two owners, or none, decide which one it is before you change any code.
