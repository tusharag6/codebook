---
sidebar_label: "04 · Text is bytes"
mdx:
  format: md
---

# Lesson 04 — Four letters, five bytes

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. A name with a hole in it

The new door displays show the name of each room on 10 characters. Room `Café Noir` has 9 characters, so it should fit easily. A customer's list also contains `Crème brûlée`, which is cut after 10. The display shows `Crème br`, and then a strange box. That is 8 characters and a box. Tomas counts again and again, and finds room for two more.

## 2. Why is there no room for é?

In Lesson 01 a letter was one byte. The table called ASCII gives numbers to 128 characters: English letters, digits, punctuation and some invisible ones. That was enough in America in 1963. There is no `é`, no `ß`, no `अ` and no `😀`.

One byte has only 256 patterns, and people write with far more characters than that. For decades every region filled the upper 128 patterns in its own way, and a text from Greece turned into nonsense in France. A shared solution had to do two things at once: have room for everybody, and leave the old ASCII files valid.

## 3. A number for every character, then bytes

The solution has two separate steps.

1. **Unicode** is a table that gives each character one number, its **code point**. `A` is 65, `é` is 233, `€` is 8,364 and `😀` is 128,512. They are usually written in hex: U+0041, U+00E9, U+20AC, U+1F600.
2. **UTF-8** is a rule that turns such a number into one to four bytes.

| Code points | Bytes | Pattern |
| --- | ---: | --- |
| 0 to 127 | 1 | `0xxxxxxx` |
| 128 to 2,047 | 2 | `110xxxxx 10xxxxxx` |
| 2,048 to 65,535 | 3 | `1110xxxx 10xxxxxx 10xxxxxx` |
| above | 4 | `11110xxx 10xxxxxx 10xxxxxx 10xxxxxx` |

Each `x` is one bit of the number. Everything else is a marker. The first byte says how many bytes belong together: count its ones before the first zero. Every following byte starts with `10`.

**Worked example for `é`, 233.** It lies between 128 and 2,047, so it needs two bytes with 5 + 6 = 11 free bits.

```text
233 in 11 bits         00011 101001
put into the pattern   110 00011   10 101001
as bytes               1100 0011   1010 1001
in hex                 c3          a9
```

## 4. Look at the bytes

```text
$ printf 'café' | xxd
00000000: 6361 66c3 a9                             caf..
$ printf 'café' | wc -c
5
$ printf 'café' | wc -m
4
```

`wc -c` counts bytes and `wc -m` counts characters. The first three letters are plain ASCII, one byte each. `é` takes two, and `xxd` shows two dots for it, because each of them alone is no ASCII character.

Now the display makes sense. It cut after 10 **bytes**. In `Crème brûlée` the bytes 1 to 10 are `C r è è m e space b r û`, where `è` counts twice, and only the first half of `û`. Half a character is not a character, so a box appears.

![Two rows. The upper one has the characters C, r, è, m, e, space, b, r, û. The lower one has their bytes, with two boxes under è and two under û. The cut after ten bytes goes through the middle of û.](../figures/02-04-utf8.svg "The display counted boxes in the lower row. People count boxes in the upper row.")

**The markers are what makes UTF-8 clever.** A byte that starts with `10` is never the beginning of a character. So a program can land anywhere in a text and find the next beginning by itself. And no ASCII byte ever appears inside a longer character. If you search a UTF-8 text for `/` or for the end of a line, you find only real ones. That is why old C programs mostly keep working.

## 5. Trade-offs and misconceptions

UTF-8 is compact for English and needs three bytes for most Asian characters. In exchange you give up something convenient: the tenth character is no longer at the tenth byte. To find it you have to walk from the start.

- **"One `char` is one character" is wrong.** The name is from the days of ASCII. A `char` is one byte.
- **"`strlen` gives the length of a text" needs a question back.** This C function, "string length", counts bytes. That is right for memory and files, and wrong for a display.
- **Characters can be trickier still.** `é` can also be written as `e` plus a separate accent that is placed on top. It looks the same and has 3 bytes instead of 2. Many emoji are built from several code points. So even `wc -m` does not always count what a person sees.
- **Bytes do not tell you which rule they follow.** A file does not say "I am UTF-8". Most text today is, and the pattern makes a good guess possible.

**Limit.** This Track treats text as bytes and assumes UTF-8. Your tools pass the bytes on without changing them, and for most tools that is enough. Sorting names by the rules of a language is a separate, large subject.

## 6. Knowledge Check

1. A text consists of the bytes `48 c3 b6 68 65`. How many characters is that, and how can you tell without a Unicode table?
2. The room display must never cut a character in half, and it may use at most 10 bytes. Describe a rule that finds the right place to cut. What would it print for `Terrasse été`?
3. A form limits a password to 12 "characters" and counts with `strlen`. Which users notice this, and how?

## 7. Micro-exercise

Encode `ß`, code point 223, by hand. Write the number in 11 bits, fill the pattern and give the two bytes in hex. Check yourself with `printf 'ß' | xxd`. Then do the reverse: decode the bytes `e2 82 ac` into a code point, and compare with section 3. A good answer shows the bits at each step. If your terminal prints something odd, trust `xxd`.

## 8. Feedback and correction

Send both calculations and your answers with `READY`. The instructor will give you a row of bytes and ask where the characters begin. If you took the marker bits as part of the number, mark the `x` positions in the pattern first and copy only those.
