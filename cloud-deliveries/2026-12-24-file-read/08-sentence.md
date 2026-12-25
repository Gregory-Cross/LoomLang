# 8. The sentence for a user, word by word

The words of the report, SOURCE `file-to-program/REPORT.md`:

> A start document says one program, one input and one allowance, and no other. It is proved that the theorems about the shelf's programs speak of just these, if the reader of edition 4's Lean text takes the document. So for programs 08, 10 and 13: if a run of your document by the rules of edition 4 returns the yes, the claim is true of the numbers that stand in your document.

| Words | |
|---|---|
| "says one program … and no other" | **Not quite.** Proved is *at most one* (`one`), and one if the reader takes the document. The planned interruption is left out |
| "the theorems about the shelf's programs" | **Too wide.** Five programs have such a theorem now, 08, 10 and 13 had one then, 01 for one file. The others have theorems about the program as Lean holds it, not about a file |
| "if the reader … takes the document" | right, and needed. For the shelf's own documents: proved for 01 and 08, seen for the others |
| "your document" | only if it **carries the program unchanged**, down to the order of its parts. This is missing in the sentence |
| "by the rules of edition 4" | the documents that `run.py` writes for these programs ask for **edition 3**. "By the written rules" |
| "returns the yes, the claim is true" | right. For 10 only its `program.json`, no other version in its folder |
| "of the numbers that stand in your document" | right, and the best of it (`∃ s n c, FileSays bytes s ∧ …`) |

**"The file that you run"** has two meanings, and a user will take the wrong one. What stands in `examples/08-prime-proof-tree` and what a user edits is `input-1.json`. What runs is a *start document*, which `run.py` makes of that and of `program.json` and which nobody sees unless `--records FOLDER` keeps it. The theorem speaks of the second.

## For a user, PROPOSED

> `run.py` puts the program and your question together into one file, the start document, and the evaluator runs that; `--records FOLDER` keeps it. For programs 03, 06, 08, 10 and 13 it is proved, in Lean and for every such file that carries the program unchanged: if a run by the written rules ends in the yes, the claim is true of the numbers in this very file.
>
> Not proved: that `run.py` wrote *your* question into it (open the file and look), that the evaluator reads and runs it by these rules (compared on thousands of documents), and that our Lean text says the same rules as the page (read and compared, by programs and language models so far). And you trust Lean.

For 03 "the yes" is a number: what is returned is 1 + … + n for the n in the file.

## For the front page of `examples/`, the shortest true one, PROPOSED

> For 03, 06, 08, 10 and 13 this is proved from the bytes of the file that is run, which `--records` keeps: a yes, by the written rules, is true of the numbers in that file.

Its place: on `examples/README.md` of the whole list, under "What an answer of programs 08 to 13 means", behind "… by the rules as they are written down there." It leans on the two sentences that stand there already: that it isn't proved that `run.py` passed on the question, and that the evaluator ran the program correctly. **Without those two it would claim too much.** The link: `../reference/lean/E4-shelf/README.md#from-the-bytes-of-a-file`.

It is in no patch: the page is the owner's, and the whole list puts it together from marks (`pages/`), so it belongs there, next to question 6. It may only stand once patches 33 to 36 are in.

## What must be believed, whole

1. The 194 lines of `Written.lean` say what the page says. Read by two language models, compared on 18,997 documents that both take. No person has read them.
2. The evaluator does what `Run.lean` says. Compared, not proved.
3. `run.py` wrote the right question.
4. For a named file: the bytes in the theorem are those on the disk; `checks/Audit.lean` compares them.
5. Lean's kernel, its three axioms, and the judge of our proofs ([what is checked](https://github.com/Gregory-Cross/LoomLang/blob/7fe748cb40773a76652beec1d1413e4922264652/cloud-deliveries/2026-12-24-judge-read/07-WHAT-IS-CHECKED.md)).
