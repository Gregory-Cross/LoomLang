# Notes on the rules

What came up while writing an evaluator for edition 3 from the pages alone. "Edition" is `compiler/m2/editions/E3/EDITION.md`, "PI" is `reference/ocaml/PROGRAM-INPUT.md`. "The reference" is its behaviour, seen by running it. Its OCaml sources were not read, only its build script `run.py`.

## Where the two disagreed

**A. `a3b-pair` is defined, but the reference does not have it.** The edition gives both profiles in full. The reference refuses all 28 `a3b-pair` files with messages about something else: "missing member fixture_key" (20) and "unknown B8 primitive" (8). No page says plainly that this profile is still missing. *Open.* The playground follows the edition.

**B. The activation number of the entry step.** The playground first gave the entry activation 1. The reference records none (`null`) for the entry, and 1 for the steps of its body. The edition says nothing, while `OWNERSHIP.md`, `FUNCTION-HOLDINGS.md` and `CASES-USE-ONCE.md` count the entry's body as activation 0. *Resolved* in favour of the reference. Outcome and prices do not depend on it.

**C. The end of the document.** E3-a asks for one line feed after the JSON and calls its absence invalid. The reference accepts a document with or without it. PI only counts bytes, and E3-a may mean its framing for the compiled image alone. *Resolved:* the playground accepts both (note 1).

No start of `a3a-pair` gave a different outcome, result or price.

## Where the rules were unclear

The numbers are used in part 3 of `test/results.txt`, where both evaluators agree on every start.

1. **Space around and inside the JSON.** PI lists what the reader accepts and does not mention white space. Both accept space, tab, line feed and carriage return anywhere between the parts, counted in the 8,000,000 bytes.
2. **The limits on walking the pool.** E3-d refers to "A04's three walk bounds". A04 is in `SPEC-A3-R3.md`, which is not in the repository. PI states three limits of 100,000, but for documents with `admission_mode`, which edition 3 forbids. Both apply those: the input and the literals count every path, `builtin_pool` counts each label once and its faults by path.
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
12. **Sources that are not in the repository.** The edition also rests on `SPEC-A3-R3.md`, `PRICE.md` and `row-audit.json`. Its own text and PI were enough for outcomes and prices.
13. **The schedule.** PI's table allows only the string `no-external-interruption`. Its section on `a3a-pair` and the edition also allow an object. The playground allows both.
14. **Calls in last position.** The edition replaces the activation when a definition calls itself there. That changes no outcome or price, so the playground treats it as any other call, and its list of waiting calls grows where the edition's would not.

## What the E3 files do not notice

Of the faults planted in `loom.js`, two passed all 172 `a3a-pair` files. A `get` that reads the field before the right one is not noticed. Neither is an observer that ignores the visit in `selection`, because all 172 select visit 1. The page's tuple example catches the first, an `a3b-pair` file the second.

On `a3b-pair`, ten planted faults passed all E3 files. Seven are in the check that an operand may not be a case analysis (E3-d, B14): only `Direct` (`add`) and `ThroughLet` (`sub`) test it, so nothing covers `compare`, `get`, `length`, definitions reached by a call, or rules around the first one that takes everything. Two are in patterns without a child, and one is in an analysis of a choice with no cases. Part 6 of the test has a small start for each.
