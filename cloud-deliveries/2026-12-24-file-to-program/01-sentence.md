# 1. The sentence, written before the pieces were opened

Written 2026-12-24T23:58:35Z. I had read the base (main with the eleven patches: its reader `LoomE4/Decode.lean`, a program of the shelf, `examples/run.py`), and of the pieces nothing but their names in the task. All of this is PROPOSED.

**Words.** A *file* is a finite list of bytes. A *document* is a file in the format of a start: it holds a program, an input, an allowance, and labels around them. The *reader* is the function that gives, for a file, either a *start* (program, input, allowance, schedule, names of values) or a refusal. A *written form* of a start is a file that a rule book, separate from the reader, calls a way to write that start.

## What a user wants to be sure of

1. **One program.** This file says this program, and no other.
2. **The same one that I read.** What I see in the file as a person is what the theorem is about.
3. **Nothing passed over.** If the file holds something that the reader doesn't use or takes in an unexpected sense (a member twice, a definition that isn't reached, a name with two meanings), I am told.
4. **No false refusal.** If the file is refused, it really breaks a rule.
5. **All of the start.** Not only the program: the input and the allowance too, since the claim of a page is about a run.
6. **My file.** The theorem names my bytes, not a file like it.

Point 1 alone is worth almost nothing: a reader that is a function gives one start for each file, even if it is wrong. `fun _ => theAnswerProgram` has it too. The worth lies in 2, so in something to compare the reader with, which is not the reader.

## The sentence worth having

> **For every file: the reader gives the start s exactly if the file is a written form of s. No file is a written form of two starts. So whoever checks by eye that the file is written by the rules for s knows which program the theorem speaks of, and needs to know nothing about how the reader works.**

And for one file of the shelf:

> **These bytes are a written form of this program with this input and this allowance; every run of it that the rules allow ends so, and if the answer is "shown", the claim holds.**

The first needs four theorems: the reader is right (what it gives is written in the file), it is complete (what is written, it gives), the rules are unambiguous, and the reader always ends as a function that Lean can see into. The second needs also that Lean's kernel can work out, or check, the reading of one fixed file.

## What would make the sentence hollow

- The rules for written forms are the reader's text once more, line by line. Then "exactly if" is true and tells nobody anything. **Test:** how long are the rules, may a person read them without the reader, and do they say `scope`, `seen`, `state`?
- The rules hold of a **copy** of the reader, and nothing ties the copy to the one that runs.
- The theorem has a premise that nobody checks for a real file: "if the parsing gave this tree", "if the bounds aren't met".
- The file is there as text typed into Lean, and nobody compares it with the file on the disk.
- `native_decide`: then the compiler of Lean is believed as well, and an axiom shows it.

## What would still have to be believed

| Believed | Why no theorem takes it away |
|---|---|
| The rules for written forms say what the page of the edition says | the page is prose |
| A person reads the file by those rules | eyes. White space, look-alike letters (Latin a, Cyrillic а), members in an unusual order: rules can narrow this, not end it |
| The bytes in the theorem are those on the disk | a hash or a comparison outside Lean; and that the disk gives the same bytes tomorrow |
| Lean's kernel, and its three axioms | |
| What runs the program (the evaluator in OCaml with a reader of its own, or a C compiler and a machine) does what the definitions say | tested, not proved |
| `run.py` built the document from `program.json` and the input as the user meant | a file of the shelf isn't a document: a Python script joins two files |

The last row isn't in the task. **A user of the shelf keeps `program.json` and `input-1.json`. The document is made from them by `examples/run.py`.** So even the perfect sentence begins one step after the file that the user keeps, unless the user keeps the start itself (`run.py --prepare` writes it).

## What I expect to find, to be held against me

- The outside pieces prove "reading succeeds exactly if there is a certificate". I expect the certificate to follow the reader closely, so that the *right* half is worth more than the *no other* half.
- The kernel fails on a fixed file through strings (UTF-8 decoding, `String` equality), recursion that isn't structural, or numbers of steps, not through the size of the file.
- The likeliest difference between the two readers lies in what a list of ordinary documents never holds: bytes that aren't UTF-8, control characters, repeated members, numbers with leading zeros or beyond 64 bits, depth at the bound, and two faults at once.
