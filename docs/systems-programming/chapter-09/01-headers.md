---
sidebar_label: "01 · Headers"
mdx:
  format: md
---

# Lesson 01 — Read a format from its description

> **Chapter 09** · **Phase 1** · **Estimated time**: 20 min

## 1. A file from outside

A supplier sends new door names every week, as a file `lunch.tar`. Tomas opens it in his editor and sees a word, a lot of empty space, some digits, and more empty space. The import program must read it. "Is there a library?" he asks. There is. But last month it broke with a file from this supplier, and nobody at Harborline could say whether the file was wrong or the library.

Ines puts a table with sixteen rows on the desk. "That is the whole format. Read it, and you can say it yourself."

## 2. Why formats are written down

A file is a row of bytes. Your `struct` in Chapter 05 had a meaning because your program gave it one. If another program, on another computer, thirty years later, shall understand the bytes, both must agree on every place. This agreement is a **file format**.

You could write a struct to the disk as it lies in memory. Then the gaps, the size of an `int` and the order of its bytes become part of the format, and nobody has chosen them. Good formats describe **bytes**: what stands at which place, how long it is, and how it is written.

## 3. The header of tar

`tar` puts many files into one. The name means "tape archive": it was made in the 1970s for reels of tape, which can only be read from front to back. So the format is a simple row: for each file a description, then its content, then the next file.

Everything is in **blocks of 512 bytes**. The description is one block, the **header**. These are the fields you need. The **offset** is the distance from the start of the block:

| Offset | Length | Field | How it is written |
| ---: | ---: | --- | --- |
| 0 | 100 | name | text |
| 100 | 8 | mode | octal digits |
| 124 | 12 | size | octal digits |
| 136 | 12 | time | octal digits, seconds since 1970 |
| 148 | 8 | checksum | octal digits, Lesson 03 |
| 156 | 1 | type | one letter |
| 157 | 100 | link | text: the target of a link |
| 257 | 6 | magic | `ustar` and a 0 |
| 345 | 155 | prefix | text: the front part of a long path |

Your tool does not need the other fields.

**Numbers are text.** The size 11 is not stored as the byte 11, but as the digits `00000000013`. That is base 8, and 13 there is 11. It wastes room, and every computer reads it in the same way. All numbers in this header are written like `0644`.

**Texts may be full.** If a name is shorter than 100 bytes, zeros follow. If it has exactly 100 bytes, there is **no 0 at the end**. The next byte belongs to the field `mode`.

**The magic word** says which description is the right one. Older archives have nothing at offset 257. The newer form is called `ustar` and has the additional field `prefix`: if it is not empty, the full name is the prefix, a `/`, and the name. Archives of GNU `tar` have `ustar` followed by two spaces, and use the place of the prefix for something else. So compare all six bytes.

The type is one letter: `0` for a normal file, `5` for a folder, `2` for a symbolic link. In old archives a byte 0 means a normal file too.

## 4. Look at the bytes

`xxd` shows them, and `grep -v` hides the rows that contain only zeros. This archive holds one file, `menu`, with 11 bytes:

```text
$ xxd lunch.tar | grep -v '  \.*$'
00000000: 6d65 6e75 0000 0000 0000 0000 0000 0000  menu............
00000060: 0000 0000 3030 3030 3634 3400 3030 3031  ....0000644.0001
00000070: 3735 3000 3030 3031 3735 3000 3030 3030  750.0001750.0000
00000080: 3030 3030 3031 3300 3135 3135 3037 3731  0000013.15150771
00000090: 3435 3400 3031 3032 3232 0020 3000 0000  454.010222. 0...
00000100: 0075 7374 6172 0030 3079 6f75 0000 0000  .ustar.00you....
00000120: 0000 0000 0000 0000 0079 6f75 0000 0000  .........you....
00000200: 736f 7570 0a62 7265 6164 0a00 0000 0000  soup.bread......
```

`xxd -a` shortens such rows to a `*`.

The number on the left is the offset, in base 16. Find the size: offset 124 is `7c` in base 16, so it is in the row `00000070`, at the thirteenth byte. There it begins, and it goes on in the next row: `00000000013`, and a 0.

![The first 512 bytes as a row of fields: name at 0, mode at 100, size at 124, time at 136, checksum at 148, type at 156, link at 157, magic at 257 and prefix at 345, with their values for menu.](../figures/09-01-header.svg "The fields have fixed places. No sign between them says where one ends.")

Work like this with every unknown format: the table, the bytes, and a small file whose content you know.

## 5. Trade-offs and misconceptions

- **"I put a struct over the block."** With `char name[100]; char mode[8]; …` this works here, because all fields consist of `char`, and then there are no gaps. With an `int` in it, it would not. Reading by offset works for every format.
- **"`strcpy` copies the name."** Only if there is a 0. From a full field it runs on into the next one. This is Chapter 03 again, and now the text comes from a stranger.
- **"`strtol` reads the number."** It skips spaces, accepts a minus and stops silently at a `9`. And it does not know where the field ends.
- **"Base 8 is outdated."** Yes. Changing it would make billions of archives unreadable. For larger files and longer names, people had to find ways around the old fields later, three different ones.

**A format is a promise in both directions.** The one who writes must keep to it. The one who reads must not trust that everybody did. This Chapter is mainly about the second half.

**Limit.** The table describes `ustar`, from the standard POSIX. Your `tar` will read a large part of all archives, and not all. For long names, GNU `tar` and newer standards put extra blocks with types such as `L` and `x` in front. Your tool will skip them and say so.

## 6. Knowledge Check

1. With the bytes in section 4: which permissions does `menu` have, and at which offset does the first `you` begin? Calculate the offset in base 10.
2. A file is exactly 100 bytes long in its **name**, `mode` is `0000644`, and a program prints the name with `printf("%s")`. What appears, and where does it stop?
3. A new format shall store the temperature of each door, once per minute. A colleague suggests writing a struct with `time_t` and `float` directly to the disk. Name three things that then belong to the format although nobody has decided them.

## 7. Micro-exercise

Make an archive with two files of your own, with `tar --format=ustar -cf two.tar one two`. Without any program of your own, find in the output of `xxd -a two.tar`: the size of the first file, the letter for its type, and the offset at which the second header begins. Then make a folder and a symlink, pack them too, and look for the letters `5` and `2`. A good answer has the four offsets in base 16 and base 10, and the bytes you saw there.

## 8. Feedback and correction

Send your offsets and answers with `READY`. The instructor will name a field, and you show it in an unknown `xxd` output. If you are off by one or more rows, count from the offset on the left, not from the start of the line of text.
