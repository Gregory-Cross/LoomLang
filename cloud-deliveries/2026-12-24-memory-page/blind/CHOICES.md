# Choices made while implementing PAGE.md blind

There are few. Every printed sequence of the page was reproduced; none is left over. The number rules (A-b, A-c, the event table) decided every case I met. Three sentences can be read so that numbers change (N1–N3), but in each another sentence settles it. Six points concern bytes (B1–B6); one of them is a contradiction with E4 (B1). `choices_numbers.py` prints the sequences quoted here.

Notation as on the page: x is 7 unless given, entries are A+g.

## 1. Changes numbers

**N1 · Does the first frame jump to itself?** Words: "No handover from the first frame."
- Reading 1: this speaks only of *handover* in E4's sense, a call of **another** definition. A last-place call of `main` in the entry's own activation is still a jump.
- Reading 2: the first frame gives up its frame to nobody, so that call opens a second open call. The sentence stands shortly after the definition of a jump, without saying which it limits.
- Program: `main(x) = case x of o(v) → main(v) else x`, x = o(7). Reading 1: `1`. Reading 2: `1, 1+3`.
- Taken: 1. The definition of a jump has no exception, and E4 uses "hand over" only for another definition.
- Mend: "A jump of the entry's own activation is a jump like any other. The rule of E4 that the first frame hands nothing over concerns calls of other definitions only, and changes no count."

**N2 · Does a formed dividend count under a division by zero?** A-c: "What wasn't formed counts 0: the start, literals, …, the standing zero in the result of a division of x by zero, **and its dividend reference**."
- Reading 1: the slot adds no cells of its own, but a formed dividend stays alive through it and counts.
- Reading 2: the dividend is in the list of things that count 0, so it counts 0 there, though formed.
- Program: `let d = (x+1) divmod 0 in ⟨⟩`. Reading 1: `1, 1+4, 5+3, 8+1`. Reading 2: `1, 1+4, 5+3, 4+1`.
- Taken: 1, because the next sentence says "its prior identity remains alive through that slot" and A-b gives a slot ownership. The dividend is in the wrong list, though: a reference isn't a thing "that wasn't formed".
- Mend: strike "and its dividend reference"; then "`x divmod 0` forms one tuple of 3 cells. Its second slot owns x: if x was formed, x stays alive and goes on counting."

**N3 · Is `g(y) = y+1` a rule or a root with a parameter?** The examples write both the same way; the notation is never explained. A rule has a parameter *and* a variable (two places), a root only the parameter.
- Program: `main(x) = g(x)`, `g(y) = h(y)`, `h(z) = z`. Root: `1, 1+2, 3+2`. Rule: `1, 1+2, 3+3`.
- Taken: whatever the document says. All printed examples give the same numbers either way (I ran `k(y) = ⟨⟩` and `g(y) = y+1` as both), so no printed number depends on it. A reader who works out a new example from the notation can be wrong by one per open call.
- Mend, under *Examples*: "`f(y) = …` alone is a definition with a root. A definition is by rules if it is written with several lines or with a pattern." The row "variable of a rule … also in a head that is only a variable" then needs an example of its own that says it is a rule.

**Gap in the examples, not in the rules.** No printed example would catch an evaluator that forgets (a) the binder of a *branch* at a call, or (b) the variable of a head that is *only* a variable. I planted both; all page examples still passed. Two that would catch them:
- (a) `case x of o(v) → i(v) else 0`, x = o(7): `1, 1+3`.
- (b) N3 with `g` by a rule: `1, 1+2, 3+3`.

Likewise the only two examples with a waiting operand at a call have one of them, in the innermost construct. For enclosing ones: `⟨x,⟨x,i(x)⟩⟩`: `1, 1+4, 1+3, 4+3`.

## 2. Changes bytes of the record (not in the output of blind.py)

**B1 · `shl.zero` is in the wrong group: a contradiction with E4.** A-d lists as paired "tuple, case, `compare`, `length`, a division by 0 or of a shorter number", and as sized "**every other** operation that forms a value". `shl.zero` forms a value and isn't in the first list, so A-d gives it Quote, WorkCheck, WorkHold, SizePass, LiveCheck. E4-b has it paired: Quote, PairCheck.
- Program: `0 shl x`. Numbers are the same, `1, 1+1`, in both readings. The fragments differ, and at a refusal by L so does `holds_reached`: `[]` or `[[w,0]]`.
- Taken: E4's (paired); A-c/A-d say that E4's classification stays.
- Mend: add "0 shifted left" to the paired row, or name the rows: "`divmod.zero`, `divmod.short`, `shl.zero`".

**B2 · Release after a refused LiveCheck.** "a live work hold is released", and it "stands in `holds_reached` and `holds_released`". Is a fragment `{"pair":[w,0],"phase":"Release"}` written after the LiveCheck fragment? E4 writes one after ConstructionCheck and MEMBERS fills `holds_released` from "the pair of the Release phase", but MEMBERS allows Release only after ConstructionCheck and HostStop.
- Program: `x+1`, L = 1. Fragments end with LiveCheck, or with LiveCheck, Release.
- I would take the second. Mend: "After it stands Release with the pair [w,0], if there was a WorkHold."

**B3 · Order of slot accesses.** A-e.5: "emit its header …, then each outgoing slot access in written order; recurse after each slot." Either slot 1, all of child 1, slot 2, all of child 2; or all slot accesses, then the children.
- Program: `⟨⟨x⟩,x⟩`. First: header, slot 1, header of ⟨x⟩, its slot, payload 7, slot 2. Second: header, slot 1, slot 2, header of ⟨x⟩, ….
- I would take the first ("after each slot", "depth first", and MEMBERS). Mend: "then for each slot in written order its slot access and at once everything that is first visited through it".

**B4 · `failure_argument` on a slot that leads to an already visited value.** "use the one-based position of the root whose walk first visits **the value** on every resulting access". For `k(t, ⟨t⟩)` the slot access of argument 2 to t is an access of the parent (first visited from 2) that obtains t (first visited from 1): 2 or 1. I would take 2. Mend: "every access carries the position of the argument whose walk emits it."

**B5 · `initial`, `available`, `balances_before`.** MEMBERS calls `initial` "the grant", of the form pair. The grant now has three numbers. I read: these stay [W,C], and only `start_context.grant` shows L. The page should say so in one clause.

**B6 · `terminal.stop` for L** has `axis` and `phase` on the page. I read the other members of a refusal (`definition`, `limiting_scope`, `occurrence`, `site`, `visit`) as staying. Likewise `requested` "[w,c]" for a sized row stands in the event's line, while its Quote fragment keeps `[w,null]`. Both follow from "What it doesn't name stays", so this is only a wish for a clause.

## 3. Only hard to read

- *Cell* is used throughout A-c and never defined. "A cell is one unit of construction paid" would do.
- "occurrence-tagged owner (frame, role, written position and reach)": *reach* and *occurrence-tagged* aren't explained. The next sentence (two operand positions are two places) says all that is needed.
- The start of an *open call*: the paragraph *Words* mixes the definition, the build's freedom to hand over frames, the terminal projection and the state of ◇Q2. The two definitions needed to count (open call, jump) are a small part of it.
- "The places of the running activation count 0" beside "open call": after a jump the activation is new and the open call is the same. "The places of the open call that is running" is exact.
- The subject of an analysis is a place (row 2), but no event can stand between its begin and its end, so it never counts. One clause would save the reader the search.
- SOURCE under A-b: "a jump lets go of binders, variables and parameters once its arguments wait". The table says "jump". Before or at the Commit makes no number, since a jump has no LiveCheck; "at its Commit" is plainer.
- A-c, INFERENCE after the open calls ("The retained places are determined by the actual reached path …", "Enumerate the actual multiset at the call"): advice to an implementer that adds no rule.
- A-d, "◇ An event with g > 0 …": the rule of the check, the shl certificate, `shl.zero`, far shr and "no invented machine-word cutoff" are one paragraph, and "It comes after …" at its end is far from the "check" it means.
- PROOF.md and OWNER.md are cited and weren't in my input. Nothing I needed was missing for it.

## 4. Conventions of blind.py that the task, not the page, asked for

- A grant without `L` means no limit. (On the page it is the ground `missing-required-grant`.)
- `events` includes an event stopped `before-quote`, with false. An event stopped at `commit` has true.
- `failure.arguments` are places in the one list of blocks, `failure.definition` the definition called.

Printed numbers that I couldn't reproduce: none.
