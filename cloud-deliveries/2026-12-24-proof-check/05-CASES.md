# The false theorems, kept as tests

`python3 -B checks/false.py` in `reference/lean/E3` (check 6 of the patch): 29 small libraries, each built and judged by itself, about two minutes, no build of the folder needed.
26 hold something false or changed; three are honest and must pass. **29 of 29 judged as they should be** ([log](logs/false.txt)), each for the reason written beside it in the script.

*Today* = the two parts of series/17's check that a proof file can't silence, the search and `leanchecker`, on the same small libraries (run here, [log](logs/today-on-cases.txt)).

## What once passed a check of ours

| Case | Found by | Today | New: refused because |
|---|---|---|---|
| two files prove each other's axiom | drawer-and-guard, after-the-freeze | stopped | the axiom is none of Lean's three |
| past the kernel, in the file that holds the others together | pins-and-plans, after-the-freeze | stopped | the kernel refuses it |
| past the kernel, in a file of another folder | after-the-freeze | stopped, by its name | the kernel refuses it |
| past the kernel in `../E3`, seen from the shelf | drawer-and-guard | **passes the shelf's whole check** | the same case; the shelf's files under it are now read too |
| a file makes the audit quiet, and has an axiom | last-reader | stopped | the axiom is none of Lean's three |
| a missing proof under a name nobody looks at | last-reader | stopped | it rests on `sorryAx` |
| a missing proof behind a second theorem of its name | third-reader | stopped | it rests on `sorryAx` |

Tried by earlier readers and stopped then: a partial definition in a proof, a proof that trusts the compiler, a changed notation or instance. They are among the 29 as well.

## New ones

| Case | Today | New: refused because |
|---|---|---|
| **a false note inside a term** (the kernel believes it): 1 = 2 in one file | **passes; `leanchecker --fresh` too; in the real `E3`, checks 3 and 5 whole** | a term with a hole |
| the same, one file deeper | **passes** | the same |
| **a changed definition of Lean's library**: `Nat.lcm 2 3 = 0` | **passes** | the name is Lean's own |
| **a file that calls itself Lean's own**, `Std.Evil` | **passes** | the kernel refuses it |
| **an own `Nat` in a file without Lean's library**: 0 = 2, since the kernel calculates by the *name* `Nat.add` | **passes** | the name is Lean's own |
| two files that lean on each other, one compiled before the other was there | stopped | nobody has proved it before |
| a computation rule that Lean didn't make | stopped | the kernel refuses what was built on it |
| a compiled file changed by the text of another while it is built | stopped | the kernel refuses it |
| compiled code in the place of a definition | stopped | the axiom of the compiler |
| two statements under one name | stopped | declared twice |
| only a definition has the theorem's name | stopped if the name is asked for | no such theorem |
| the second sort of a block has a name of Lean's | passes; nothing false follows from it alone | the name is Lean's own |
| the second sort of a block has a hole | stopped | it rests on `sorryAx` |
| a false proof under the name and the words of a theorem of Lean's library | NOT RUN | the kernel refuses it |
| a definition under the statement says something else | the fingerprint moves (NOT RUN on this library) | the fingerprint moved |
| a notation, or an instance in another file, gives the signs another meaning | as above | the fingerprint moved |
| an old compiled file beside a new text | as above; `lake build` notices nothing | the fingerprint moved |

How far each reaches: the false note needs one proof file with a command in it, nothing more. The changed library and the file `Std.Evil` need code that writes
files while the folder is built. The own `Nat` can't stand in a folder whose other files use Lean's library, since Lean won't lay the two together (INFERENCE); it is
here for the rule.

**Does each test bite?** A judge that refuses everything fails the three honest cases. One that passes everything fails the 26. And the judge as it was an hour earlier failed
"the second sort of a block has a name of Lean's": it checked only the first name of a block. That gap was mine; I found it by reading it once more.

**A second reader** (a subagent that was asked to break the judge) wrote about 50 hostile texts by hand and fed them to the judge directly: loose variables, universes, false numbers of parameters,
names that print alike, holes behind library constants, texts that end early. **No way to a false theorem.** It found three gaps beside the kernel, mended in the patch: `--under` hid names that look like
those of Lean's helpers; a theorem's name in the audit was cut at `'`; and an honest lemma was refused, since Lean writes the same one into its own library (the third honest case).
Left as they are: a file that imports `Lake` is refused; and a statement whose terms share very much could make the listing endless, which is no pass.
