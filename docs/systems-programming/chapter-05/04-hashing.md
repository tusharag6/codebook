---
sidebar_label: "04 · Hashing"
mdx:
  format: md
---

# Lesson 04 — A place you can calculate

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. The search that got slower with every line

Ines wants to know how often each address asked `web-03` for a page today. Tomas writes a list: for each line of the log, look whether the address is already there, and if so, count it. With a small log the answer comes at once. Today's log has 100,000 different addresses, and the tool runs for a very long time. "It compares every line with everything it has seen," says Ines. "That is like finding your coat by trying on every coat in the room."

## 2. Can you know the place without searching?

In an array, `list[4711]` is found at once, because the place is calculated from the number. If only an address such as `door-07` were a number!

Tomas's list needs about 100,000 × 100,000 / 2 comparisons, five billion. That is a **theoretical estimate**. Sorting first, as `sort | uniq -c` does, needs far fewer. But it must have read the whole input before it can say anything. We want a third way: turn the text into a number, and use the number as the place.

## 3. The coat check

At the theatre you do not search for your coat. You get a hook number. A **hash table** works like this:

1. A **hash function** calculates a number from the text, the **hash**. The same text always gives the same number. It should look random: `door-07` and `door-08` should be far apart.
2. The table has an array of places, called **buckets**. The remainder `hash % buckets` says which one belongs to the text.
3. Two texts can land in the same bucket. That is a **collision**. So each bucket holds a small linked list, called a **chain**. You search only this one.

A good and simple hash function is FNV-1a. It takes the bytes one after the other, mixes each into the number, and multiplies:

```c
uint32_t hash(const char *text)
{
    uint32_t h = 2166136261u;
    for (; *text != '\0'; text++) {
        h ^= (unsigned char)*text;
        h *= 16777619u;
    }
    return h;
}
```

`^` compares two numbers bit by bit, and gives a 1 where they differ. That mixes the byte into `h`. The multiplication spreads the change over all 32 bits. It overflows all the time, and it may: you know from Chapter 02 that unsigned numbers wrap around by a fixed rule. The two large numbers were chosen by the inventors because they mix well.

## 4. Seven texts and eight buckets

**Measured result.** For comparison we added a naive hash that only adds up the bytes:

| Text | FNV-1a | Bucket | Sum of the bytes | Bucket |
| --- | ---: | ---: | ---: | ---: |
| `web-03` | 255,007,661 | 5 | 462 | 6 |
| `web-30` | 2,117,764,655 | 7 | 462 | 6 |
| `door-07` | 386,076,857 | 1 | 584 | 0 |
| `door-70` | 302,041,667 | 3 | 584 | 0 |
| `lab-01` | 85,334,528 | 0 | 445 | 5 |
| `lab-02` | 135,667,385 | 1 | 446 | 6 |
| `mail-01` | 3,889,111,662 | 6 | 561 | 1 |

The sum does not see the order of the letters, so `web-03` and `web-30` get the same number. Three texts pile up in bucket 6. FNV-1a spreads them, and still two texts share bucket 1. That is normal. Even with a perfect hash, seven texts in eight buckets nearly always collide somewhere.

![Eight buckets in a row. An arrow from the text lab-02 goes through the hash function to 135,667,385 and through the remainder by 8 to bucket 1. There, a chain holds door-07 and lab-02. The other buckets hold one text or none.](../figures/05-04-buckets.svg "One calculation, then a very short search.")

So a lookup has three steps: calculate the bucket, walk along its chain, and **compare the texts** with `strcmp`. The third step is not optional. Different texts can have exactly the same hash. The words `liquid` and `costarring` both give 1,582,148,253.

## 5. Trade-offs and misconceptions

The price for the speed is order. The texts lie in the buckets as if they had been thrown there. You cannot ask for the smallest one, or for all that begin with `web-`. For that, a sorted list is better. And a table needs more memory: the array of buckets, a node for each text, and a pointer in each node.

- **"A hash is unique" is wrong.** There are only 4,294,967,296 different values for 32 bits, and endlessly many texts.
- **A hash function for tables does not keep secrets.** For passwords and signatures there are other functions, which are slow on purpose or much harder to attack.
- **"Better mixing is always worth it" is wrong.** The hash is calculated for every lookup, over every byte. A simple function with a few more collisions can be faster in the end.
- **The same text must be the same bytes.** `Door-07` and `door-07`, or `é` in its two forms from Chapter 02, are different keys.

**Limit.** Whoever knows your hash function can choose texts that all land in one bucket. Then your table becomes Tomas's list. For data from strangers, many languages start the calculation with a secret random number.

## 6. Knowledge Check

1. In a table with 8 buckets, look for `web-07`. Its hash is 187,897,185. Which bucket do you search, how many texts do you compare, if the table contains the seven texts above, and what is the answer?
2. Why does the function cast to `unsigned char`? Think of `é`, and of two computers with a different `char`.
3. Somebody uses the length of the text as the hash. Is that **wrong**, or only **slow**? Explain the difference for a table that counts words.

## 7. Micro-exercise

Write a program with the FNV-1a function and the sum. It reads lines and counts for each function how many lines land in each of 16 buckets. An array of 16 numbers is enough, and you need no chains. Try it with `seq 1 10000` and with a list of files, `find /usr/bin | head -1000`. A good answer shows the fullest and the emptiest bucket for each function and input. It says what an ideal result would be, and which input tricks the sum the most.

## 8. Feedback and correction

Send your four pairs of numbers and your answers with `READY`. The instructor will suggest a new hash function and ask for two texts that collide. If you wanted to skip the comparison of the texts, say what the table would answer for `costarring` after somebody had counted `liquid`.
