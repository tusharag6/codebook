---
sidebar_label: "03 · Negative numbers"
mdx:
  format: md
---

# Lesson 03 — One byte, two meanings

> **Chapter 02** · **Phase 1** · **Estimated time**: 25 min

## 1. Half a photo

A tool copies files from the doors' cameras. It passed all tests with text files. The first real photo arrives and is only 2,113 bytes long. It should have 80,000. No error, no crash. You look at the photo with `xxd` and find that the copy ends just before a byte with the value `ff`. All other photos stop at their first `ff` too.

## 2. Why would a byte end a program?

The tool reads one byte after the other until it meets a special value that means "nothing left". That value is −1. Somehow the byte `ff`, which is 255, looks like −1 to this program. To see how, you need to know how a computer writes a number below zero, when it has only zeros and ones and no minus sign.

## 3. Counting backwards through zero

Take one byte and go down: 2, 1, 0. What comes next? In Lesson 02 you saw that the byte wraps around, and the pattern after `00` is `ff`. So the pattern `ff` is a natural way to write −1. `fe` is −2, and so on. This system is called **two's complement**.

The upper half of the patterns gets the negative meaning:

| Pattern | As unsigned | As signed |
| --- | ---: | ---: |
| `00` | 0 | 0 |
| `7f` | 127 | 127 |
| `80` | 128 | −128 |
| `c8` | 200 | −56 |
| `ff` | 255 | −1 |

From 128 upwards, the signed meaning is the unsigned one minus 256: 200 − 256 = −56. The first bit shows which half you are in.

The beautiful part: the processor adds both kinds with one and the same circuit. `ff + 01` gives `00`, which is right for −1 + 1. The bits do not say which meaning is right. **The type in your program does.**

## 4. The loop that stops too early

`getchar` reads one byte from standard input. It returns an `int`, not a `char`, and here is why. All 256 byte values can occur in a file. "Nothing left" must be a 257th answer. So `getchar` returns 0 to 255 for a byte, and the number −1, named **EOF**, "end of file", when there is no more.

```c
#include <stdio.h>

int main(void)
{
    char c;                              /* the mistake */
    int count = 0;
    while ((c = getchar()) != EOF)
        count++;
    printf("%d bytes\n", count);
    return 0;
}
```

The line with `while` does two things. It stores the result of `getchar` in `c` and then compares that value with EOF. Compile the program as `count` and send it five bytes, with `ff` in the middle. `\377` is how `printf` in the shell writes the byte 255:

```text
$ printf 'ab\377cd' | ./count
2 bytes
```

Follow the third byte:

```text
getchar returns       255     as int       00 00 00 ff
stored in char c      ff      one byte is left, three are cut off
compared with EOF     −1      ff read as a signed char is −1
−1 == −1              the loop ends
```

With `int c;` nothing is cut off. 255 and −1 stay different, and the program prints `5 bytes`.

![The byte ff takes two ways. Stored in an int it stays 255, differs from EOF and the loop goes on. Stored in a char it is read as minus one, equals EOF and the loop ends.](../figures/02-03-eof.svg "The information is lost at the moment of storing, not in the comparison.")

**`char` is a trap on its own.** The standard does not say whether `char` is signed. On your computer it is. On most phones and many small boxes it is not. There `c` would be 255, would never equal −1, and the loop would never end. If you mean "a byte", write `unsigned char` or `uint8_t`.

## 5. Trade-offs and misconceptions

Two's complement gives you one zero, simple circuits and a range that is one longer on the negative side. The price is that the pattern alone tells you nothing, and C converts between the two meanings without asking.

- **Printing a `char` in hex can surprise you.** `char c = 200; printf("%x", c);` prints `ffffffc8`. The −56 was first turned into an `int`, and all the new bits in front were filled with ones. With `unsigned char` you get `c8`.
- **Mixed comparisons go wrong.** In `-1 < 1u` the −1 is turned into an unsigned number, 4,294,967,295, and the answer is "no". `-Wextra` warns about this.
- **"EOF is a character at the end of the file" is wrong.** Nothing is stored there. EOF is an answer from the function, not a byte in the file.
- **−(−128) does not fit into a signed byte.** The positive side ends at 127.

**Limit.** Two's complement has been used by practically every computer for decades. The current C standard requires it. It still does not allow signed overflow.

## 6. Knowledge Check

1. Which signed value does the byte `9c` have? Which pattern is −3? Show how you got there.
2. The tool from section 1 has `unsigned char c;` instead of `char c;`. A text file now makes it hang. Explain why, using the values that are compared.
3. A thermometer sends one byte per reading, and the program prints `246 degrees` on a cold day. What was the temperature? Whose mistake is it, the thermometer's or the program's?

## 7. Micro-exercise

Write the program from section 4 twice, once with `char` and once with `int`. Then find a test for each of these claims: "the wrong version is right for this file", "the wrong version counts 0 bytes for this file", "both agree on every file that contains only plain English text". Build your files with `printf` and look at them with `xxd`. A good answer shows the three files as bytes, the counts, and a reason for the third claim.

## 8. Feedback and correction

Send your files, counts and answers with `READY`. The instructor will give you one byte and ask for both meanings. If you wrote that the `ff` "is" −1, say it again with the type in the sentence.
