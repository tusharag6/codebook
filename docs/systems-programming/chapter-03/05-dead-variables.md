---
sidebar_label: "05 · Dead variables"
mdx:
  format: md
---

# Lesson 05 — Two rooms, one temperature

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. The cold room is at 21 degrees

`door-07` guards two cold rooms and one server room. The control panel shows the warmest sensor of each. For the cold rooms in the north it says 21 °C. Somebody drives there at night and finds 9 °C, as it should be. The panel shows 21 for the server room as well, and there it is correct. When the panel shows only one room, every number is right.

## 2. Why does the second room change the first?

```c
int *warmest(const int *room, int count)
{
    int best = room[0];
    for (int i = 1; i < count; i++)
        if (room[i] > best)
            best = room[i];
    int *result = &best;
    return result;
}
```

`main` calls it for both rooms, and then follows both pointers:

```c
int north[3] = {4, 9, 6}, south[3] = {21, 18, 20};
int *a = warmest(north, 3);
int *b = warmest(south, 3);
int first = *a, second = *b;
printf("north %d, south %d\n", first, second);
```

```text
north 21, south 21
```

The comparison is right. The function returns the address of `best`. You know from Lesson 04 where `best` lives: in the frame of this call. And the frame is given up when the function returns.

## 3. Every variable has a lifetime

The **lifetime** of a variable is the time during which its place is really its own.

- A normal variable in a function lives until the block ends in which it was made. A block is the part between `{` and `}`.
- A variable outside all functions lives as long as the program. It is called **global**. So does a variable inside a function if you write `static` in front of it.

An address does not know anything about this. It is a number, and it stays the same number when the variable is dead. A pointer to a dead variable is called a **dangling pointer**. Following it is undefined behaviour.

Here is the story of `a`, step by step:

1. `warmest(north, 3)` gets a frame. At some address in it lies `best`, with the value 9. The function returns this address.
2. The frame is given up. Nobody erases it. For the moment, a 9 still lies there.
3. `warmest(south, 3)` gets a frame of the same size **at the same place**. Its `best` lies at the same address and becomes 21.
4. `a` and `b` are the same number. Both lead to the 21.

![Three moments. During the first call, best holds 9 and a will point to it. Between the calls the frame is marked as given up, a still points to it. After the second call the same place holds 21 from the new best, and both a and b point to it.](../figures/03-05-dangling.svg "The pointer did not move. The place got a new owner.")

This also explains why the panel is right with one room only. The old value had not been overwritten yet. Such a program passes a simple test.

## 4. Who can see the mistake?

The compiler sees this one, if you ask with `-Wall`:

```text
warm.c:10:12: warning: function returns address of local variable [-Wreturn-local-addr]
```

With `-O2` the same program printed `north 0, south 0`. That is as correct as before, because there is no correct result. The sanitizer stops at the first use:

```text
ERROR: AddressSanitizer: stack-use-after-return on address 0x7a71b9af0020
READ of size 4 at 0x7a71b9af0020 thread T0
    #0 0x5a7fc6a6d90a in main /home/you/play/warm.c:18
```

Read it in the order of Lesson 02: what, where, which variable. The report names line 18, where the pointer is followed. The mistake itself is in line 10. For lifetime bugs these two places are nearly always different.

**Three ways to do it right:**

| Way | Example | Good when |
| --- | --- | --- |
| Return the value | `int warmest(...)` with `return best;` | The result is one small thing |
| Return a pointer into memory of the caller | `return &room[i];` | The result is part of the input |
| The caller brings the memory | `void label(int door, char *text, size_t size)` | The result is a text or an array |

`return best;` is safe, because the value is copied before the frame is given up. In the second way the array belongs to `main`, and it lives long enough. The third way is what `snprintf` and `fgets` do. Now you know why they want an array and its size.

## 5. Trade-offs and misconceptions

There is a fourth way: `static int best;`. It lives for ever, so its address stays good. But there is only one of it. The second call overwrites it, and the panel shows 21 twice again, this time without any undefined behaviour and without any warning. Some old functions of the C library work like this. Their manual pages warn that the next call may overwrite the result.

- **"The variable is deleted, so I would get an error" is wrong.** Nothing is deleted. The place is only free for others.
- **"It works when I add a `printf`" is a typical sign.** Another call uses the same place, and the picture changes. Suspect a lifetime or a variable without a value.
- **Strings hide the problem.** Returning a local `char text[16]` is the same mistake as returning `&best`, because the name turns into an address.

**Limit.** The compiler warns about simple cases. If the address travels through a second function or lies inside a larger thing, it often says nothing.

## 6. Knowledge Check

1. Which of these functions return a usable pointer? `int *f(int *x) { return x; }` · `char *g(void) { return "open"; }` · `char *h(void) { char t[] = "open"; return t; }`. Give the lifetime for each.
2. `int *p; { int x = 5; p = &x; } printf("%d", *p);` prints 5 on your computer. A colleague calls that proof. What do you say?
3. Why would the panel be wrong with `static int best;`, although the pointer is never dangling?

## 7. Micro-exercise

Write `void label(int door, char *text, size_t size)` that writes `door-07` for 7 into memory of the caller. Call it twice, keep both results and print them afterwards. Then write a second version that returns the address of its own local array, and build it three ways: without options, with `-Wall`, and with the sanitizers. A good answer shows all outputs, and a drawing of the frames at the moment when the broken result is printed.

## 8. Feedback and correction

Send your drawing, the outputs and your answers with `READY`. The instructor will show you a function and ask for the last moment at which its result may be used. If a drawing has an arrow into a frame that no longer exists, mark that arrow red. It is the bug.
