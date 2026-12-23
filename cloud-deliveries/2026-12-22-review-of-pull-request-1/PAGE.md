# Page tests of the Loom playground (Chromium 159.0.8154.112, Playwright build 1243, headless, Linux, 2026-12-23)

SOURCE for what was seen, INFERENCE for causes, PROPOSED for repairs. A subagent ran these tests; the reviewer repeated the main ones with `checks/page.cjs` (list in REPORT.md, part 4). Points marked "Tried" were rerun by the subagent on a repaired copy.
Run: `checks/box.sh FOLDER node test-NAME.cjs [pageFolder]`, with the scripts of `checks/web/` and the folder `playground/` of the pull request inside FOLDER. The severity words are the subagent's; REPORT.md and REPAIRS.md say what is wanted before a merge. Screenshots and the copies are not in this folder.
The repaired copy is not kept; REPAIRS.md has the changes that are wanted. Lines are those of `playground/`.
"Tried" = the same script was rerun on `fixed/` and the problem was gone. My repairs are author evidence, not reviewed.

## 1. Examples: no fault (test-1-examples.cjs, 882 assertions pass)
17 examples; each step forward, back, "To the end", "Start" and by log button: #step, #allowances, highlight and the current log row identical. Parts of the work price add up. Example 13 is refused, as its text says. All 17 texts read against the final state: every number agrees (40-digit number has 40 digits; 33 work, 3 construction; 30 against 40 for the comparisons).
- 1a LOW. After going back, "Steps so far" still lists later steps (up to 100), and the note says "made so far". app.js:255, 270; index.html:63. Repair: heading "Steps made". Not tried.
- 1b LOW. A last step that was refused, or that failed (examples 3, 4, 17), says "Waiting for it: nothing: its value is the result", but there is no value. app.js:168. Repair: when `event.status !== "paid" || run.outcome?.kind === "failure"` write "nothing". Not tried. (Read from the output, no assertion.)

## 2. Keyboard (test-2-keys.cjs)
Tab reaches every enabled control and the program box. Textarea arrows are not taken. Ctrl/Alt/Meta ignored.
- 2a MEDIUM. Example list focused: Left/Right step the run, but at step 0 Left loads the PREVIOUS example and at the end Right loads the NEXT one (example 10, end, Right -> example 11, run lost). app.js:376. Repair: `if (["TEXTAREA", "SELECT"].includes(event.target.tagName)) return;` Tried.
- 2b MEDIUM. Focus falls to BODY when the focused button becomes disabled (Forward / To the end at the end, Back / Start at 0) and after every click, or arrow key, on a log button (rows are redrawn). After a log button, Tab goes to log row 1. app.js:289-290, 269. Repair: end of goTo: refocus the current row's button, or Back/Forward (see REPAIRS.md). Tried.
- 2c LOW. Shift+Left/Right is taken, so a text selection cannot be extended by keyboard. app.js:375. Repair: add `event.shiftKey ||`. Tried.
- 2d MEDIUM. Leave the page and come back with the browser's Back button: the browser refills the form, not the run. Seen: list shows example 5, box ticked, textarea holds example 5, while the page shows and runs example 1 without the selected-step report. app.js:383. Reload is fine. Repair: `autocomplete="off"` on #example, #document, #linked in index.html. Tried.

## 3. Narrow screens and colours (test-3-screen.cjs; shot-*.png looked at)
No page overflow at 320 or 375 px for any example, editor open or closed. The step table (543 px) scrolls inside its box; at 320 px only Step to Work show at first, and long values wrap to 4 to 8 characters per line. Readable.
Text ratios: light 4.74 to 16.13, dark 6.98 to 14.63, bars at least 4.74.
- 3a LOW. Dark: soft text on the mark colour is 3.75 (needs 4.5); used for "…" inside a marked expression. style.css:46 (.hole). Repair: `.current .hole { color: inherit; }`. In `fixed/`; the script compares colour variables only, so it still reports 3.75.
- 3b LOW. The mark is 1.20 (light) / 1.86 (dark) against the card, borders 1.28 to 1.70: the current place is shown by faint colour alone. style.css:25. Repair: `outline: 2px solid var(--work)`. Not tried.

## 4. Long values and long runs (test-4a, 4b, 4c, 4d)
No page overflow for 5,000 and 30,000 digits, 30-character choice, 5,000-character names, 12,001 sites, 60-deep nesting. Shared tuples of 2^40 paths: refused as input (walk limit), built by 40 lets 26 ms to the end. Input of 2^15 paths runs.
a3b recursion: each "To the end" (100,000 steps) 0.12 to 0.34 s; 1,400,005 steps, 570 MB; Back 21 to 43 ms; ticking `linked` reruns 300,000 steps in 0.6 s, 1.4 million in 2.6 to 3.1 s, at the same step.
- 4a MEDIUM. A finished run of 210,005 steps: Start, then "To the end" stops at "Step 100000 of 210005", no hint, no outcome, though all steps are already made. app.js:303-305. Repair: `goTo(run.outcome ? run.events.length : at + JUMP);` Tried.
- 4b HIGH (own documents only). Memory: a 615-byte document that doubles x for ever (`main(x) = main(x + x)`): "To the end" takes 1.2, 2.9, 4.5, 6.5, 8.2 s, memory 166, 560, 1188, 2050, 3146 MB; the 6th press crashes the tab. app.js:283, loom.js:207 (keys keep a second copy as hex). The pause counts steps, not size. Repair: also pause after about 2 s, and stop with a page message past a size budget. NOT TRIED.
- 4c MEDIUM. Freezes over 5 s: 40,000 parameters 5.7 s, 100,000 parameters 37 s (loom.js:370, a search per parameter; repair with a Set, tried: 0.35 s and 0.47 s); 60,000 lets each reading x: To the end 15.1 s (loom.js:820 walks the bindings; time-bounded pause of 4b would cover it, not tried); one number of 7.9 million digits: 5.8 s to load.
- 4d MEDIUM. Allowances are never shortened: a grant of 4,001 digits fills about 5,000 px of page and widens the log beyond use. app.js:220-221, 264. Repair: `digits()` in REPAIRS.md. Tried.
- 4e LOW. Names are not shortened (5,000 characters give a program of 20,026); a definition name of any length is drawn in every row. app.js:113, 115, 147. NOT TRIED.
- 4f LOW. Nesting deeper than 40 draws "…" with no note, and such steps have no highlight. app.js:52. A choice name of emoji is cut in the middle of a character. loom.js:195.

## 5. Wrong input (test-5-wrong.cjs, test-5b-bigfile.cjs)
Empty, spaces, non-JSON, cut off, NUL, wrong profile, missing member, one fault, 30 faults, deep nesting, UTF-16: own message each time, run hidden, keys inert, no exception, next document runs. CRLF runs, pasted or from a file. 8,000,000 bytes accepted, 8,000,001 refused.
- 5a MEDIUM. Stale step: example 10 at step 6, tick `linked`, run a document whose selection names no site (refused), untick: the NEW document opens at "Step 2 of 2", its end. app.js:363 with 343-348 (`at` is not reset). Repair: `at = 0;` in load(). Tried.
- 5b MEDIUM. File with a bad UTF-8 byte is refused, but the textarea is filled with U+FFFD in its place, so "Run this document" then RUNS a different document. app.js:368. Repair: leave the textarea empty (see REPAIRS.md). Tried.
- 5c MEDIUM. A lone surrogate pasted in the textarea is silently replaced by U+FFFD and the document runs; the check at loom.js:48 is never reached. app.js:350. Two different such names are reported as "twice". Repair: pass the text itself, not bytes. Tried: "the text is not valid Unicode".
- 5d MEDIUM. The size limit is tested after reading: 45 MB blocks the page 3.5 s, 100 MB 8.8 s, and all of it goes in the textarea. app.js:368. Repair: test `file.size` first. Tried: under 0.03 s.
- 5e LOW. A file with a byte order mark is refused with "expected an object …", yet "Run this document" then runs it. loom.js:120-122. Repair: a message naming the mark. Message not tried.
- 5f LOW. Choose a file, then an example before it is read: list shows example 5, page shows the file. app.js:367. Repair: a load counter, drop late results. Not tried.
- 5g LOW. An unreadable file (simulated) gives an unhandled exception and no message. app.js:368. Repair: try/catch with problem(). Not tried.

## 6. Hostile input (test-6-hostile.cjs 2,646 assertions pass; test-6b-bidi.cjs)
12 payloads (markup, `</script>`, `javascript:`, `__proto__`, `constructor`, `toString`, `$&`, U+202E, U+200B ...) in batch, start, context, pool labels, handles' values, choices, definitions, sites, parameters, pattern variables, cause, profile, file name; 8 document shapes, pasted and from a file. No element made, no window.pwn, no change to Object.prototype, only the five files requested, one navigation, no storage, cookies or databases, no exception.
- 6a HIGH. U+202E in a name reverses the rest of its line, numbers included. Choice name `c`+U+202E, input 1234: the Result line and the log read `c)4321(1.`. Definition `f`+U+202E with `linked`: "paid 75 work ... 907 work" is seen as "709 ... 57". Also Interrupted, This step, Program. The allowance text and the Work columns are not affected. shot-bidi-outcome.png. app.js:9 and every append; 293, 344. Repair: write invisible and direction characters as `\u{202e}`, and in style.css `#run *, #problem *, #about { direction: ltr; unicode-bidi: bidi-override; }`. Tried.
- 6b LOW. Look-alikes: a definition named `compare` draws exactly like the primitive, a parameter named `5` like the constant 5, U+200B is invisible (the last cured by 6a). app.js:70, 74, 82. Not tried.

## 7. README.md statements
- FALSE: "arrow keys step too, except while you type in the document": see 2a.
- FALSE in part: "Very long values, programs and step lists are shown shortened, with a note": values get only "…", no note; allowances (4d) and names (4e) are not shortened. The program and the step list do have a note.
- INCOMPLETE: "To the end pauses after 100,000 steps": true, but also on a finished run, with no hint (4a).
- TRUE: no network requests, five files only; 17 examples, 14 + 3.

## Planted faults (each made the named test fail)
fault-html (innerHTML): test-6 961 failures, IMG made, pwn set. fault-step (Back goes 2): test-1 "ex 1 step 1 back differs", then times out. fault-fetch: test-6 extra request. fault-wide (.scroll without overflow): test-3 sw=576 at 320 px.

## NOT RUN
Firefox, Safari, Edge, a screen reader, a real phone, zoom, forced colours; right-to-left letters without a control character; README's reference-comparison counts and its 200-file run; an unreadable file on a real disk.
