# EXPECTED — written before opening the author's name list, plan, scripts or inputs
Time: 2026-12-23T10:44:58Z. Read so far: the author's PAGE.md and the first two paragraphs of REPORT.md; PROGRAM-INPUT.md; EDITION.md E3-b to E3-e; json.ml, core.ml, json_in.ml and the string literals and name checks of program.ml. (PAGE.md itself discloses six names: formed, interned, WorkHold and three case ids.)

## What must be true (SOURCE: program.ml)
1. Every name reaches the record only as a JSON string value, as a key of three objects (choices, head_coverage, and the pool map's echo if any), inside a joined text (site, binder, printed value) or in stderr. No evaluator branch on E3 compares a user's name with a word of the record, except: "entry" (refused for sites and parameters, admitted for definitions, choices, labels, handles), "option"/"order"/"truth" (one ground: built-in redeclared), "." (refused in definition, site, parameter and variable names; in a choice also ( ) , and U+27E8/9).
2. Reserved references are arrays, a label is always a string. So a label can never equal ["formed",k]; a label 'formed' or '["formed",1]' can't collide (the second needs a quote, which the reader refuses).
3. A site text <def>.<site> is injective because neither part has a dot: definition "d.a" with site "b" must be refused, and so must definition "d" with site "a.b".
4. A binder text isn't injective: Branch(d,r0,0) and Variable(d,0,b0) are both d.r0.b0. Known: PROGRAM-INPUT.md "Words". Refused only when a local READS that text while both are in scope. If nobody reads it, or if only one is in scope at the read, I expect admission, and possibly two different binders with one text in one record. To run.
5. Outside E3: b4-pair without modes recognises the frozen G28 program by the NAMES d0,p0,n0,n1,n2,ch0; renaming it changes the outcome (documented). B8 prints a natural result as a string. Loops spell counters d.s.x and d.s.y; loops exclude rules, so no clash with a rule variable.
6. The purchase key joins batch and start with "/": ("a/b","c") and ("a","b/c") have one key. Records keep both apart; a tool that indexes by key doesn't.

## Names I'd try (own list)
Reader/format: empty string; one space; name with leading/trailing space; "/", "~", "~0", "~1", "a/b" (JSON pointer in stderr); "." alone, "a.b"; "%s", "%d" (format strings); DEL 0x7f; tab and NUL (refused); U+0085, U+00A0, U+2028, U+FEFF, U+200B, U+202E; escape \n (refused); quote (cannot be written); é in NFC and NFD, both in one program; Cyrillic а beside Latin a; "⟨⟩", "⟨", "(", ")", ",", ";" ; U+2329 and U+3008 (look-alikes of ⟨); full-width dot U+FF0E; 100,000-byte name; U+10FFFF.
Numeric: "0","1","00","-1","1e3","nat:0","nat:5","5" (label "5" holding 7); "true","false","null".
Sites and binders: r0,r1,b0,b1,x,y,turn,result,entry,body,top.
Occurrence word sets: kind, site, definition, occurrence, visit, activation, binder, reference, start, batch, observer, ordinary, linked-exact, entry, W, C, work, construction, axis, stop, failure, held, payload, arguments, choice, count, alternative, choices, head_coverage, all-variable-head, coverage-unestablished, unmatched-call.
Tags: formed, builtin, canonical, natural-zero, none, empty-tuple, option, order, truth, tuple, case, local, literal, call, let, case_of, prim, get, length, add, sub, compare, var, con.
Values: "option.0" "option.0(⟨⟩)" as definition (refused), as label, handle (admitted).
Python/JS readers: "__proto__", "constructor", "toString", "hasOwnProperty" as a choice (a key of an object), "__class__".
Sort order: names whose byte order differs from UTF-16 order (U+FFFF region vs U+10000) as choices, since object keys are sorted by UTF-8 bytes.

## Roles
definition, entry definition, parameter, site (priced / let / analysis), rule variable, choice, pool label (natural, zero, compound, reserved root), handle, batch, start, context strings (program, admission, admission_map, build, canonical, hash), schedule cause, selection triple. I expect the author to have six roles and to miss: rule variable, batch/start, context strings, cause; names used in two roles at once; two names in one program that differ only in normalization.

## Expected of their numbers
2,661 inputs x 2 observers = 5,322; legal 4,914; 402 refusals (dots and marks, built-ins, entry, empty); six "control uses of a built-in". Every record equal to mine byte for byte (deterministic evaluator).
Prices are independent of names; a renamed run has equal paid pairs and shapes; key order inside choices and head_coverage may move.

## RETURN if
a record differs from mine; the comparison is blind (doesn't notice a planted name/word swap); a legal name changes a price or an outcome and it isn't reported; the headline claims more than the six roles of one template; or an input isn't a legal E3 start for a reason not told.
