---
sidebar_label: "02 · Matching"
mdx:
  format: md
---

# Lesson 02 — Match by hand

> **Chapter 08** · **Phase 1** · **Estimated time**: 20 min

## 1. The first version finds too little

Tomas has written his own matcher, for a tool that cannot use `grep`. He gives it the pattern `^a*ab$` and the text `aaab`:

```text
$ ./tomas '^a*ab$' 'aaab'
no match
$ echo aaab | grep '^a*ab$'
aaab
```

His loop is simple: "as long as there is an `a`, take it; then go on with the next item." It takes all three `a`. The next item wants an `a` too, and there is none left.

## 2. Why this is harder than comparing

For a pattern without a star there is no choice. Each item takes exactly one letter, and either it fits or not. That is `strcmp` with a small extra.

A star brings a **choice**: how many letters? The right answer depends on what comes later. At the moment of choosing, the matcher cannot know it. So it must be able to try one possibility and, if this fails, another one.

## 3. One question, asked again and again

Forget the loop for a moment, and ask only this question:

> Does **the rest of the pattern** fit **the rest of the text**, exactly from here?

Everything can be built from it. Look at the first item of the pattern, and there are only a few cases:

| The pattern begins with | The answer is yes if |
| --- | --- |
| nothing, it is at its end | always. Everything has found its place. |
| `$`, and nothing behind it | the text is at its end |
| an item without a star | the item fits the next letter, **and** the same question about both rests is answered with yes |
| an item with a star | one of its possibilities works, see below |

The third line contains the question itself, with a shorter pattern and a shorter text. That is recursion on two pointers, and strings in C make it cheap: the rest of a text is only a pointer to a later letter.

**For the star** the possibilities are: it takes 0 letters, or 1, or 2, and so on. Each letter that it takes must fit the item. After each number the question is again: does the rest of the pattern fit the rest of the text from there? As soon as one possibility says yes, you are done. If all say no, the answer is no.

**Around it** there is one more loop. Without `^`, the pattern may begin at every place of the text, so you ask the question for each place. With `^` you ask it only once.

And that is a complete matcher. Its description fits on half a page. In Task 1 you translate it into C.

## 4. A trace

Here is `a*ab` against `aaab`, from the first letter. The left column counts how many letters the star has taken:

```text
star takes 0    rest of pattern "ab"    rest of text "aaab"    a fits, b against a: no
star takes 1    rest of pattern "ab"    rest of text "aab"     a fits, b against a: no
star takes 2    rest of pattern "ab"    rest of text "ab"      a fits, b fits, end of pattern: yes
```

![Three rows, one for each number of letters that the star takes. In the first two rows the item b meets a letter a. In the third row all items have found their place.](../figures/08-02-star.svg "The star decides nothing by itself. Each number is tried until the rest fits.")

Tomas's version is only the last possible number, 3, and it never goes back.

You may begin with 0 letters and go up, or begin with as many as possible and go down. The question "does it fit?" has the same answer both ways. The order only matters if you want to know **which part** of the text was found: JavaScript takes the longest one first.

**Two borders** cause most of the mistakes:

- At the end of the text there is the byte 0. No item may fit it, not even `.`. Otherwise the matcher runs over the end, into memory that does not belong to the text.
- The empty rest of the text is a place too. The pattern `$` fits `door` only there, and `x*` fits the empty text.

## 5. Trade-offs and misconceptions

- **"I test for the star when I see it."** Then you have already used up the letter before it. Look at the item **and** at the sign behind it, before you decide anything. With `\.*` the item has two signs.
- **"Recursion is slow, so I write loops."** You can, but the way back must then be stored by hand. First make it correct. Lesson 03 shows that recursion is not the reason when it becomes slow.
- **"The stack could overflow."** Think about how deep your calls go: once per item, or once per letter? For a pattern without stars it does not matter. For a line of 100,000 letters it does. You can choose so that the depth depends only on the pattern.
- **"`.*` at the start helps the search."** `.*door` finds the same lines as `door`, with much more work.

**This method has a name.** A matcher that tries a possibility, comes back and tries the next one is **backtracking**. JavaScript, Python, Java and Perl work like that, because it makes many extra features easy.

**Limit.** This Lesson answers only yes or no. Tools that replace text need the beginning and the end of the match. And patterns with brackets and `|` need a real structure in place of a row of items, usually a tree. The question in section 3 stays the same.

## 6. Knowledge Check

1. Trace `^x.*y$` against `xayb` as in section 4. For how many letters of the star is the question asked, and at which item does each attempt fail?
2. Somebody's function returns yes for the pattern `door.` and the text `door`. Which of the two borders was forgotten? What could the sanitizer say about the pattern `door..`?
3. The pattern `a*` is searched in `bbb`. What is the answer, and at which place is it found first? What follows for the command `grep 'a*' file`?

## 7. Micro-exercise

On paper, without a computer: make a table with the columns "rest of pattern", "rest of text" and "what happens". Fill it for the pattern `.*o.*n` and the text `door open`, starting with the star taking 0 letters. Stop at the first yes. Then do it again and let the first star begin with as many letters as possible. Count the lines of both tables. A good answer has both tables, both numbers, and one sentence about which order is better for this text and whether that is always so.

## 8. Feedback and correction

Send your tables and answers with `READY`. The instructor will cover one line of a trace and ask what stood there. If your trace never goes back, look at the first two rows of the figure: what did the matcher do with the `a` that it had already used?
