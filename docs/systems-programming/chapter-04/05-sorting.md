---
sidebar_label: "05 · Sorting"
mdx:
  format: md
---

# Lesson 05 — Two billion is less than minus nine hundred million

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. The alarm at the end of the list

`web-03` collects alarms, each with a level, and shows the lowest first. For years the order was right. Then a new device sends the levels 2,000,000,000 and −900,000,000, and the list reads: 5, 12, 2000000000, −900000000. The sorting function comes from the C library, and generations of programs have used it. The mistake is in one line that Tomas wrote, and it looks like clever arithmetic.

## 2. How can one function sort anything?

`qsort` from `<stdlib.h>` sorts arrays of numbers, names or whole records. But how can it know that Ida comes before Mia? It cannot. It only knows how to move elements. For every question of the kind "which of these two comes first?" it calls **a function of yours**.

So you must hand over a function as if it were a value. In JavaScript you do that daily: `list.sort((a, b) => a - b)`. In C it works as well. A function also lies somewhere in memory, so it has an address. The name of a function without brackets is this address.

## 3. The comparator

```c
qsort(level, count, sizeof level[0], by_level);
```

The four values are: where the array begins, how many elements it has, how large one element is, and the function that compares. That function is called a **comparator**. It has to look like this:

```c
int by_level(const void *left, const void *right)
```

It returns a negative number if the left one comes first, a positive one if the right one comes first, and 0 if the order does not matter. You know this rule from `strcmp`.

`void *` means "an address, and I do not say of what". `qsort` cannot know your type. So your function must first say what lies there, and then go to it:

```c
const int *a = left, *b = right;
```

**The most common trap.** The comparator does not receive the elements. It receives the **addresses of the elements**. For an array of `int` that is `int *`. For an array of names, each element is itself a `char *`. So the comparator receives the address of a place in which a `char *` lies, a pointer to a pointer: `char **`. You must follow it once to get to the name.

![At the top an array with four pointers to the names Tomas, Mia, Leonhard and Ida, which lie elsewhere. The comparator receives left and right, which point to two places in the array, not to the names. One step leads to the array, a second one to the letters.](../figures/04-05-compare.svg "Two steps to the letters. Whoever takes only one compares addresses.")

If your comparator says `return strcmp(left, right);`, it takes only one step. `strcmp` then reads the bytes of the addresses as if they were letters. We tried it: the list Tomas, Mia, Leonhard, Ida came back unsorted, without a warning and without an error message.

## 4. The clever subtraction

Here is Tomas's comparator:

```c
int by_level(const void *left, const void *right)
{
    const int *a = left, *b = right;
    return *a - *b;
}
```

If `a` is smaller, the difference is negative. That is right for 5 and 12. For 2,000,000,000 and −900,000,000 the difference is 2,900,000,000. You know from Chapter 02 that an `int` ends at 2,147,483,647. This is an overflow. Here the result happened to be negative, and `qsort` heard "two billion comes first". The sanitizer sees it:

```text
alarms.c:7:15: runtime error: signed integer overflow: 2000000000 - -900000000 cannot be represented in type 'int'
```

Compare instead of calculating:

```c
if (*a < *b)
    return -1;
return *a > *b;
```

A comparison gives 1 for true and 0 for false. So the last line returns 1 for "greater" and 0 for "equal". This cannot overflow.

## 5. Trade-offs and misconceptions

`qsort` can sort everything, and it pays with a function call for each comparison. For 100,000 random numbers we counted about 1.5 million comparisons. That is hardly noticeable. For numbers in very large amounts, special functions are faster.

- **A comparator must not contradict itself.** If a comes before b, and b before c, then a must come before c. An overflow breaks this rule. For contradictory answers C guarantees nothing at all. In some versions of the library, `qsort` even wrote outside the array then. The reading list has the report.
- **Equal elements can change places.** `qsort` does not promise to keep their order. If the order matters, compare something else as well, until nothing is equal any more.
- **To turn the order round, swap the two values** in the comparison. Putting a minus in front of the result is almost right, but the smallest `int` has no positive partner, and `strcmp` may return any number.
- **`qsort` moves the elements, not the texts.** For names, only the addresses change places. That is fast, and the owner of the names stays the same.

**Limit.** `strcmp` compares bytes. So `Zoe` comes before `ada`, and `é` comes after `z`. The order that a dictionary wants depends on the language and needs other tools.

## 6. Knowledge Check

1. A comparator for `double` values is written as `return *a - *b;`. The result is an `int`. What happens for 1.2 and 1.9? Write it correctly.
2. You sort an array of `struct` values with 24 bytes each. What is the third value for `qsort`, and what do `left` and `right` point to?
3. Points are sorted, highest first, and two people have the same points. In the test the order was by name, on the server it is not. Did `qsort` break a promise? What do you change?

## 7. Micro-exercise

Sort the array `{2000000000, -900000000, 5, 12}` with Tomas's comparator and with your own, and compare the outputs. Then print one line for each call of your comparator, with both numbers. Count the calls for 4, 100 and 10,000 random numbers from `rand()`. A good answer shows both sorted lists, the three counts, and a sentence about how the count grows: more slowly than the square, but faster than the number of elements.

## 8. Feedback and correction

Send your comparator, the counts and your answers with `READY`. The instructor will give you a type and ask for the first line of its comparator. If you are unsure how many stars it needs, draw one place of the array and the arrow that `qsort` hands you.
