# A form for which one can argue

## What Lean's own replay does, and what not

SOURCE: `Lean/Replay.lean` and `LeanChecker.lean` of 4.34.0; lean4checker is the older name of the same program (INFERENCE
from its text here; its own repository was not read).

| | `leanchecker FILES` | `leanchecker --fresh FILE` |
|---|---|---|
| begins with | the imports of each file, **believed as they lie there** | nothing |
| gives to the kernel | the declarations of this one file | all, Lean's library too |
| order | what a declaration names goes first | the same |
| constructors, computation rules | made anew by the kernel and compared | the same |
| axioms | **not looked at**: any axiom is taken | the same |
| two theorems of one name | the later one is passed over if the statement is the same | sees only the one that Lean kept |
| unsafe and partial declarations | passed over; the kernel then doesn't know them | the same |
| the terms | **as they lie in the file, with the notes that the file made** | **the same** |
| the statement asked for | not its business | not its business |
| paths | from `LEAN_PATH` | the same |

So the idea in the task, everything through the kernel once more from nothing, is right but not enough: `--fresh` passes the
false note with exit 0 (run here, on a file with 1 = 2). The terms themselves have to be made anew.

## The form

~~~
compiled files  --Export.lean-->  plain text  --Judge.lean-->  yes or no, and the statements as the kernel holds them
~~~

*Export* needs no trust. *Judge* opens no compiled file but Lean's own, and:

1. begins with an empty environment;
2. builds each name, level and term from the text with Lean's own constructors, so each note in them is Lean's;
3. gives each declaration to the kernel, on top of those that the kernel has taken; what one needs of Lean's library
   goes through the kernel first, in the same way; a name of Lean's library is refused to everybody else;
4. at once walks from the new declaration down through what the kernel holds, and stops at any axiom but
   Lean's three, whose statements are Lean's since their names are refused to others;
5. at the end writes each listed statement and all under it from what the kernel holds; `fingerprints.py` compares.

## Why nothing false passes (INFERENCE, an argument, not a proof in Lean)

The judge holds one environment. It is empty at first. One function of Lean changes it, `addDeclCore`, with the checking on
(`put` calls it, and Lean's `replay` for the library). So at every moment each constant in it was accepted by the kernel on top of
the ones before: by induction each theorem in it follows from Lean's rules and the axioms in it. Every declaration
of ours is walked down to the axioms when it comes in, in this same environment; so only the three are under it. The
fingerprint is made of the statement in this same environment. **What is proved, what is searched and what is
compared are one object.** The text enters nowhere else, so whatever it says, a lie in it can only lead to a refusal, or
to a true theorem with another fingerprint.

It rests on: Lean's kernel (with its fast arithmetic, and no error in it); the downloaded Lean, whose library also gives the
three axioms their words; `put`, `fetch`, `record` and the comparison, a few hundred lines in all; SHA-256; the machine; and the list of
fingerprints, which means what the person who read the statements knew. It does **not** rest on: compiled files, lake,
the paths, `lakefile.toml`, Export, the order of the files, anything a proof file did to another, the words of the text search, the audit.

What it doesn't say: that the compiled file belongs to the text beside it. That needs `--fresh`. Seen here: after an old
compiled file is put back, `lake build` says "completed successfully", with `--rehash` too. If the old one says something else, the
fingerprint moves; if it says the same with another proof, the theorem is proved all the same.

## What that closes at once

| Condition of page 1 | By |
|---|---|
| K1 to K4, all once-passed cases, holes, skipped kernel, false notes | one environment, terms made anew |
| K3 | constructors and rules are never read from a file at all |
| K5, a changed core definition, a file that calls itself Lean's, an own `Nat` | the library comes from the judge's own Lean; its names are refused |
| A1 to A3 | the walk is in the environment that the kernel made |
| S1 to S3 | the listed statement is printed from there |
| F1 | the shelves now bring the files under them along |
| T1, T2 | text only, an empty folder, no `LEAN…` or `LAKE…` variable, Lean called by its full path |

## The two compared

Mending the old form means at least four more cures (notes in terms, own names of files, files under the shelves, `lake env`), and no
argument at the end. **The better one is the new form**, and it is the one built: [the patch](patch).
