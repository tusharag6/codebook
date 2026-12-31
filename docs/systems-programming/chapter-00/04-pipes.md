---
sidebar_label: "04 · Pipes"
mdx:
  format: md
---

# Lesson 04 — Small tools in a row

> **Chapter 00** · **Phase 1** · **Estimated time**: 25 min

## 1. Which shop is broken?

04:05. A server that hosts 60 small websites sends out errors. The log has 40,000 lines, and 900 of them are errors. Ines asks one question: "Which site has the most?" You find the error lines with `grep`, but there is no tool called `which-site-has-the-most`. Your colleague Tomas opens an editor and starts writing a program. Ines has the answer before Tomas has typed the first function.

## 2. Why is there no tool for that?

There are endless questions like this one. Which page is slowest? Which user signs in most? Nobody can write a tool for each. So the people who designed these tools in the 1970s chose another way: each tool does one small job on lines of text, and you connect them.

## 3. From one tool into the next

Every command starts with three connections already in place:

| Name | Number | Normally goes to |
| --- | ---: | --- |
| **Standard input** (stdin) | 0 | Your keyboard |
| **Standard output** (stdout) | 1 | Your screen |
| **Standard error** (stderr) | 2 | Your screen |

The shell can change where they go, and the command does not notice.

- `A | B` is a **pipe**. The output of A becomes the input of B. Both run at the same time.
- `A > file` sends the output into a file. **It empties the file first**, even before A starts.
- `A >> file` adds to the end of the file.
- `A < file` lets A read its input from a file.

Three more tools become useful now:

- `sort` prints the lines in order. `sort -n` compares numbers instead of letters, and `sort -r` turns the order around.
- `uniq` drops a line that equals the line **directly before it**. `uniq -c` also prints how many equal lines stood together.
- `cut -d ' ' -f 2` cuts each line at every space (`-d`, the delimiter) and prints field 2 (`-f`).

## 4. One question, step by step

`hits.txt` has one line per request: the site and a status, where 500 means "error on the server".

```text
$ cd ~/play
$ printf '%s\n' 'web 200' 'mail 200' 'web 500' 'web 500' 'mail 200' 'web 200' > hits.txt
$ uniq -c hits.txt
      1 web 200
      1 mail 200
      2 web 500
      1 mail 200
      1 web 200
```

That is not what we wanted. `web 200` appears twice, with a count of 1 each. `uniq` looks only at neighbours and remembers one line. So bring equal lines together first:

```text
$ sort hits.txt | uniq -c
      2 mail 200
      2 web 200
      2 web 500
```

Now a new question: how many requests did each site get? Build the line from left to right, and look at the output after each step.

```text
$ cut -d ' ' -f 1 hits.txt                      web mail web web mail web   (one per line)
$ cut -d ' ' -f 1 hits.txt | sort               mail mail web web web web
$ cut -d ' ' -f 1 hits.txt | sort | uniq -c     2 mail, 4 web
```

![A pipeline drawn as three boxes. Cut turns the six log lines into six site names in the original order. Sort brings equal names together. Uniq with the option c turns the two groups into two lines, 2 mail and 4 web.](../figures/00-04-pipeline.svg "Each tool does one dull job. Sort exists here only because uniq looks at neighbours.")

**Errors take the other exit.** Standard error does not go into the pipe or the file:

```text
$ cat nosuch.txt hits.txt > all.txt
cat: nosuch.txt: No such file or directory
$ wc -l all.txt
6 all.txt
```

The message reached your screen, and `all.txt` stayed clean. If both used one exit, error messages would end up in the middle of your data. `2>` redirects standard error, for example `2> errors.txt`.

## 5. Trade-offs and misconceptions

A pipeline is quick to write and works on files of any size, because the tools pass on data in small pieces. `sort` is the exception. It has to see the last line before it can print the first, and it uses temporary files when the input does not fit into memory.

The weak spot is the text itself. Tools agree on lines and separators, and on nothing else. If one site has a space in its name, `cut` takes the wrong field and still prints something that looks fine.

- **"`uniq` removes duplicates" is half true.** It removes repeated neighbours. Without `sort` before it, the counts can be wrong and no error appears.
- **`sort` compares letters.** So `10` comes before `9`, because `1` comes before `9`. Use `-n` for numbers.
- **`>` does not ask.** The old content is gone when you press Enter.
- **A pipe is not a file.** Nothing is saved. If you need a result twice, write it to a file.

**Limit.** This approach is right for a question you ask once at night. If you ask it every minute, or if the lines have complicated quoting inside, write a proper program.

## 6. Knowledge Check

1. For the log line shape of `hits.txt`, write a pipeline that prints how often each **status** occurs, with the most frequent first. Explain the job of each tool in one sentence.
2. Somebody writes `uniq names.txt | sort`. The file holds `ann`, `bo`, `ann`, `ann`. What does this print, and what would `sort names.txt | uniq` print?
3. `grep 500 hits.txt nosuch.txt > found.txt` runs. What appears on the screen, and what is in the file? `grep` puts the file name in front of a match when you give it several files.

## 7. Micro-exercise

Answer this about your own computer: which shells do the accounts in `/etc/passwd` use, and how many accounts use each? Every line there is one account, with fields separated by `:`. Field 7 is the program that starts when this account signs in. Build the pipeline one tool at a time. A good answer shows the output after each step, the final counts from high to low, and one sentence on why the order of your tools matters.

## 8. Feedback and correction

Send your steps and answers with `READY`. The instructor will add one line to your input and ask which counts change. If you wrote the whole pipeline at once and it printed something strange, run it again and stop after the first tool, then after the second.
