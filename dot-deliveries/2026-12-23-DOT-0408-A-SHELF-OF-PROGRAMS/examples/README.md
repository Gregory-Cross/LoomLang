# A shelf of small Loom programs (proposed)

Read one page; predict the mathematical answer; then compare its listed price.
The short page is not always a derivation of the exact tariff. These are resolved
JSON programs for edition 3, not a chosen surface syntax or an accepted
compiler. They are drafts for the owner's decision.

Each directory has a short README, `program.json` (actual graph, literal
catalogue and declared choices), two `input-*.json` files and frozen
`answers.json`. Inputs use `data` and `grant` with W and C.
Small programs use a natural, nested array (tuple), or
`{"case":"option","number":1,"payload":7}`. Certificate examples use
named question and evidence fields; the adapter converts to the exact
input tuple used by the graph. It does not find a certificate.

## Run

Use Python **3.12** and an already-built regular reference evaluator.
See the repository's [build route](../README.md#try-it). You must know
which binary you trust. The historical Linux workshop binary was built
with OCaml 4.14.1, Zarith 1.13, GMP 6.3.0 and m4 1.4.19. Its image SHA-256
is the driver's default. It is not a claim about today's build.
For a different trusted build, supply its exact image SHA-256 from its
build receipt as `--sha256 HASH`; do not just hash an untrusted program.
A mismatch stops before execution. The source examples have historical Linux evidence; this new shelf
has desk-checked inputs/record extraction only, not a new evaluator run.

If the image is unavailable, use the non-executing input check
`python -B examples/run.py all --prepare`. It prints PREPARED_NOT_RUN
and the frozen expectation, not an observed result or price.

From the repository root:

```sh
python -B examples/run.py all --evaluator /path/to/evaluator
python -B examples/run.py 01-add-and-budget --evaluator /path/to/evaluator
```

Windows command from the root (replace both path and digest):
`py -3.12 -B examples/run.py all --evaluator C:\path\evaluator.exe --sha256 HASH`.
The Python driver uses standard-library subprocesses and a portable
file lock; Windows has not been run. An adjacent DLL requirement may
prevent its private image from launching; that is UNKNOWN, not a result.
The Linux child has a 1 GiB address-space limit. On Windows use your
own memory supervisor; this script cannot enforce that memory limit there.
Both use five-second child and 64 MiB stdout/1 MiB stderr stream bounds.
One child at a time; set `--lock` to the team's shared slot if appropriate.
Optionally `--records new-folder` stores the exact starts and streams;
the folder must not already exist.

One result line per input. MATCH compares a complete ordinary answer
and paid work/construction to its frozen expectation. It doesn't prove the
evaluator correct, the program universal, or the current build accepted.
A MATCH can be a *deliberate allowance stop or rejected witness*.
UNKNOWN means no trustworthy comparison. MISMATCH means a completed
observed value or paid pair differs from the frozen expectation.
The driver exits nonzero if any fixed comparison fails. It does not
compare names, formed-value ordinals or raw record bytes.

## Change a number

Copy an input to a new file (for instance `my-input.json`), edit **data**
or a grant, and run:

```sh
python -B examples/run.py 01-add-and-budget --evaluator /path/to/evaluator --input my-input.json
```

Practice (with an evaluator) prints the actual ending and paid pair; it does not compare the
old answer, and it doesn't certify your new claim unless the exact
checker returns its positive conclusion for the stated question.
SHOWN means that certificate was accepted; NOT_SHOWN means the witness
was rejected, not that the property is false. An allowance stop is not
a negative answer. Unknown/capped/refused starts give no claimed result.
Input changes can change the price, result, or admission and may stop.
Don't edit a frozen input or program and expect the old check to pass.
These small examples are not general solvers. Bigger inputs may hit
physical or logical bounds.

## Start here
1. [Addition and its budget](01-add-and-budget/)
2. [Choose the larger](02-larger-number/)
3. [Recursive sum](03-recursive-sum/)
4. [Walk a tuple](04-tuple-sum/)
5. [First matching rule](05-first-rule/)
6. [Check a double](06-double-witness/)
7. [Check a total](07-total-witness/)
8. [Prime proof tree](08-prime-proof-tree/)
9. [Shortest walk](09-shortest-walk/)
10. [Least Pell solution](10-pell-least-solution/)
11. [Planar triangle](11-planar-triangle/)
12. [Polynomial irreducibility](12-irreducible-polynomial/)
13. [Binary code distance](13-code-distance/)

Work and construction are logical charges, not seconds and RAM.
The [edition](../compiler/m2/editions/E3/EDITION.md) and [input format](../reference/ocaml/PROGRAM-INPUT.md)
govern the underlying draft. Source packet links are in SOURCE.md.
