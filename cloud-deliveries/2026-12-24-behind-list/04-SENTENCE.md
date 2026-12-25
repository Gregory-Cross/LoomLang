# The sentence for the public page of examples/

> For 03, 06, 08, 10 and 13 this is proved from the bytes of the file that is run, which `--records` keeps: a yes, by the written rules, is true of the numbers in that file.

**Right?** Yes, as mathematics (SOURCE: `sum_any`, `double_any`, `prime_any`, `pell_any`, `code_any`, read here), but for two words. 03 returns a number and never a yes. And "proved from the bytes" holds of a file that carries the program unchanged; `run.py` writes only such files.

**Plain enough? No.** A subagent that was told to know nothing of Loom read it at its place (a language model, with this repository's rules in its session, so "knows nothing" is only nearly true):

| Words | What it believed |
|---|---|
| "this" | couldn't tell; it follows "The other two are not proved" and could mean those two, the very opposite |
| "the file that is run" | `run.py`, the file in `examples/`, or a made one: "I don't know" |
| "03, 06" | "confused me": the heading says 08 to 13, and these two have no `shown` |
| "the written rules" | "I don't know where they are" |
| what is proved | right in the end: the rules on that file, not the answer on the screen, not the evaluator |

A second one read a first form of mine. It named the right file at once and sorted all five statements rightly into proved and not proved, but stumbled on "the proof begins at the file", on "ends in the yes" (its screen said `shown`), and didn't know how to look for its numbers. All three are changed below; **nobody has read the last form.**

**And I looked** at what "open the file and look" asks of a visitor: 29,726 letters in one line for program 08. The number 7 stands there as `"shelf_input_12":7`. So the text says where.

## My wording, PROPOSED

As a paragraph of its own behind the list of `shown`, `not shown`, `nothing shown` in `examples/README.md`:

> For programs 08, 10 and 13 [more is proved](https://github.com/Gregory-Cross/LoomLang/tree/main/reference/lean/E4-shelf), about the very file that is run. `run.py` writes the program and your question into one file and hands it to the evaluator, the software that carries the program out. With `--records FOLDER` behind your command you keep that file.
>
> - *Proved:* if Loom's written rules, followed exactly on that file, give the answer that is shown as `shown`, then the claim is true of the numbers in that file.
> - *Not proved:* that these numbers are the ones you asked about (in the file they stand under names that begin with `shelf_input`), and that the evaluator follows the rules (that is tested).

03 and 06 stay out here: they stand on the page of the proofs, which says it for them.

It is [owner/sentence.patch](owner/sentence.patch), **in no step of the series**: `git apply --index`. It fits when question 3 or 6 of the whole list got a yes (tried: 1,3,4,7 without 23, and all). With neither, the page says "none is proved" two lines above, the patch doesn't fit, and it shouldn't. It may only stand when steps 38 to 42 are in. Its link goes to a page that they change.

## What must still be believed

1. `run.py` wrote the visitor's question into the file. (Look.)
2. The evaluator did what the written rules say. (Compared on thousands of documents, not proved.)
3. Our text of the rules in Lean says what the page of the edition says, both for reading a file (`Written.lean`, 200 lines) and for running it. (Read by language models and compared; by no person.)
4. The words of the claim in Lean mean what the visitor means by "prime".
5. Lean's kernel, its three axioms, and the judge that asks it.

The page names 1 and 2, as a visitor can do something about them. 3 to 5 stand on the page of the proofs.
