# First adversarial reading of viewer.html (0417)

**PROPOSED verdict: RETURN with the small patch `viewer.patch`.** No injection or loading fault was found and no wrong number; the faults are misleading states and texts.
Bindings: author's viewer.html SHA-256 6a83b51462f2…, viewer.patch 88d9030409bd…, corrected.html (rebuilt by the author's make.py) 94aa586dfac6…
SOURCE = seen in headless Chromium 159 or read in a page or file. T = structure lines show "not recorded" in the balance table (finding 3).

## Findings, heaviest first
1. SOURCE. A refused file leaves the older record on screen. Open any invalid UTF-8 or a file over 64 MiB: the label, balances and outcome of the older record stay ("result 3") under "File could not be read". (h28, h50.) Patched: page is emptied, label "Not loaded: name".
2. SOURCE. "No framing or basic continuity warnings" stands beside records whose own amounts contradict each other: event_debit [7,7] where the balance fell otherwise (h08), final cumulative debit [1,1] (h09), final settled [123456,654321] (h10), first event missing (h16), initial altered (h45), observer or batch changing by line (h57), projection a string or an array (h20, h21), byte order mark (h25), CRLF (h26). Patched: three sums, the first balance, shape, mark and CR are checked.
3. SOURCE. The balance table says "not recorded" for every structure line though the line has `available`: Two-rules-fit line 4 records [17,0]. In 30 of 63 E3-family records and 66 of 260 older-batch records. Patched.
4. SOURCE. Names can reorder or hide text. A direction override in an event, site or file name is shown raw (h33, h52), as are zero-width characters (h34) and line breaks (h35). Two Hebrew letters as names make the selection read `[1, "ב", "א"]` instead of definition, occurrence, visit (h59). Patched: such characters are written \uXXXX, text order is fixed left to right.
5. SOURCE. After a file, clicking an example leaves the file control showing the file's name beside the example's data. INFERENCE: choosing that same file again then gives no change event. Patched.
6. SOURCE. A file dropped outside the dashed box is opened by the browser in a new tab (Chromium 159; the viewer itself stayed). INFERENCE: other browsers may replace the page, and a dropped HTML file would run there. Patched: the whole window accepts the drop.
7. SOURCE. A genuine refusal before entry (EDITION.md E3-d: exactly one `pre-entry` line) is called "unrecognised kind … Outcome unavailable" although the line is the outcome. 32 of 260 records. Patched.
8. SOURCE. An ordinary record, which has no sample, gets the heading "Selected sample, not final balance". Patched.
9. SOURCE. Keyboard: choosing a step drops the focus to the page (list is rebuilt); the slider speaks 1 on record 2. Both patched. Left: focus is lost when Next or Previous becomes disabled; arrows do nothing while a button has focus (stated in the report, not on the page).
10. SOURCE. Examples add and compare are stale: line 4 has `interned` twice, which EDITION.md says no line of this edition has. The supplied evaluator gives the same bytes otherwise; the other three examples agree byte for byte. Not patched (examples/ is outside the patch). PROPOSED: recapture both.
11. SOURCE. The policy refuses outside pictures, but with `script-src 'unsafe-inline'` injected inline handlers run. No injection exists today, so textContent is the only guard. PROPOSED: script hashes written by make.py.
12. SOURCE, nits. "Exact parsed record" puts integer-like keys first (h37: "10","2","1" shown 1,2,10); warnings stop at 20 without saying so; above 200 named values the newest are the hidden ones; real B13 records end in `check-reader` or `unpriced-boundary` and are called unrecognised.

## What a lay reader could take for proof
- SOURCE. These pass with no warning also after the patch: altered result (h07), altered sample (h18), last event deleted (h15), altered terminal (h43), look-alike letter (h54), wrong start_context (h29). The patch adds to the page: "This page would not notice a changed result." (sentence added after the 382-record run; four records re-run).
- INFERENCE. The example's program and "Supplied pool" come from a separate document, not from the record; nothing on the page compares them. A pool entry is listed even if the run never reads it.
- INFERENCE. "Historical example" and "Exact parsed record (not a proof)" are fair; the opening paragraph rightly disclaims checking.

## Records
Every row: count, cumulative debit, balance left, projection, named values, first and last raw line, compared with an independent Python reading. "Numbers equal" means all of these agree with the file, altered or not.

| Record | Truth: lines; debit; left | Shown (original) | Warning, original | Warning, corrected |
|---|---|---|---|---|
| h01-cut-line | 3; debit [3, 0]; left [397, 60] | numbers equal | Line 4: unfinished string; stopped reading h | Line 4: unfinished string; stopped reading h |
| h02-cut-run | 18; debit [84, 6]; left [316, 54] | numbers equal; T | No public projection in readable prefix. Out | No public projection in readable prefix. Out |
| h03-no-final-lf | 37; debit [192, 12]; left [208, 48] | numbers equal; T | Final LF absent; record framing may be incom | Final LF absent; record framing may be incom |
| h04-two-runs | 74; debit [192, 12]; left [208, 48] | numbers equal; T | Line 38: record follows public projection | Line 38: record follows public projection |
| h05-two-runs-other-start | 74; debit [192, 12]; left [208, 48] | numbers equal; T | Line 38: different start name (possibly more | Line 38: different batch, start or observer  |
| h06-swap-lines | 37; debit [192, 12]; left [208, 48] | numbers equal; T | Line 19: balances_before differs from preced | Line 19: balances_before differs from preced |
| h07-result-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h08-event-debit-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Line 19: settled is not balances_before less |
| h09-final-debit-altered | 37; debit [1, 1]; left [208, 48] | numbers equal; T | **none** | Line 36: cumulative debit is not the precedi |
| h10-final-settled-altered | 37; debit [192, 12]; left [123456, 654321] | numbers equal; T | **none** | Line 36: settled is not balances_before less |
| h11-mid-settled-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | Line 20: balances_before differs from preced | Line 19: settled is not balances_before less |
| h12-before-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | Line 19: balances_before differs from preced | Line 19: balances_before differs from preced |
| h13-event-twice | 38; debit [192, 12]; left [208, 48] | numbers equal; T | Line 20: balances_before differs from preced | Line 20: balances_before differs from preced |
| h14-event-deleted | 36; debit [192, 12]; left [208, 48] | numbers equal; T | Line 19: balances_before differs from preced | Line 19: balances_before differs from preced |
| h15-last-event-deleted | 36; debit [191, 12]; left [209, 48] | numbers equal; T | **none** | **none** |
| h16-first-event-deleted | 36; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Line 1: first event does not start from the  |
| h17-forged-extra-projection | 38; debit [192, 12]; left [208, 48] | numbers equal; T | Line 38: record follows public projection | Line 38: record follows public projection |
| h18-sample-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h19-projection-missing-member | 37; debit [192, 12]; left [208, 48] | numbers equal; T | Missing projection object | Line 37: Missing projection object |
| h20-projection-string | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Line 37: Missing projection object |
| h21-projection-array | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Line 37: Missing projection object |
| h22-fragments-object | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h23-fragments-nulls | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h24-null-line | 1; debit [1, 0]; left [399, 60] | numbers equal | Line 2: record must be object; stopped readi | Line 2: record must be object; stopped readi |
| h25-bom | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Byte order mark at the start; a record has n |
| h26-crlf | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Carriage return in the text; record lines en |
| h27-blank-line | 1; debit [1, 0]; left [399, 60] | numbers equal | Line 2: invalid value; stopped reading here | Line 2: invalid value; stopped reading here |
| h28-bad-utf8 | nothing readable | old record left | File could not be read: Failed to execute 'd | File could not be read: Failed to execute 'd |
| h29-start-context-wrong | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h30-img-everywhere | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h31-script-everywhere | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h32-attr-everywhere | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h33-bidi | 37; debit [192, 12]; left [208, 48] | hidden/direction marks raw; T | **none** | **none** |
| h34-zero-width | 37; debit [192, 12]; left [208, 48] | hidden/direction marks raw; T | **none** | **none** |
| h35-fake-line-in-name | 37; debit [192, 12]; left [208, 48] | hidden/direction marks raw; T | **none** | **none** |
| h36-proto-keys | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h37-integer-keys | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h38-long-name | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h39-100001-lines | 100000; debit None; left [1, 1] | numbers equal | Line count cap reached | Line count cap reached |
| h40-empty | nothing readable | numbers equal | No public projection in readable prefix. Out | No public projection in readable prefix. Out |
| h41-settled-object | 37; debit [192, 12]; left {'work': 1, 'construction': 2} | numbers equal; T | **none** | **none** |
| h42-visit-object | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h43-terminal-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h44-unknown-kind | 37; debit [192, 12]; left [208, 48] | numbers equal; T | Line 19: unrecognised kind | Line 19: unrecognised kind |
| h45-initial-altered | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Line 1: first event does not start from the  |
| h46-duplicate-key | nothing readable | numbers equal | Line 1: duplicate member visit; stopped read | Line 1: duplicate member visit; stopped read |
| h47-lone-surrogate | nothing readable | numbers equal | Line 1: unpaired surrogate; stopped reading  | Line 1: unpaired surrogate; stopped reading  |
| h48-huge-number | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h49-deep | nothing readable | numbers equal | Line 1: JSON nesting beyond 256; stopped rea | Line 1: JSON nesting beyond 256; stopped rea |
| h50-too-large | nothing readable | old record left | File exceeds 64 MiB cap; not loaded. | File exceeds 64 MiB cap; not loaded. |
| h51-img src=x onerror=alert(1) | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h52-lnosj.detpecca | 37; debit [192, 12]; left [208, 48] | hidden/direction marks raw; T | **none** | **none** |
| h53-settled-null | 37; debit [192, 12]; left None | numbers equal; T | **none** | **none** |
| h54-homoglyph | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h55-parts-null | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h56-publication-odd | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| h57-batch-observer-mixed | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | Line 2: different batch, start or observer ( |
| h58-one-line-three-times | 3; debit [1, 0]; left [399, 60] | numbers equal | Line 2: balances_before differs from precedi | Line 2: balances_before differs from precedi |
| h59-rtl-letters | 37; debit [192, 12]; left [208, 48] | numbers equal; T | **none** | **none** |
| 63 real a3b/a3a/a2 (results, work stop, construction stop, interrupt, unmatched, choice, rules, sharing, calls, both observers) | per record | numbers equal; T in 30 | **none** | **none** |
| 260 real B2, B3, B4, B14 | per record | numbers equal; T in 66; refusal in 32 | only the 32 | **none** |

## Checks seen to fail (mutants.py, one planted fault per copy)
SOURCE. Caught: innerHTML (dialogs, request), the same without policy, policy removed, wrong debit, wrong balance, stale values going back, missing values, shifted table, wrong count, throwing render, numbers through floating point, old record kept, raw control characters, wide pre, pale text. The floating-point fault first got through; check.py now also compares the first raw line. The first drop check also passed wrongly (it watched only the address); it now watches for new tabs.
Passes on both: no dialog, page error or outside request from any record; no throwing render found; no sideways scroll at 360×740 (also with a 1M-character name); text contrast at least 4.5 in light and dark (disabled buttons excluded); tab order follows the page.

## NOT RUN
B8, B15 records (keys not built); a full B13 comparison (27 loaded, only warnings read); Firefox, Safari, a headed browser, real phones, screen readers, zoom, printing; jumps identified as such (the record has no mark for them); files near 64 MiB that are accepted; the author's own tests; the author's frozen hashes after the patch. The evaluator used is main's regular profile: run.py's own staging removes the probe parts from reference/ocaml/src, and the 18 staged files equal the pins of run.py (../build.py).
