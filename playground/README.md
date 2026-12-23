# Loom playground

A page for stepping through runs of Loom, edition 3. Open `index.html` in a browser. There is nothing to install or build, and the page makes no network requests.

Pick an example or open your own start document. The page shows the program in readable form (its own notation, since Loom has no written syntax yet) and goes forward and back one priced step at a time. For each step it shows the expression, its values, the names in scope, what waits for the answer, the price with its parts, and both allowances before and after. It ends with the result, or with the reason the run stopped. The left and right arrow keys step too, except in the document and in the list of examples.

This is a second evaluator, for looking and learning. It follows edition 3 as of commit `724fd4f`, with the decided rule for names. A formation gets the next number in its run, even when its contents are equal to an earlier value or one supplied by the document. Reading or selecting an existing value keeps its name. The price is unchanged. The labels `canonical` and `hash` of a start must be `K0` and `H0`. The edition's pages and `reference/ocaml` decide: where the page differs from them, the page is wrong until shown otherwise.

| File | Content |
|---|---|
| `loom.js` | The evaluator: document checks, admission, prices, run. Written from the rules, not ported from the OCaml code. All numbers of the language are BigInt. |
| `app.js`, `index.html`, `style.css` | The page. |
| `examples.js` | 17 examples with explanations: 14 on `a3a-pair`, 3 on `a3b-pair`. |
| [RULE-NOTES.md](RULE-NOTES.md) | Where the rules were unclear, and where the two evaluators disagreed. |
| `test/` | The comparison with the reference evaluator, and its output. |

## What worked before the naming change

- Both edition 3 profiles, `a3a-pair` and `a3b-pair` (which adds case analysis and rules), both observers, scheduled interruptions, and the reports for a start that is refused before it runs.
- The playground agrees with the reference evaluator on all 200 files of `compiler/m2/editions/E3` (172 on `a3a-pair`, 28 on `a3b-pair`) and on the 38 starts inside `byte-cases.json`.

## What does not

- Only the public outcome and the priced steps are modelled. The private records (single reads, holds, evidence, `start_context`) are not, and the output is not byte for byte that of the reference.
- Profiles of earlier editions are refused.
- Very long values, programs and step lists are shown shortened. Allowances, and names outside a value, are not.
- "To the end" pauses after 100,000 steps or about two seconds. There is no limit on memory: a program that never ends takes more with each press.
- Invisible characters, blanks other than the space, and characters that turn the writing direction are written out, such as `\u{202e}`. Right-to-left letters are drawn from left to right, so that they cannot move a number.

## Tests

~~~
python3 test/build_reference.py --ocamlopt PATH --out NEW_FOLDER > test/build-results.txt
node test/compare.mjs --reference NEW_FOLDER/evaluator > test/results.txt
~~~

`reference/ocaml/run.py` builds only with a recorded Windows compiler. `build_reference.py` compiles the same locked sources with any OCaml, then checks that the program reproduces the recorded output of every suite in it. A start that ends with exit 2 must give a message and no record, and counts as refused ([output](test/build-results.txt)).

`compare.mjs` needs Node 21 or later ([output](test/results.txt)). Against the reference it runs each start under both observers and compares the outcome, the result, both prices, and for every step its site, its price, both allowances, and the branch or rule taken after it. The names are compared too: those of a step's operands, of the value it gives (at Stage and at Commit), and of the fields of a value it forms. The names in the lines between the events and in the last line are not compared, and neither are the contents of a single step, only the final result. When both refuse a start as a tool error, the script compares the number of faults and prints both messages; their wording differs.

| Part | Compared with | Starts | Result |
|---|---|---|---|
| 1. All `a3a-pair` starts of E3 | reference | 183 | all agree |
| 2. All `a3b-pair` starts of E3, and the starts of edition 3 in the reference's own suite `a3b` | reference | 78 | all agree |
| 3. The page's examples | reference | 17 | all agree |
| 4. Small starts for unclear or little tested rules, for other labels and for names | reference | 63 | all agree |
| 5. Suites `b4`, `b6` and `b14`, rewritten for `a3b-pair` | reference | 122 | all agree |
| 6. All E3 starts, both profiles | the edition's desk predictions | 238 | all agree |
| 7. The `a3b-pair` starts of part 4 | outcomes worked out by hand from the rules | 15 | all agree |
| 8. The starts for names of part 4 | names worked out by hand from the rules | 10 | all agree |

Of the 122 starts in part 5, 56 reach a case analysis or a call of a definition with rules. The others test the rest of the language on this profile, or are refused with a report.

`loom.js` was finished before the reference had `a3b-pair` and was unchanged until this naming patch. For case analysis and rules, only the originals of the starts in part 5 had been compared with the reference until then, on the older profile `b4-pair`. Two details had been taken over from the reference earlier, on `a3a-pair`: the activation number of the entry step, and that the line feed at the end of a document is optional (B and C in [RULE-NOTES.md](RULE-NOTES.md)).

About 5,700 random `a3b-pair` programs, half of them from a generator that also makes mistakes on purpose, ran on both evaluators without a difference. To see that the comparison can fail, 37 faults were planted in `loom.js` one at a time (a wrong price, swapped answers, a refused step that is paid, and so on). Each one made it fail.

Before the naming change, the page was opened from disk in Chromium 1255 (Playwright build). All examples that run were stepped forward and back. Of the 200 E3 files 196 were run to the end and 4 were refused before the start, as they should be. The page requested only its own five files. A script also checked loading, refused files and text, hidden characters, long runs and the arrow keys. In Firefox 161 a script stepped all examples and checked hidden characters, a lone surrogate, a complete long run and the arrow keys. No file was opened there.

**NOT RUN:** Safari and a screen reader. The comparison ran with the recorded Windows build of the reference. The browser checks, the random programs and the planted faults were run by hand and are not in this folder.
