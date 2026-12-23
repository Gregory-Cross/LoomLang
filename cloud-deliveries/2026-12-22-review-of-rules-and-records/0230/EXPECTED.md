# EXPECTED (written before reading the arguments of result 0230)

Read so far of the result: file names, title, headline and answers 1-4 of REPORT.md (the first eight lines came up in one listing). Not read: PROOF.md, SEPARATORS.md, FREEZE.md, the models.
Pages at 9485e68. E = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md, M = docs/spec/evaluator/MATCH.md, U = .../UNMATCHED.md, A = .../ANALYSIS.md, C = .../CALL.md, D = docs/design/DESIGN.md.

## What the pages demand of a plan for rules and selection
Each item: demand (SOURCE), then the fault a builder makes by forgetting it (INFERENCE).

1. Pay, then try. The ruled call costs (1,0) once and pays before any head is read (E:69, U "Price and propagation", PI "A call of a definition by rules"). Fault: match first and find the failure free.
2. Refused ruled call: record `unreached`, no matcher line, no failure (E:69, PI same). A stop by the host at before-quote, hold or commit at a ruled call: NO matcher line at all, also after Commit (E:122). Fault: `unreached` at a host stop, or matching after a Commit stop.
3. Heads in written order, each over the whole vector, positions from one, depth from zero (E:69). A later position may fail after an earlier one has bound: discard the tentative bindings, retry the next head on the ORIGINAL vector from position one (M "Patterns", E:69). Fault: move or overwrite parameters while binding.
4. Kind and full tag (choice name AND count and number) before the slot is read (E:69, M). Same number under another choice misses. Same choice and number go on.
5. `[]` child: payload must BE the empty tuple (M, E:69, PI pattern table). case a.0(7) misses `a.0`. Fault: test only the tag.
6. A variable binds any value, also none and also a natural; no header read (M).
7. First complete match only; its variables get holders in the order of the head, after the rule-selection line (PI a3b clause). A variable read pays (1,0) each time. Unused variables cost no work but need a holder and its release.
8. A bare none argument: legal; keeps origin; has a supplying payment for the quote (E:65, PI). The variable bound to it has `argument_origin` beside `argument_paid_event`.
9. No match: the paid call stays, failure = nearest call's definition and ALL arguments in order incl. duplicates and incl. the parts an earlier head had bound tentatively; held = [] (U, E:69). No debit. Passes every let, field, payload, subject, argument, operand (E:69, U last section). Later siblings and enclosing quotes unreached.
10. NO cut line for open subjects at a failure; a real cut writes one cut per open subject, inside out (E:69, E:128). A refused ruled call under open subjects writes `unreached` AND the cuts.
11. A jump: self call in whole-result position, through root/rule body, let bodies, arms and else (E:71, D:1497). NOT from a let initializer, call argument, subject, field, payload, operand. Pays 1 each time, evaluates all arguments first, before replacing anything. After a jump in a RULED definition the heads are tried again from rule 0 on the new vector: the jump goes to the matcher, not to the body of the present rule (E:69 "Try ordered complete heads from zero each activation").
12. A failure after a jump names the latest incoming vector, not the vector of the first call; a return goes to the creator (E:71). In the record, the return's paid witness for an enclosing quote is the original caller-site Commit "even through jumps" (E:65).
13. Order at the jump: stage all arguments, release nested binders, then parameters in reverse, check all moves before the first write (E:71). At a ruled definition the "parameters" are the vector plus the head's variables, and new arguments may be parts of the old vector, so the new holders are taken before the old are let go.
14. Case analysis: mapped arm, else for the same choice only, bare none for outside, else NOT run there (A step 2, E:67). A second choice with the same count and number is outside. An arm in the written order need not be in ordinal order; binder is by written position b<i> (E:67). Slot is read only on a mapped arm.
15. Analysis: subject once; select line before the effect; subject released after the binder is taken (E:67).
16. B14 (E:112): live bodies are those through the first all-variable head INCLUSIVE; a prim operand that is an analysis, through let bodies, in such a body refuses the whole start with exit 2. In a body after the first all-variable head it does not. Not through calls. Exists even with W = 0. The plan's "reached definitions" include callee of calls in dead arms.
17. Admission: heads resolved in dead rules too; empty rules, arity, repeated variables, unknown choice, number out of range each a ground (E:93-97, 104-106). Entry cannot be ruled (E: "one plain unary entry").
18. A call of a ruled definition that itself calls ordinary: depth +1; visits run-wide.

## Candidate for "the case a builder easily forgets" (my order, before reading)
(a) 11/12: the jump back to head zero with the latest vector for the failure and the old creator for the return. A plain-definition jump goes to the start of the body with parameters replaced; reuse of that code for rules goes to the wrong label or reports the wrong vector.
(b) 13: jump arguments that are parts of the old vector.
(c) 5 and 9 together: a later head after a partly bound earlier head; failure keeps the original vector.
(d) 2 and 10: `unreached` and cuts are three different endings (failure, refusal, host stop).
(e) 14: outside skips else.

## Expected prices of small starts (to be run)
- d(p)= f(p), f by rule [var x] -> x: entry, local, call, local = (4,0).
- failure d(p)=f(p): (3,0) as E:134 Fail.
- Ruled countdown with n case layers S^n(Z): entry 1, read 1, first call 1, each layer 1 read + 1 call, then base body b: 3 + 2n + b.

## Proof: what a simulation has to have
- one relation between interpreter state and plan state including: position, environment, continuation (creator), latest vector, visits, prefix; both directions or determinism of both sides; a measure for the silent steps (matching, selection, outside, returns), as a run of silent steps must be finite; divergence covered by payment (each jump pays at least 1, so W bounds jumps).
- plan size: if the continuation is shared (a join), linear in the source; if copied into every arm, product/exponential for nested selections. A formula must count head tests, positions, nested depth and the failure exits.
- An exponential family: k selections in sequence with the continuation copied: about 2^k copies, against about c*k with a join.

# Appended after reading the result
- Two of my own first answers were wrong, not the evaluator: in the swap case I counted two jumps too few, and I wrote a natural in a failure as a text (E:116 prints it as a number).
- I had expected items 11 and 12 to be about the vector and the creator only. The evaluator showed a third thing: the activation that the jump ends stays in the records after the jump.
