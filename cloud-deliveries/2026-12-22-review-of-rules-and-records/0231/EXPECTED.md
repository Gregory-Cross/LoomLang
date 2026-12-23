# 0231 · Expected, from the pages alone

Written before the result was opened (only its title and first lines of the verdict were seen). Pages: ED = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md. Everything here is SOURCE (a paraphrase of the cited line) unless marked INFERENCE. Exit codes: document error = tool error = 2, one ground = 0 with one line, several grounds = 2, schedule fault = 2, B14 = 2.

## A. Transport and framing

A01 number of bytes is not a canonical decimal numeral (PI:11). A02 it is above 8,000,000 (PI:11). A03 fewer bytes than stated (PI:11). A04 more bytes (PI:11). A05 hexadecimal argument that is not one (INFERENCE from PI:7). A06 observer neither ordinary nor linked-exact (PI:13). A07 purchase key is not batch/start (PI:13, PI:126, ED:11).
A08 image intake: no LF after 7,999,999 payload bytes, exit 3 (ED:11). A09 image intake: empty; A10 missing LF; A11 trailing data; all exit 2 (ED:11). A08..A11 concern the image, not this evaluator. A12 descriptor binding: absent, extra or changed row, unknown rule, condition, prerequisite or digest (ED:9); not in the document.

## B. Reader

B01 not strict UTF-8 / not a scalar value (PI:19). B02 a byte under 0x20 in a string (PI:19). B03 an escape sequence (PI:19). B04 numeral not canonical: leading zero, sign, fraction, exponent (PI:19). B05 true or false or any other word (PI:19). B06 opener 65 (PI:19). B07 repeated member name (PI:19). B08 missing colon, comma, closer, value (PI:63). B09 trailing input (PI:63). B10 input ends too soon (PI:63).

## C. Shape of the document

C01 unknown member in one of: document, context, descriptors, grant, program, definition, rule, schedule (PI:19, ED:11, ED:120). C02 a required member is absent. C03 wrong form of a value. C04 presence of fixture_key, statement, result_maps, admission_mode, rule_mode, guard_mode, reading (ED:11). C05 conditions or result_check in a definition (ED:11 "guards"). C06 export not b, scope not serial-root (ED:11, PI:28). C07 not exactly one offered handle (PI:33, ED:11). C08 entry not unary (ED:11). C09 entry defined by rules (PI:144, ED:11 "plain"). C10 entry names no definition (INFERENCE). C11 selection is not two strings and a natural, for both observers (ED:11). C12 grant absent, or W or C not a natural (ED:11). C13 builtin_pool absent or not a list of labels, or a label that does not resolve (ED:11, PI:126). C14 forms divmod, loop, a prim operation outside add, sub, compare (ED:11, ED:15). C15 definition with both root and rules or neither (ED:15).

## D. Pool and declarations

D01 pool label unresolved, inside an entry, admissions or literal (ED:13, ED:102 "a dangling mapping is malformed"). D02 cycle (ED:13). D03 two labels with one content (ED:13), also a numeral and a binary natural of one value. D04 binary natural: width zero, wrong width, digit other than 0 and 1, high digit zero, except single zero (ED:13). D05 declared name with one of the six marks (ED:15). D06 count not a natural.

## E. Definitions, scope and tree

E01 empty definition key, site key, parameter or pattern variable name (ED:15, PI:57). E02 a dot in one of them (PI:57). E03 site key or parameter `entry` (ED:15, PI:57). E04 parameter twice in one definition (ED:15). E05 a parameter with the name of a site of its definition (PI:15). E06 child names no site. E07 root or body names no site. E08 a site used by two parents, or by two roots or bodies, or a cycle; exception the two positions of one prim (ED:15). E09 disconnected site (ED:15 "do not prune"). E10 local: names no binder, or one out of scope (initializer, subject, else, another arm, a parameter in a ruled body), or two binders in scope (d.r0.b0 collision) (ED:15, ED:106). E11 call: names no definition; wrong number of arguments; no arguments (ED:15). E12 constructor pattern with more than one child (ED:15). E13 malformed pattern or arm.

## F. Schedule (ED:120-122, PI:153): every one a document error

F01 string other than no-external-interruption. F02 object with other members or missing ones. F03 `after` not one of three. F04 cause not a string. F05 visit zero. F06 unknown definition or occurrence. F07 structural target (let, analysis, entry of a definition that is not the top). F08 "unavailable hook": every priced event has all three hooks, so no case should exist.

## G. Limits

G01 walk of offered and literal roots above 100,000 visits. G02 reserved walk above 100,000 fresh labels. G03 reserved grounds above 100,000 (PI:63, ED:104 "three walk bounds"). These come before the count of grounds (ED:75).

## H. Grounds: 21 cause strings (ED:79-98)

missing-required-grant, visit-zero, unknown-occurrence, structural-selection, unadmitted-handle, built-in-choice-redeclared, duplicate-choice-declaration, choice-descriptor-outside-program, root-case-number-out-of-range, undeclared-choice, case-number-out-of-range, undeclared-analysis-choice, duplicate-branch-number, branch-number-out-of-range, incomplete-case-coverage, empty-rule-definition, rule-head-arity, duplicate-pattern-variable, undeclared-pattern-choice, pattern-alternative-out-of-range, missing-operation-row.
With loci: the two root causes have three loci each, missing-operation-row has two, so 21 + 4 + 1 = 26 cause-and-locus kinds = the 26 lines of BYTE-CASES.md.
H22 another profile name is not an E3 ground (ED:100): unknown-profile is flat and belongs to no E3 route.
Several grounds: exact count, exit 2, no records (ED:108).
Order: document errors (with schedule and walks) before grounds, grounds before B14 (ED:75, 108, 112).

## I. B14 (ED:112)

A live operand of add, sub, compare, get (both) or length that is an analysis, directly or through let bodies. Live = reached from the entry at live sites, rules up to the first all-variable head. Exit 2, no records, also at work zero, also when the observer is ordinary.

## Points where I expect the pages to be unclear

1. Is a schedule fault first, or a pre-entry ground? ED:120 says document error, ED:75 "validate document first": I expect the schedule fault wins, also over several grounds.
2. ED:120 "known priced definition and occurrence" does not need reach. A target in an unreached definition is legal.
3. On a3a-pair a schedule target that is an analysis: document error, not a missing row.
4. ED:77 "Set kind to pre-entry and exit 0": one ground is exit 0.
5. A zero visit with an unknown occurrence, linked-exact: two grounds, exit 2.
6. all-variable head: ED:112 says "all-variable", PI:67 says "all variables distinct"; the two differ only where there is a duplicate variable ground, so no start separates them.

---
## Erratum, appended after the review

The PI line numbers above were counted by eye. Only 32 and 33 are right. Read (above -> right at 9485e68): 7 -> 6, 8 -> 7, 11 -> 10, 13 -> 12, 15 -> 14, 19 -> 18, 28 -> 25, 33 (offered) -> 30, 57 -> 56, 63 -> 68, 67 -> 70, 126 -> 114, 144 -> 128, 153 -> 137. The ED numbers are right. No rule above was changed.
