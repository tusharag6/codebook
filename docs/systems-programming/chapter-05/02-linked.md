---
sidebar_label: "02 · Linked"
mdx:
  format: md
---

# Lesson 02 — Things that point to their neighbours

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. The display that points to nowhere

The control panel shows the most important visit of the day. It keeps the address of the record in the list. In the test with 40 visits this works. On a busy day the panel suddenly shows a door with the number 1,634,038,900. You have an idea why, from Chapter 04: the list was full, it doubled, and all records moved to another place. The panel still has the old address.

## 2. Can a record stay where it is while the list grows?

The buffer moves because everything lies in **one** block. So give each record a block of its own. Then nothing ever has to move. But how do you find the next record, if they are scattered over the heap?

Each record tells you. Besides its data it has a field with the address of the next one:

```c
struct visit {
    int door;
    struct visit *next;
};
```

The struct contains a pointer to its own type. That is allowed, because a pointer always has 8 bytes, whatever it points to. The last record has `next == NULL`. Such a chain is a **linked list**, and a record in it is called a **node**. You may know it from exercises in C++. Now you can see what it is made of.

## 3. Add, walk, take apart

To put a new visit in front, make a node, let it point to the old first one, and return it as the new first one:

```c
struct visit *put_first(struct visit *first, int door)
{
    struct visit *v = malloc(sizeof *v);
    if (v == NULL)
        exit(1);
    v->door = door;
    v->next = first;
    return v;
}
```

No other node is touched or moved. It takes the same time for 10 nodes and for 10 million. Walking means following the arrows until `NULL`. After adding the doors 7, 3 and 12, this printed:

```text
0x5e5441971050: door 12, next 0x5e5441971030
0x5e5441971030: door 3, next 0x5e5441971010
0x5e5441971010: door 7, next (nil)
```

`(nil)` is how `printf` shows `NULL`. Read the addresses: each `next` is the address of the line below. And `sizeof` of a node is 16, although the fields add up to 12. You know from Lesson 01 where the other four are.

**Taking apart** has a trap. Each node must be freed. But the way to the next node lies inside the node that you are about to free:

```c
while (first != NULL) {
    struct visit *gone = first;
    first = first->next;     // take the address out first
    free(gone);
}
```

If you write `free(first); first = first->next;`, you read a block after it was freed. The sanitizer says `heap-use-after-free`. Without it, the program often seems to work.

![Three nodes at scattered places in the heap, connected by arrows from 12 to 3 to 7 to NULL. A variable first points to 12. Below, the step of taking apart: gone marks the node 12, first has already moved on to 3, and only then is 12 freed.](../figures/05-02-list.svg "Read next before you free. Afterwards the arrow is no longer yours.")

## 4. What does the scattering cost?

A chain has no `list[500]`. To get to the 500th node you must take 499 steps. And each step is more expensive than it looks. A **measured result** for adding up 5 million numbers, built with `-O2`:

| Layout | Time |
| --- | ---: |
| Array | 1.5 ms |
| Linked list, nodes in the order of memory | 8 ms |
| Linked list, nodes in random order | 820 ms |

The number of additions is the same. But the processor fetches memory in pieces of 64 bytes, and it fetches in advance if you go straight on. In an array the next numbers are already there. In a scattered list each step waits for a new place. Chapter 20 measures this in detail.

## 5. Trade-offs and misconceptions

| | One growing block | Linked nodes |
| --- | --- | --- |
| Element number i | At once | Walk |
| Addresses stay valid | No | Yes |
| Insert in front | Move everything | Two assignments |
| Memory per element | Only the element | A pointer more, and the notes of `malloc` |
| Reading all | Fast | Slow if scattered |

As a rule, take the growing block. Take nodes if others keep addresses, or if you often remove or insert in the middle and already stand there.

- **"Inserting into a linked list is always fast" is half true.** The insertion is. Finding the place is not.
- **A pointer to a node keeps nothing alive.** If somebody else frees the node, you have a dangling pointer, exactly as before.
- **There is a mixture.** A growing block that contains the **addresses** of nodes: the block may move, the nodes do not, and you still have number i at once.

**Limit.** The three times come from one computer and a very simple loop. If your program does real work for each element, the difference shrinks.

## 6. Knowledge Check

1. Draw memory for `put_first(put_first(NULL, 1), 2)`. Which node points to which, and what does the call return?
2. You have a pointer to a node in the middle and want to remove the node **behind** it. Write the steps in order. Which step must not come last?
3. The panel from section 1 needs three things: the visit number i, addresses that stay valid, and quick adding at the end. Choose a layout and say what each part owns.

## 7. Micro-exercise

Write a function that puts a visit at the **end** of a list, and one that counts the nodes. Test both with an empty list. Then add 20,000 visits at the end, and measure with `time ./yourprogram`. Do the same with 40,000. A good answer shows the two times, explains with one sentence why the second is not twice the first, and names a small addition to your program that would repair it. Run it with the sanitizers once, so that the list is taken apart correctly.

## 8. Feedback and correction

Send your functions, the times and your answers with `READY`. The instructor will draw a list and take away one arrow, and ask which nodes are now lost. If your function for the end crashes with an empty list, ask what `first` is at that moment and who has to learn about the new one.
