# 2. The 22 suppositions, the reader, the statement: read

Compared with [01-supposed.md](01-supposed.md), which was pushed before. The files read are those of the delivery 2026-12-24-text-theorem at e49638c7; line by line, and built again from nothing here (44 s, audit and `leanchecker` passed). SOURCE = seen in the files or run here; logs: [rare](logs/rare.txt), [ten](logs/ten.txt).

## Is one false of the real runtime?

**Yes, four, all in corners that no accepted text's run comes into, except the last.** They matter since the theorem begins "for every computer that satisfies *all* of them": taken literally the real computer isn't one, and then the theorem says nothing about it.

| Sentence | Where it is false | Seen |
|---|---|---|
| `r_step` | It speaks of every text whose numbers are in range, also of one whose list `written` names one literal twice and another never. The runtime takes that text (`valid` counts the list, but doesn't look for doubles) and then breaks off with a fault, which is no limit. `accepts` refuses such a text, `Assumed` doesn't exclude it | exit 2, "empty read source t4" |
| `r_step`, `r_release` | They speak of *every* state with full operands, also of one that the text's order of calls never makes. If a literal's step comes before the entry's, the entry renumbers the frame and the older cells don't belong to it any more | exit 2, "holder pair" |
| `r_clean` | It speaks of every number i, also outside the frame. There C promises nothing | by reading |
| `c_body` with `r_begin` | The frame must fit on the machine's stack. If not, the program is killed; no `limit` stands in either sentence, so the theorem promised exit 0. This one can happen to a **right** text: a body with 2,000 additions and a stack of 96 KiB | signal 11, no line |

**What I expected to be false and isn't:** storage refused in the middle of a step. The runtime then writes a *whole, well-formed record that isn't the program's* (55 of 399 places) and `root` returns `M1_DONE`; only the exit 3 tells. `limit` with `r_step` and `r_exit` covers just this. It also covers a line longer than 4,000,000 bytes, which a proper sum of two long numbers makes without any lack of storage; but the page's words "no storage, a line that isn't taken" don't tell a reader so. Same cell twice: doesn't occur (each place has its own row); two cells with the same block are counted. An empty tuple, the number 0, an allowance of 0: nothing special. A document of edition 3 can't have a `reading`, so there is one last line, not two.

## Is one so strong that it says what is to be proved?

**No.** Each is about one line or one call. `r_step` is the strongest: it says that one call pays by the edition's own rule and gives the edition's own value for known operands. So prices and arithmetic of the runtime are *supposed*, not shown, and the page says so. Which row, which cells, which order, what follows a refusal: that comes out of the text. One weakness: **`limit` is only a word.** A runtime that always claims a limit satisfies all 22; the second half of the theorem ("unless a limit is met") is as good as one's reading of that word.

## Could all 22 together be contradictory?

**Not outright:** a machine that has them all is there, and what follows from a contradiction would hold of it too. But the example machine never meets a limit. So it can't show whether the 22 *exclude* limits; then they would contradict every real computer. SOURCE: I added a 23rd supposition "a step never meets a limit". Theorem, model and audit all still passed. INFERENCE then, now a proof (part two, `Model.lean`): the suppositions leave room, since a second family of machines that stop at any given event for want of storage satisfies them as well.

## The function `print` and the reader

**I found no accepted text that a C compiler reads differently.** A tree's only free characters stand in names, the digest and numbers. Names may have letters, digits, `_`, `.`, blank and `-`: no quotation mark, no backslash, no `/` or `*` in a place outside of a string, no `?`, no line break. So no comment, no joined line, no trigraph, no macro; every other character is `print`'s own. Numbers have no leading zero (so no octal). A name that hides another: only `args_N` varies, and two of the same number don't compile.
Two weak spots, both mended in part two:
- **Nothing in the build protects `plain`.** With `plain` letting every sign pass, build and audit still go through. A name `a\` or `a","b` would then be accepted with a text that C reads otherwise.
- **That the columns of `print` are the members of `node`** was believed. [dump.c](tools/dump.c) now compiles a text and prints the tables as C has them, to be compared with the tree.

## The final statement, unfolded

> Take a text T and a program p of the kind for which `accepts` computes to true. Take anything that has the 22 properties. Take any offer that has a value for each literal's label and that this thing says it has taken for T. (1) If the exit number is 0, then the thing's record is there and is the result of p on this input, allowance and schedule: the end with its details, the balances left, and all paid events in order, each with its place, its visit, its row and its two prices. (2) If it doesn't say that it met a limit, the exit number is 0.

The report says the same. Three things that its short form leaves out and its page 05 has: the offer must be *taken*; "record" is events, prices, balances and end, not the JSON line; and the way from the start document to p is compared by a test, not proved.

**The 550 changes in the digest: right, with one addition.** The runtime compares the digest and refuses (seen: exit 2, no line); then `taken` is false and the theorem is silent. The addition: the order of the list `written` is free too, which single small changes can't reach. Its change gives the same record (seen).

## Ten changes of my own

| Change | Due | Noticed by |
|---|---|---|
| text: `written` names a row twice | `Real` | `Real` |
| text: `written` in the other order | nobody, free by L4 | nobody; the same record |
| text: the sweep begins one cell lower | `Real` | `Real` |
| text: two calls on one line | `Real` | `Real` |
| reader: two columns exchanged in `print` | `Real` | `Real` |
| reader: the comparison of the characters left out | `CText` | `CText` |
| **reader: `plain` lets every sign pass** | somebody | **nobody** |
| statement: without the literals of the offer | `Right` | `Right` |
| statement: exit 0 even at a limit | `Right` | `Right` |
| **statement: a supposition false of every computer** | somebody | **nobody** |

## Verdict of part one

**The theorem says what it claims; its list of suppositions didn't hold of the real computer as it was written.** The mend changes no idea: speak only of texts by the layout and of states to which the text's own lines lead, let a run break off at a limit, and keep a machine with limits in the build. Done first in part two.
