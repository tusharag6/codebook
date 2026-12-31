---
sidebar_label: "03 · Reading big files"
mdx:
  format: md
---

# Lesson 03 — One line among a million

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. The log that never stops scrolling

02:40. A customer's door system has refused every key card since midnight. Ines sends you its log file and goes back to the phone. You type `cat` and the file name. Text races past for forty seconds. When it stops, you have seen the last 50 lines of 900,000. The line you need went by in the first second.

## 2. Why not simply open the file?

A **log** is a file where a program writes one line per event, with new lines at the end. Logs grow all day. An editor may try to load the whole file into memory, and nobody can read 900,000 lines anyway. If you read 5 lines per second, that takes 900,000 ÷ 5 = 180,000 seconds, which is 50 hours.

So you do not read a big file. You ask it questions: How long is it? What does it look like? Where does the interesting word appear?

## 3. Four questions, four tools

| Question | Tool | Example |
| --- | --- | --- |
| How big is it? | `wc`, "word count" | `wc -l door.txt` counts lines |
| What does it look like? | `head`, `tail` | `head -n 3 door.txt` prints the first 3 lines, `tail -n 3` the last 3 |
| Can I look around in it? | `less` | `less door.txt` |
| Which lines mention this? | `grep` | `grep refused door.txt` |

`less` shows one screen at a time and does not need to load the file first. Press **space** for the next page, **b** to go back, **/** and a word to search, **n** for the next match, **G** for the end and **q** to quit. Remember `q`.

`grep` prints every line that contains a given text. It works through the file piece by piece and keeps almost nothing in memory, so the file may be much bigger than your memory. Four options cover most nights:

- `-c` prints how many lines match instead of the lines.
- `-n` puts the line number in front.
- `-i` ignores upper and lower case.
- `-v` prints the lines that do **not** match.

If the text contains a space, put it in quotes, or the shell cuts it into two words: `grep 'card 77' door.txt`.

## 4. Ask before you read

Make a small log to practise on. `printf` prints text, `'%s\n'` tells it to put each text on a line of its own, and `>` puts the output into a file. The next Lesson explains `>`.

```text
$ mkdir -p ~/play
$ cd ~/play
$ printf '%s\n' '00:01 card 12 opened' '00:04 card 77 refused' \
  '00:09 card 12 refused' '00:13 card 770 opened' '00:21 card 77 refused' > door.txt
$ wc -l door.txt
5 door.txt
$ head -n 1 door.txt
00:01 card 12 opened
$ grep -c refused door.txt
3
$ grep -n 'card 77' door.txt
2:00:04 card 77 refused
4:00:13 card 770 opened
5:00:21 card 77 refused
```

The backslash at the end of a line means "this command continues below".

Look at the last answer. You asked for card 77 and also got card **770**. `grep` does not know what a card number is. It looks for the letters you gave it, anywhere in the line. To get only card 77, include what comes after it: a space.

```text
$ grep -n 'card 77 ' door.txt
2:00:04 card 77 refused
5:00:21 card 77 refused
```

![The five log lines are drawn as rows. Searching for card 77 without a space after it selects rows two, four and five, and row four is card 770. Searching with a space after it selects rows two and five.](../figures/00-03-grep.svg "grep compares letters, not meaning. The orange row matches by accident.")

## 5. Trade-offs and misconceptions

`grep` is fast because it is simple. The price is that you must describe the text precisely. A search that is too loose gives a wrong number that looks right, and nothing warns you. So first look at a few matching lines, and only then count them.

- **"`grep` understands my file" is wrong.** In a line such as `10:50:00 page 500`, a search for `50` matches twice, once in the time.
- **`grep` patterns have special characters.** A dot matches any character, so `grep 1.5` also finds `125`. A `^` at the start means "the line begins here", so `grep '^00:0' door.txt` looks only at the time. `grep -F` switches this off and searches for the exact text. Chapter 08 builds a small `grep` and explains the rest.
- **`cat` is not for reading big files.** It is for short ones, and for joining several files into one stream. That is where its name comes from: concatenate.
- **The last line may be incomplete.** If a program is writing to the log at this moment, `tail` can show half a line. `tail -f` keeps running and shows new lines as they arrive. Stop it with Ctrl+C.

**Limit.** These tools find what you ask for. They cannot tell you what is missing. A door that stopped writing to its log at 01:00 produces no error line at all. You notice it only by looking at the last time in the file.

## 6. Knowledge Check

1. `door.txt` also gets the line `00:30 card 5 opened, 12 times refused before`. Now `grep -c refused door.txt` prints 4. Were four cards refused? Say what the number means exactly.
2. You want every line that is not about card 12. Write the command, and say which other card numbers your command would also leave out by mistake.
3. A log has 3,000,000 lines, in time order. You need the first line of the whole file, the last one, and the number of lines with `ERROR`. Which tool do you use for each, and which of the three has to go through the entire file?

## 7. Micro-exercise

Your Ubuntu keeps notes about every installed package, a piece of software with its files, in one text file, `/var/lib/dpkg/status`. Find its number of lines, its first three lines, and the line number where the package `gdb` starts. Then count the installed packages: each one has exactly one line that begins with `Package:`. Last, search the file for a short word that matches more lines than you wanted, and repair the search. A good answer shows every command, both counts for the last search, and one line that matched by accident.

## 8. Feedback and correction

Send your commands, counts and answers with `READY`. The instructor will give you one invented log line and ask whether your repaired search would match it. If you counted before you looked at any matching line, do it again in the other order.
