# Loom playground

A page for stepping through runs of Loom, edition 3. Open `index.html` in a browser. There is nothing to install or build, and the page makes no network requests.

Pick an example or open your own start document. The page shows the program in readable form (its own notation, since Loom has no written syntax yet) and goes forward and back one priced step at a time. For each step it shows the expression, its values, the names in scope, what waits for the answer, the price with its parts, and both allowances before and after. It ends with the result, or with the reason the run stopped. The left and right arrow keys step too, except while you type in the document.

| File | Content |
|---|---|
| `loom.js` | The evaluator: document checks, admission, prices, run. Written from the rules, not ported from the OCaml code. All numbers of the language are BigInt. |
| `app.js`, `index.html`, `style.css` | The page. |
| `examples.js` | 17 examples with explanations: 14 on `a3a-pair`, 3 on `a3b-pair`. |
| [RULE-NOTES.md](RULE-NOTES.md) | Where the rules were unclear, and where the two evaluators disagreed. |
| `test/` | The comparison with the reference evaluator, and its output. |

## What works

- Both edition 3 profiles, `a3a-pair` and `a3b-pair` (which adds case analysis and rules), both observers, scheduled interruptions, and the reports for a start that is refused before it runs.
- On `a3a-pair` the playground agrees with the reference evaluator on all 172 files of `compiler/m2/editions/E3` that this profile accepts, and on the 11 starts inside `byte-cases.json`.

## What does not

- `a3b-pair` is **not checked against the reference**, which has no such profile. Three weaker checks stand in for it, see below.
- Only the public outcome and the priced steps are modelled. The private records (single reads, holds, evidence, `start_context`) are not, and the output is not byte for byte that of the reference.
- Profiles of earlier editions are refused.
- Very long values, programs and step lists are shown shortened, with a note. "To the end" pauses after 100,000 steps.

## Tests

~~~
python3 test/build_reference.py --ocamlopt PATH --out NEW_FOLDER > test/build-results.txt
node test/compare.mjs --reference NEW_FOLDER/evaluator > test/results.txt
~~~

`reference/ocaml/run.py` builds only with a recorded Windows compiler. `build_reference.py` compiles the same locked sources with any OCaml, then checks that the program reproduces the recorded output of all 12 suites ([output](test/build-results.txt)).

`compare.mjs` needs Node 21 or later ([output](test/results.txt)). Against the reference it runs each start under both observers and compares the outcome, the result, both prices, and for every step its site, its price and both allowances. The value of a single step is not compared, only the final result. When both refuse a start as a tool error, the script compares the number of faults and prints both messages; their wording differs.

| Part | Compared with | Starts | Result |
|---|---|---|---|
| 1. All `a3a-pair` starts of E3 | reference | 183 | all agree |
| 2. The page's `a3a-pair` examples | reference | 14 | all agree |
| 3. Starts for unclear rules | reference | 29 | all agree |
| 4. All E3 starts, both profiles | the edition's desk predictions | 238 | all agree |
| 5. `b4-pair` starts rewritten for `a3b-pair` | reference, on the original | 122 | 5 differ in one point each, explained in the output |
| 6. Small `a3b-pair` starts | outcomes worked out by hand from the rules | 12 | all agree |

Parts 4 to 6 are the only checks of `a3b-pair`, and none is a run of the reference on that profile. The edition predicts outcomes and amounts, and for 32 starts also the last step. It lists no other steps, so part 4 cannot check them.

To see that the comparison can fail, 33 faults were planted in `loom.js` one at a time (a wrong price, swapped answers, a refused step that is paid, and so on). Ten of them passed at first, all in rules of `a3b-pair`; part 6 was added for those. Now each one is reported.

The page was opened from disk in Chromium 1255 (Playwright build). All examples that run were stepped forward and back. Of the 200 E3 files 196 were run to the end and 4 were refused before the start, as they should be. The page requested only its own five files. In Firefox only the first view was looked at.

**NOT RUN:** Safari, a screen reader, the recorded Windows build of the reference, and the reference on `a3b-pair`. The browser checks and the planted faults were run by hand and are not in this folder.
