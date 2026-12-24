# Independent reading: mends, EXACT.md, page patch

Tool = `C/cloud-deliveries/2026-12-24-written-form/tool/loomtext.py` at HEAD (816 lines); old tool = HEAD~1; JS = `d/written-form-two/reader/loomtext.js`. SOURCE = I ran it. INFERENCE = from reading only. All SOURCE unless marked.

## Verdicts

| Part | Verdict |
|---|---|
| mend/1-tool.patch | **GO.** No document changed, no properly laid-out text newly refused. Findings T1-T5 are leftovers of the old tool or places the mend stops short; T6 is new and small |
| mend/2-pages.patch | **GO.** Every new sentence that I ran holds |
| EXACT.md, sections 1-4 | **GO with mends**: 4 sentences false for the tool (E1-E4), 9 open to two readings |
| reader/loomtext.js, playground/1-reader.patch | **GO with mends**: J1 concerns ordinary programs. The patch equals the reader but for 5 comment places |
| playground/2-page.patch | **GO with mends**: one context line has to be fitted for treeA; P1 is speed. No unescaped text found |

## Medium

**J1 / E1. A name of another rule.** Tool 465, 485, 497; JS 597; EXACT 31. The tool forbids an unquoted `let` v, and any arm content v, if v is a variable of ANY rule of the definition, or (contents) one of the parameters `p1`, `p2`, ... EXACT says "a variable of **its** rule" and "that holds here"; JS follows EXACT. So the page runs an ordinary text that the tool refuses (line 3):
```
f(option.1(v)) = v
f(option.0) =
  let v = 1
  v
main(x) = f(x)
```
Contents: `f(option.1(v)) = v` / `f(w) = if w is option.1(v) then v else 1`; and `if b is option.1(p1) then p1` in a definition by rules. In my own drawn texts this was the ONLY difference, and it hit 910 of 7,440. INFERENCE: their own drawing never repeats a name between rules, so "0 different" couldn't show it. To decide: which of the two is meant. Smallest mend: EXACT 31 ("of any rule of the definition; a content neither, nor `p1` ...") and JS 597.

**T1. Two ways across column 1 are still open** (old tool too; EXACT 37 "nothing inside an item does" is false for them). Tool 135-137: `name:` at the end of a line takes an `if`/`case` from column 1. Tool 181-190: after `;` an arm is taken from column 1.
- `main(x) = q:` / `if x = 1 then 2 else 3` : taken and runs (JS: refused, line 1)
- `main(x) = case x; truth.1 -> 1;` / `truth.0 -> 2` : taken (JS: refused, line 1). Same with `else -> 2`.
Mend: ask that token i+2 (135) and the token after `;` (181) don't stand first in column 1.

**P1. The page redraws all lines of the text at each step** (`drawLines`, 2-page.patch 50-55). Measured in Chromium per step: 0 remark lines 5 ms, 100: 24, 300: 48, 1,000: 145, 5,000: 604, 20,000: 2,500 ms. The rest of the page has caps (ROWS, SITES); this has none. Mend: build the rows once per text, then change only the cells touched. Not blocking for small programs.

## Small: the tool

- **T2.** `main(entry) = entry` is taken by the tool; the evaluator refuses it without a line (`parameter name "entry"`). The dot was mended (363), this wasn't. JS refuses it, line 1.
- **T3.** A choice whose name has one of `. ( ) , ⟨ ⟩`, e.g. `choice 'a.b' 2`, is taken by tool and JS and refused by the evaluator without a line. Tool 327.
- **T4.** The depth limit covers expressions only, not constants, patterns or chains of constants (259, 266, 402). `a = <<<...1...>>>` 3,000 deep: taken after 7 s. 12,000 deep: RecursionError, which only `main()` catches, and then without a line. Also after 12,000 guards in one block. A caller of `Program(...)` gets the Python exception. JS stops constants and patterns at 250. No other exception turned up.
- **T5.** Constants that double, `a0 = <a1, a1>`, `a1 = <a2, a2>` ...: tool time doubles per line (18 lines 4.4 s, 20 lines 15 s), JS 0.01 s. `resolve` (402) and `written` (413) don't share. Old.
- **T6.** New: `choice c 0` with `case x of c` / `else -> 1` was refused and is now taken (490). The evaluator takes it and answers none. Harmless.
- **T7.** `'compare' = 3` / `a = <compare, 1>` is taken: in a constant only the words of KEYS are reserved, not the operations (282). EXACT 33 says all are. JS refuses, line 2.
- **T8.** After an unbracketed `;` the first arm fixes no column (181-188): `case x; truth.0 -> 1` / `   else -> 2` is taken with `else` at any column further right than the line's indentation. EXACT 40 says "in the same column"; JS refuses, line 3.
- `(x` / `  , x)`: the message "a tuple is written <a, b>" now names the line of `(`, not of the comma (241); JS names the comma's. Better message, other line.

Each new refusal read and tried: zero in front of binary, reserved word before `.1`, `"` in a name, unseen signs, inner part not further right, closed `;`, `then q:if`, `+ - *` too far left, binary inside a value, `input = 5`, reserved constant names, `builtin` and `order of` twice, items breaking off, dot in names, `t.0`. All right as meant. None refuses what WRITE-TEXT promises: all 4 `text` blocks and 2 texts made from its table and bullets are read with the old document.

## Small: the JavaScript reader (tool is right, or EXACT silent)

- **J2.** Empty quoted name: `'' = 5` or `choice '' 2` is read by JS (PIECE, line 31: `*` for `+`); the tool refuses. A stray `''` in a wrong text gives most of the differing lines. EXACT 48 doesn't say that a quoted name isn't empty.
- **J3.** `main(x) = 's':x + s:x`: tool makes one site, JS says taken (`plain`, 452, keeps `quoted` of the label). The same with `is option.1(v)` against `is option.1('v')` inside.
- **J4.** `if x is option.1 then 'body.b0' else 1`: JS reads the unnamed content (489), tool refuses. Also `'body-if1.b0'` once `let 'v'` covers the content v. EXACT 30 "the written name in full" allows both readings.
- **J5.** `f(option.1('a.b')) = 1`: tool and evaluator refuse the dot, JS takes it (463 checks parameters only). EXACT 22 speaks only of sites.
- **J6.** Depth: 250 brackets: tool yes, JS no (249 yes). A `let` in the value of a `let`: JS refuses at line 124 of 247 nested (each counts twice, 84 and 88); the tool takes 250. EXACT 43 doesn't say what counts.
- **J7.** "Hidden" follows the machine's Unicode version, since C includes the unassigned: Python 3.13 (15.1) refuses 9,988 signs that Node 22 (17.0) takes, e.g. `main(x) = x # ` + U+088F. No sign the other way. EXACT 48 should name a version or say "assigned".
- **J8.** A bracket at the start of a line: `main` / `  (x) = x`, `f(option.1` / `  (v)) = v`, `a = option.1` / `  (3)`: tool takes, JS refuses.
- **J9.** Lines of refusals: `case x` with `else -> 2` first and `truth.0 -> 1` after it: tool names the arm, JS the case. `else` / `truth.1 -> 2` without an arrow: tool next line, JS the else (known to the author). `s:x +` / `s:1`: tool line of `+`, JS the second name. Faults in the head of a rule (number of parameters, a name twice): tool after the whole body, JS before it. A second comparison in one `if`, on another line: tool names the first sign, JS the second.

No difference from: `__proto__`, `constructor`, `toString`, `valueOf`, `hasOwnProperty` as parameter, variable, let, content or constant; members `'7'`, `'0'`, `'10'` (order kept); astral names (columns, length 400/401); CR LF, lone CR, CR CR LF, U+2028, U+0085, U+001C, VT, nbsp, BOM; `²`, `٣`; 9007199254740993, numbers of 5,000 to 1,000,000 digits.

## EXACT.md, sentence by sentence (sections 1-4)

**False for the tool as it is**
- E1, line 31: J1 above.
- E2, line 37 "nothing inside an item does": T1.
- E3, line 40 "Further arms begin lines in the same column": T8, if the first arm stood behind `;`.
- E4, line 42 "`(` of a call or a case ... never begin a line": both readers take an arm `option.1` / `     (v) -> 1`; the tool also heads, patterns and constants (J8). True for expressions.
- (line 33, reserved operations: T7, a fault of the tool.)

**Two readings**
1. 30: is `'body.b0'` a name if the arm names no content, or if a let covers it? (J4)
2. 31: does "parameter ... that holds here" include `p1` of a definition by rules? (J1)
3. 22: do the bans on dot, empty name and `entry` hold for parameters, variables, definitions, choices? `main(entry)` splits the readers; `f(option.0, entry)` is fine for both and for the evaluator.
4. 22: "the same expression": do quotes around names count? (J3) In the tool they count for words and lets, not for labels, contents, calls or `const`.
5. 43: what counts as a part, with what limit for constants and patterns? (J6, T4)
6. 48: which Unicode version (J7); may a quoted name be empty (J2); "digits" should say 0-9.
7. 42/44: `(` after the name of a definition, in patterns and constants (J8).
8. 30: "in this order: ... else a constant. If it is both, it is refused" - the order never decides. Better: "either ... or".
9. 38: "or begins a line": say that a `;` may itself begin a line (both take it).

All other sentences of 1-4 held, among them the table of steps, counting of guards, shared operands, 400/401, `s:x[0]`, numbers of the arms, `c.1` left against `case`/`is` (evaluator: input `option.1(4)` gives ⟨2,1,1⟩), quoted lets, operands, edition 4, `;`, `else`, `if` behind `then`, zeros in front, order of signs before form.

## The page patch

- **Escaping: clean.** No `innerHTML`, `insertAdjacentHTML`, `document.write` in patch or page. Every visitor text goes through `element`/`add` (text nodes, `visible`) or `.value`. Tried `<img onerror>` and `<script>` as remark, site, choice, parameter, constant, definition, start, bare text and file name: 0 elements made, 0 dialogs.
- **treeA: 1-reader applies. 2-page doesn't**; only the first piece of `index.html` fails (six of `app.js` move by 13 lines). Fit: patch line 126, `position]</code> <code>["length"` becomes `position]</code> and <code>["length"`. With that one word it applies; their `visit.cjs` passes 10 of 10 on it, `edition4.mjs` too (both the author's evidence).
- Sums of the lines after each of 48 steps are the same forward and back; the end agrees with the page's own total.
- P2, small: after a refused text, a click on "Also report the price ..." replaces "Line 1: ..." by "This start document cannot be run. line 1, column 1: expected an object ...", since the source is then the empty text.
- P3, note: BOM files are refused with "Line 1: a hidden sign, U+FEFF"; same as the tool.

## Ran

- Both mends applied to HEAD~1: byte-equal to HEAD. 1-reader.patch against reader: 656/657 lines, comments only.
- 42 `.loom` files, old/new/JS: 41 same document three times, 1 (`wish/check.loom`, a wish) refused by all at the same line.
- By hand: some 90 texts (t1), 443 (t2: section 1-2 and reserved words in 19 places), 219 (t3: 3-4), 210 names in 10 places against the evaluator (t6).
- Own generator, laid out as the page shows: 7,440 texts, old against new: 3,538 same document, 0 other documents, 0 newly refused. JS same but for 910, all J1.
- With J1 mended in a scratch copy of the reader (`r4/variant.js`): the first 6,365 of the same texts again, all same. Damaged, 3 x 50 s: 72,048 texts; tool and JS never gave two different documents; 343 with another result or line. I looked at the smallest text of each kind, not at each one: J2, J5, J8, J9, T1, T8. Python exceptions 0 there. Old against new on damaged texts: never two documents.
- Way back (document to text): 504 documents, exact and `--plain`: text as from the old tool, and back the same.
- All code points for "hidden" (no surrogates).

## NOT RUN

Author's checks (`compare.py`, `look_alikes.py`, `selftest.js`, `run.sh`); sections 5-7 of EXACT but for lines met on the way; `price`/`paid`; Firefox, Safari, telephone; surrogates; the base 65096fde that the page patch names; treeA's `compare.mjs`; the work of small loops but for one (111 work, 10 construction a round, as the page says).

Scripts: `r4/h.py`, `t1..t6.py`, `g.py`, `run1.py`, `run2.py`, `rt.py`, `cp.py`, `xss.cjs`, `sp.cjs`; fitted patch `r4/fitted.patch`.
