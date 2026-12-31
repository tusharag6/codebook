---
sidebar_label: "02 · Arrays"
mdx:
  format: md
---

# Lesson 02 — A week with two days

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. The average nobody believes

Each Sunday, `door-07` reports how often it was opened per day. This week: 40, 44, 180, 172, 169, 91 and 12. The report says "average 42.0". The building manager wants to close the reception, because hardly anybody comes. The numbers in the list are right, and the function adds and divides correctly. It just looked at Monday and Tuesday only.

## 2. Why did the function lose five days?

An **array** is several values of one type, directly next to each other. The first has the number 0. With seven `int` values of 4 bytes each, the array takes 28 bytes. So in `main` you can calculate the number of days: `sizeof opened / sizeof opened[0]` is 28 / 4 = 7.

Tomas put the same line into the function:

```c
double average(int days[])
{
    int count = sizeof days / sizeof days[0];
    int sum = 0;
    for (int i = 0; i < count; i++)
        sum += days[i];
    return (double)sum / count;
}
```

There, `count` is 2. The compiler says why:

```text
warning: ‘sizeof’ on array function parameter ‘days’ will return size of ‘int *’
```

`days` looks like an array, but it is a pointer. A pointer has 8 bytes, and 8 / 4 = 2.

## 3. An array turns into its first address

C does not copy an array when you pass it to a function. In almost every place where you use the name of an array, it turns into the address of its first element. So `average(opened)` sends the same thing as `average(&opened[0])`. In the head of a function, `int days[]` is only another way to write `int *days`.

The address says where the row begins. **Nothing says where it ends.** That is why C functions that work on an array nearly always take a second value, the length:

```c
double average(const int *days, int count);
```

**Counting with addresses.** If `p` points to an `int`, then `p + 1` is the address of the **next `int`**, not of the next byte. C multiplies by the size for you. And `days[i]` is defined as `*(days + i)`: start at the address, go `i` elements further, and take what lies there.

```text
day 0 at 0x7fffcbd8bdd0
day 1 at 0x7fffcbd8bdd4
day 2 at 0x7fffcbd8bdd8
```

![Seven boxes in a row with the values 40, 44, 180, 172, 169, 91 and 12. In main the name opened covers all 28 bytes. In average the pointer days holds only the address of the first box. An eighth place behind the row is marked as not yours.](../figures/03-02-array.svg "The array knows its size only where it was made. The function gets one address.")

You can also walk with the pointer itself. `p++` moves it to the next element. You will see both styles in real tools: `for (int i = 0; i < count; i++)`, and `for (const int *p = days; p < days + count; p++)`.

## 4. One step too far

Nothing stops you from going past the end. This function has a small mistake:

```c
int sum(const int *days, int count)
{
    int total = 0;
    for (int i = 0; i <= count; i++)
        total += days[i];
    return total;
}
```

The seven numbers add up to 708. The loop also reads `days[7]`, which does not exist. What did it print here? `708`, in every run. By chance there was a 0 behind the array. With the sanitizers it cannot hide:

```text
ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7673503f003c
READ of size 4 at 0x7673503f003c thread T0
    #0 0x56c4168f7370 in sum /home/you/play/past.c:7
    #1 0x56c4168f7637 in main /home/you/play/past.c:14
...
    [32, 60) 'opened' (line 13) <== Memory access at offset 60 overflows this variable
```

Learn to read this report now. You will see many. Take it in this order:

1. **What**: `stack-buffer-overflow` and `READ of size 4`. The program read 4 bytes outside a variable.
2. **Where**: the first line of the list that shows **your** file. Here `past.c`, line 7. The line below it says who called.
3. **Which variable**: `opened`, made in line 13. It occupies the places 32 to 59, and the program asked for 60.

## 5. Trade-offs and misconceptions

Passing only an address is fast. A million elements cost as much as one, because nothing is copied. The price is that a function can change the caller's array, and that you must carry the length yourself. Languages such as JavaScript store the length with the array and check each access. That costs a little time on each access and makes this kind of mistake visible at once.

- **"An array is a pointer" is not right.** An array is the row of boxes. A pointer is one box with an address. In `main`, `sizeof opened` is 28.
- **You may calculate the address just behind the last element,** and compare with it. You may not follow it.
- **Reading outside is not harmless.** You get the content of other variables. A famous leak, the Heartbleed bug, was exactly this: a server sent back more bytes than it had received. The reading list has the story.
- **"The program would have crashed" is wrong.** It crashes only if the address belongs to memory that your program does not have at all.

**Limit.** The sanitizer sees an access just outside a variable. If a wrong index lands inside **another** variable, it may see nothing.

## 6. Knowledge Check

1. `long t[5];` lies at address 1,000. At which address does `t[3]` begin? What is `sizeof t`? What is `*(t + 1)` in the other way of writing?
2. In a function with the parameter `char text[100]`, what does `sizeof text` give? Why is the 100 misleading?
3. The loop of section 4 printed the correct sum although it was wrong. Name two changes to the program that could make the wrong sum visible, without touching the function.

## 7. Micro-exercise

Write a function that gives back the **position** of the largest number in an array of `int`. Test it with the largest number at the beginning, in the middle and at the end, and with an array of one element. Then build it with the sanitizers and call it on purpose with a count that is one too large. A good answer shows the function, your four results, and the report with the three pieces of information from section 4 marked.

## 8. Feedback and correction

Send your function, the report and your answers with `READY`. The instructor will show you a report from another program and ask you for what, where and which variable. If your function calculates the length with `sizeof`, say what the compiler told you about it.
