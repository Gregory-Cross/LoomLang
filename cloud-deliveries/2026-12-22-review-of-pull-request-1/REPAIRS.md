# Repairs asked for in pull request 1

PROPOSED throughout. Lines are those of commit 701ca3dd3d994e5a41907cac6b7246750c526706. "Tried" means that the change was made in a copy outside this branch and `checks/page.cjs` or `compare.mjs` was run on it.

## A. Before the merge

**A1. `a3b-pair` now has a reference. (Tried, all agree.)**
- `test/compare.mjs` 201-204: replace the four lines by
  `part("1b. Every a3b-pair start in compiler/m2/editions/E3", [...onProfile("a3b-pair"), ...offers.filter((o) => o.profile === "a3b-pair")], onReference);`
  Before `console.log("\nTotals\n------")` add a part that runs `ruleCases` (without `expected`) and the three `a3b-pair` examples with `onReference`. Expected: 1b 55 starts and 110 runs, the last part 15 starts and 30 runs, no difference.
- `test/results.txt`, `test/build-results.txt`: make them again on current `main`. There are now 13 suites, the new one is `a3b` with 16 runs.
- `test/build_reference.py` 7 and `README.md` 34: "all 12 suites" becomes "all suites".
- `README.md` 22, 47 and 53, and the table: `a3b-pair` is compared with the reference. Parts 4 to 6 become extra checks.
- `RULE-NOTES.md` 7 (item A): resolved by commit 9485e68. `test/edge-cases.mjs` 5: the reference does run them now.
- `examples.js` 258, 278, 295: drop the sentences that say the example is not checked or cannot be run.

**A2. A new document may open at an old step.** `app.js` 343, `load()`: add `at = 0;` before `begin()`. (Tried.) To see it: example 10, six steps, tick the box, run a document whose selection names no site, untick.

**A3. Text that the page refuses can come back changed and run.** (Tried.)
- `app.js` 350: give the text itself to the evaluator, not its bytes, so that the check in `loom.js` 48 sees a lone surrogate: `const loadText = (about, text) => load(about, text, text);` and in `begin()` (325) `Loom.readStart(typeof source === "string" ? source : Loom.decode(source))`.
- `app.js` 368: when `Loom.decode(bytes)` refuses a file, leave the text box empty instead of filling it with replacement characters. Look at `file.size` before reading: over 8,000,000 there is nothing to read.

**A4. Characters that turn the writing direction can turn numbers round.** A choice name with U+202E makes the result 1234 read 4321. Write invisible and direction characters out before a string enters the page:
  `const visible = (t) => t.replace(/[\p{Cf}\p{Zl}\p{Zp}\p{Cs}\u0080-\u009F]/gu, (c) => "\\u{" + c.codePointAt(0).toString(16) + "}");`
  and use it for every string that goes into `append`, `textContent` or `element()`. The text box keeps the original. Right-to-left letters without such a character need this in `style.css` too: `#run *, #problem *, #about { direction: ltr; unicode-bidi: bidi-override; }` (The first part tried, right-to-left letters NOT RUN.)

**A5. "To the end".** `app.js` 302-306 (tried):
  `const limit = at + JUMP, until = performance.now() + 2000;`
  `while (run.events.length < limit && performance.now() < until && run.next());`
  `goTo(run.outcome ? run.events.length : Math.min(limit, run.events.length));`
  This also mends a run that is already complete but longer than 100,000 steps: today the button stops at step 100,000 without a word. A small program that doubles a number for ever no longer blocks the page for longer and longer. Memory still grows with each press, so a limit on the total size would be better still (NOT RUN).

**A6. Arrow keys.** `app.js` 376-377: leave the example list alone and do not take Shift: `event.shiftKey ||` in the first test, and `["TEXTAREA", "SELECT"].includes(event.target.tagName)` in the second. Today Right in the list steps the run, and at its end loads another example. (Tried.)

**A7. One line in `README.md`:** the page is a second evaluator for looking and learning. The edition's pages and `reference/ocaml` decide; where the page differs, the page is wrong until shown otherwise.

## B. Good to have, may follow later

- Focus is lost when the focused button is disabled (`app.js` 289-290) and after a log button (269). Tried.
- `autocomplete="off"` on `#example`, `#document`, `#linked`, else the browser's Back button shows one example and runs another. Tried by the subagent.
- Allowances and prices are never shortened (`app.js` 220, 264), and names neither; `README.md` 25 says long values are shown "with a note", but a value only gets "…".
- `loom.js` 370 looks through all parameters for each parameter: 100,000 of them take 37 s. A `Set` does it. Tried, no change in any answer.
- A run that ended in a refusal or a failure still says "its value is the result" (`app.js` 168).
- `.current .hole { color: inherit; }`: contrast 3.75 on dark today.
- In the head of `index.html`: `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'">`. The browser then enforces that the page asks for nothing. Tried from disk in Chromium, the page works; other browsers NOT RUN.
- `RULE-NOTES.md`: item 2 and 12, the text of A04 is in `compiler/m2/editions/E3/descriptor.json`, `contract` 34 and 36; item 13, the table line in PI is out of date, the other places agree.
- The twelve starts in `unnoticed/` of this review may be used in the test.
