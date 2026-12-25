# Notes on the rules

What came up while writing an evaluator for edition 3 from the pages alone. "Edition" is `compiler/m2/editions/E3/EDITION.md`, "PI" is `reference/ocaml/PROGRAM-INPUT.md`. "The reference" is its behaviour, seen by running it. Its OCaml sources were not read, only its build script `run.py`.

## Where the two disagreed

**A. `a3b-pair` was defined, but the reference did not have it.** When the playground was written, the reference refused all 28 `a3b-pair` files with messages about something else. *Resolved:* the reference has the profile since commit `9485e68`. The playground's evaluator was finished before that and has not been changed since. The first comparison on this profile found no difference.

**B. The activation number of the entry step.** The playground first gave the entry activation 1. The reference records none (`null`) for the entry, and 1 for the steps of its body. The edition says nothing, while `OWNERSHIP.md`, `FUNCTION-HOLDINGS.md` and `CASES-USE-ONCE.md` count the entry's body as activation 0. *Resolved* in favour of the reference. Outcome and prices do not depend on it.

**C. The end of the document.** E3-a asks for one line feed after the JSON and calls its absence invalid. The reference accepts a document with or without it. PI only counts bytes, and E3-a may mean its framing for the compiled image alone. *Resolved:* the playground accepts both (note 1).

No start of either profile gave a different outcome, result or price.

## Where the rules were unclear

The numbers are used in part 4 of `test/results.txt`, where both evaluators agree on every start.

1. **Space around and inside the JSON.** PI lists what the reader accepts and does not mention white space. Both accept space, tab, line feed and carriage return anywhere between the parts, counted in the 8,000,000 bytes.
2. **The limits on walking the pool.** E3-d refers to "A04's three walk bounds". A04 is in `SPEC-A3-R3.md`, which is not in the repository, but its text is also in `descriptor.json`, under `contract`, 34 and 36. E3-a hints at that ("The descriptor's contract keys are line numbers in SPEC-A3-R3.md"); it was missed here until the review of this playground. PI states three limits of 100,000, but for documents with `admission_mode`, which edition 3 forbids. Both apply those: the input and the literals count every path, `builtin_pool` counts each label once and its faults by path.
3. **A built-in choice declared twice.** "Count each built-in redeclaration and each declaration repeating an earlier name separately" can give two faults or three. Both count three: two redeclarations and one repetition.
4. **A label listed twice in `builtin_pool`.** The edition calls it a list of labels and counts faults by path. Both count the faults of that label twice.
5. **Values of a choice that is declared twice.** The edition says such a name gives no "missing name" or "wrong count" fault. For values in the pool it is easy to miss that the case number is still checked against the value's own count. Both do that.
6. **Which names are reserved.** The edition says "Preserve PI's name restrictions" and repeats only some. From PI alone: a parameter may not share the name of *any* site of its definition, though the reason given concerns lets only. A definition or a rule variable may be called `entry`, a site or parameter may not.
7. **Definitions without parameters.** The edition rejects calls without arguments and does not mention the definitions. Both accept such a definition as long as nothing calls it.
8. **One site for both operands.** Allowed for `add`, `sub` and `compare`. `get` also has two operands, but it is not a `prim`, so there it is refused.
9. **The size of an answer when work runs out.** The size is normally measured after work is covered, so a refusal for work may leave it unknown. The edition does not say what the request then contains. Both give the size if the operands' widths already fix it (`SUB.md` calls this "by width") and leave it empty otherwise.
10. **Faults inside a case analysis on `a3a-pair`.** The analysis itself is already one fault there (`missing-operation-row`), so any other fault in it makes two and no report is given. The located reports for branches and rules can only ever appear on `a3b-pair`.

Also unclear, without a start of their own:

11. **The printed form of values.** E3-e points to line numbers of an OCaml file ("REF 5221–46"). The wording is in `CASES-TUPLE-CASE.md`, under Rendering, and the playground follows that.
12. **Sources that are not in the repository.** The edition also rests on `SPEC-A3-R3.md`, `PRICE.md` and `row-audit.json`. Many lines of the first are in `descriptor.json` under `contract` (note 2). Its own text and PI were enough for outcomes and prices.
13. **The schedule.** PI's table allows only the string `no-external-interruption`. Its section on `a3a-pair` and the edition also allow an object. The playground allows both.
14. **Calls in last position.** The edition replaces the activation when a definition calls itself there. That changes no outcome or price, so the playground treats it as any other call, and its list of waiting calls grows where the edition's would not. On edition 4 a call that stands last takes the place of the call that waits, also when it calls another definition, as E4-a allows a compiled program. Then the list names the first of these calls only.

## What the starts do not notice

Faults were planted in `loom.js` one at a time, to see which starts notice them. The ones below pass all the starts named in bold. Parts 3 and 4 of the test catch them.

**`a3a-pair`: all 172 files of E3.** A `get` that reads the field before the right one is not noticed. Neither is an observer that ignores the visit in `selection`, because all 172 select visit 1; an `a3b-pair` file does notice that one.

**`a3b-pair`: all 28 files of E3, the 27 starts in `byte-cases.json` and the first 8 of the reference's suite `a3b`.** The suite has got more starts since then, and the faults were not planted again. In `Two-rules-fit` two rules fit, so the first of the three gaps below is closed there.

- **The order of the rules.** An evaluator that tries the last rule first passes. In these 63 starts no call has arguments that fit more than one rule. The reference's suite `b14` covers the order, but on the older profile `b4-pair`; part 5 of the test runs it on `a3b-pair`.
- **An analysis as an operand** (E3-d, B14). Only `Direct` (`add`) and `ThroughLet` (`sub`) test the refusal. Nothing covers `compare`, `get`, `length`, an operand inside a branch or an else, definitions reached by a call, or where the check ends in a list of rules (after the first rule that takes everything). Nothing shows either that a start with another fault gets its report instead of this refusal.
- **An analysis of a choice with no cases,** which needs neither a branch nor an else.

**Both profiles, the same files and starts.** No start selects the `entry` of a definition other than the top one, which has no price (E3-d).
