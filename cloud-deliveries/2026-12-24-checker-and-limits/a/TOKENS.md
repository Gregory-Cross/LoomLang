# Every token replaced by every other of its kind

`tools/tokens.py`. Ten texts in `bases/`: four written by hand, six drawn, each with something of its own (a tail loop, a shared operand, two arms, three definitions, the older profile, a call of the entry). Kinds: string, number, word, sign. Every yes outside the four functions of diagnostic names was compiled, run under both observers and compared with the evaluator; of the yeses inside them, every seventh.

## The file as delivered, on six of the texts

| Text | Tried | Yes | Of these in diagnostics | Compiled | Holes |
|---|---|---|---|---|---|
| add | 38,279 | 171 | 101 | 85 | **51** |
| two-arms | 45,914 | 175 | 101 | 89 | **59** |
| arm-else | 44,902 | 176 | 101 | 90 | **59** |
| t-arms2 | 98,518 | 1,684 | 911 | 904 | **442** |
| t-entry | 148,476 | 2,267 | 1,777 | 744 | **320** |
| t-tail | 189,568 | 2,940 | 1,174 | 1,934 | **1,138** |

2,069 holes. The machine finds the kinds in which one token decides: 01, 02, 07, 08, 10 and 11 of [HOLES.md](HOLES.md). It can't find the others, where several tokens change together, or a comment is added, or the start is the cause. Reading found those.

## The mended file, on all ten

| Text | Tried | Yes | Of these in diagnostics | Compiled | Holes |
|---|---|---|---|---|---|
| add | 38,279 | 101 | 101 | 15 | 0 |
| arm-else | 44,902 | 103 | 101 | 17 | 0 |
| bank | 413,370 | 8,590 | 8,544 | 1,267 | 0 |
| t-a3a | 173,010 | 970 | 949 | 157 | 0 |
| t-arms2 | 98,518 | 930 | 911 | 150 | 0 |
| t-entry | 148,476 | 1,782 | 1,777 | 259 | 0 |
| t-shared | 199,917 | 2,265 | 2,242 | 344 | 0 |
| t-tail | 189,568 | 1,203 | 1,174 | 197 | 0 |
| t-three | 176,044 | 1,286 | 1,270 | 198 | 0 |
| two-arms | 45,914 | 102 | 101 | 16 | 0 |
| **All** | 1,527,998 | 17,332 | 17,170 | 2,620 | **0** |

No changed text ran over 3,000 steps, the bound for this test. How I judged the 17,332:

- **17,170 in the diagnostics: the same program.** Another string, or another cell's number, in the four functions that name a cell after a fault. A right run never calls them. 2,458 of them were compiled and run, all with the right record.
- **162 elsewhere: the same program for this start.** All are one kind: the result cell (`dest`) of the first part of an analysis or a let, or of an argument of a jump. The value stands there for a moment, and the runtime moves it on by itself, so no printed line names the cell. Another free cell gives the same record; all 162 were compiled and run. A cell that isn't free gets a no from the machine, but only if this start takes that path. INFERENCE: so a yes for one start says nothing of the cells on paths that this start doesn't take.
