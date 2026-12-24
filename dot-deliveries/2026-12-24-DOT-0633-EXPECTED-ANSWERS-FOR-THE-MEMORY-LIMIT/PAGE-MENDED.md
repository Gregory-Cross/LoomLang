# E? · The limit on what is alive — repaired proposal

**Draft for the edition after the seven operations, based on the last E4 page (51e52c94b389fdf40cde6fdafb48a172545858c5, read/EDITION.md). Nothing here is adopted.** DECIDED marks what the owner, the register of decisions or edition 3 (E3) has settled. SOURCE cites E3, INFERENCE follows from the rest. **◇ marks a lean, which nobody has decided.** Before a paragraph, a table or a numbered point it covers all of it, with the points under it. ◇Q1 to ◇Q3 wait for the owner (OWNER.md), the others for the team.

DECIDED · A run has a third limit, on what is alive at one time. It comes in the edition after the seven operations. The unit is the binary digit. Names of dead values are forgotten.

◇ This page adds to the edition before it, that of the seven operations (`a4-pair`). What it doesn't name stays: E4's reader, documents, admission, prices (including the certified shl stop), order, names, matching, failures and planned stops. This is the A/A/A trial for ◇Q1–Q3 below: actual retained logical places, lexical lifetime, and content blocks in this new profile only. Other answers would change these rules and require recomputing the examples; none is adopted. ◇Q4 (when to rebuild older evaluator images) remains open and changes no rule here.

◇ *Words.* A *formed value* is what a committed formation made. It is *alive* while something in A-b *owns* it. A *place* is one owner of the first six rows of A-b. An *open call* lasts from the Commit of the entry, or of a call that isn't a jump, to the return of its value or terminal non-return ending. Logical ownership at terminal projection retains the returned result or unmatched-call arguments until their accesses have been recorded, then ends. No further LiveCheck occurs. A *jump* is a call of the same definition in last place: the root or the body of a rule, and from there the body of a let, a branch or the else (E3-c). It stays in the same open call. A call in last place of *another* definition is an ordinary **logical** call. E4 permits a compiled build to hand a physical frame over at some such calls. For a4-live the build must still account for the same logical open call and suspended owners as the ordinary evaluator (even if the physical storage is reused); otherwise it would change L, not merely implementation. No handover from the first frame. The public manifest of chosen handovers does not alter logical counts. A different Q2 choice could change logical release rules only in a new agreed edition.

*Examples.* `⟨..⟩` is a tuple, `o(..)` is `option.1(..)`. Each entry in an example is A+g (A-c) at one positive-growth check; the first, 0+1, is written 1. The maximum of the passed requests, not necessarily the greatest request made, is `largest_alive`. x is 7 unless given.

## A-a · Domain

◇ One new profile, **a4-live**: `a4-pair` with these changes. `grant` has W, C and L, each a natural, zero included. If one or more are missing, that gives the single ground `missing-required-grant`, counted with all other grounds as in E4-d; it need not be the only ground. A present non-natural member, or an extra member, is a document error. Under other profiles L stays a document error. This grant L is distinct from any division-price member named L = min(a,b) if that separately proposed record field is adopted; it has no effect on the tariff.

## A-b · Owners

◇ An owner takes its place whatever value it has, also one of the start. ◇Q2 A name keeps its value to the end given here, whether or not it is read again.

| ◇ Owner | Begins | Ends | Example |
|---|---|---|---|
| operand, field, payload or argument that waits | its child has given its value | after the Commit of its event, when the result has its owner. An argument becomes a parameter at the Commit of its call | `⟨⟨x⟩,⟨x⟩⟩`: 1, 1+2, 3+2, 5+3 |
| subject of an analysis | the same | at the choice: the payload has its owner first, and an else begins without the subject | `case o(x) of o(p) → ⟨p⟩ else 0`: 1, 1+2, 1+2 |
| parameter, also one that rules hide | Commit of the entry, call or jump | return or jump, not at a match | `k(⟨x⟩)`, `k(y) = ⟨⟩`: 1, 1+2, 3+2, 5+1 |
| variable of a rule, beside its parameter, also in a head that is only a variable | the match | return or jump | `k(x)`, `k(o(v)) = i(v)`, `i(y) = y`, x = o(7): 1, 1+2, 3+3 |
| binder of a let | the initializer has given its value | the body has given its value, or a jump | `⟨let a = ⟨x⟩ in 0, ⟨x⟩⟩`: 1, 1+2, 1+2, 3+3 |
| binder of a branch, also if nothing reads it | the choice | the branch has given its value, or a jump | the second row |
| result | Commit of its event, or the return, let, analysis or read that hands it on | when one of the owners above has it. The entry's stays to the end | – |
| slot of a formed value that is alive | the formation | that value dies | `⟨⟨x⟩,x⟩[0]`: 1, 1+2, 3+3 |
| argument of a call that no rule fits | that Commit | the end of the run | `k(⟨x⟩)`, `k(o(v)) = v`: 1, 1+2, 3+2 |

◇ Every logical place is an occurrence-tagged owner (frame, role, written position and reach). Two operand positions are two places even if they name the same site or value; different rule variables/parameters, including unused or hidden ones, are separate places. A result handoff moves one logical owner into its next role, without an extra temporary place; implementation copies, borrowed references and scratch do not count. During a call check all argument values are still roots, but the argument places are the ones transferred, not retained. A suspended caller's waiting places are fixed at that call Commit; the running frame has no place charge. Logical ownership snapshots, not allocator/GC sequence, govern all counts.

SOURCE · These ends are those of E3-b and E3-c, as extended by E4: results are retained before operands go, a let discharges after its body, a jump lets go of binders, variables and parameters once its arguments wait.

## A-c · The amount

◇ The *live size* **A** is a sum of two: the cells of all formed values alive (*values*), and those of all open calls (*calls*). The *growth* **g** of an event is what it asks to add.

◇ **Values.** A formed value counts once, however many own it, its share of the construction paid: a natural its binary width (zero = one digit when formed), a tuple 1 and 1 for each field, a case 2. Equal contents formed twice count twice.

- `let t = ⟨x,x⟩ in ⟨t,t⟩`: 1, 1+3, 4+3.
◇ What follows from that, and what is formed:

- A comparison forms a case: `x compare x`: 1, 1+2. A written `⟨⟩` is formed: 1, 1+1.
- A division by y > 0 forms three values, named in this order: the quotient, the remainder and a tuple of 3 cells, including when either number equals an earlier value or zero (E4-c). `(x divmod 2)[0]`: 1, 1+6; afterwards only the 2 digits of the quotient stay.
- What wasn't formed counts 0: the start, literals, every none that isn't written, the empty tuple in a comparison, the standing zero in the result of a division of x by zero, and its dividend reference. `divmod(x,0)` forms a new tuple of 3 cells and no other value, with slots to the standing zero and to the original dividend; if the dividend was formed, its prior identity remains alive through that slot. A written tuple ⟨0,x⟩ also forms its tuple, never its literal. A `get` hands on the field itself. `⟨x divmod 0, x[0]⟩`: 1, 1+3, 4+3.

◇Q1 **Open calls.** An open call counts 1, and while it waits for another call 1 more for each place that it keeps. These include whatever waits in it for any unfinished event around the call. The arguments of that call have moved and aren't among them. The places of the running activation count 0.

- `⟨g(x),g(x)⟩`, `g(y) = y+1`, x = 3: 1, 1+2, 3+3, 4+3, 7+3, 7+3.
- One site for both operands, `g(x)+g(x)`: 1, 1+2, 3+3, 4+3, 7+3, 7+4.
- INFERENCE · So what the running call holds doesn't show, and only the text of the program bounds it. `let a = x in let b = x in x`: 1. With `i(x)` as its last part: 1, 1+4.

INFERENCE · The retained places are determined by the actual reached path and logical ownership roles, not just the written call name or a physical frame size. A repeated primitive child can have an extra earlier obtained operand on its second reach. Different rule/branch contexts can hold different places. Enumerate the actual multiset at the call; do not assume a fixed arity-only cost.

| ◇ Event | g |
|---|---|
| any with construction c > 0 | c |
| the entry | 1 |
| a call that isn't a jump, also one that no rule will fit | 1 + the places that the caller keeps |
| any other: a jump, a read, `get`, any wrong kind | 0 |

- A jump: `go(x,x)`, `go(o(v),w) = go(v,⟨v⟩)`, `go(a,z) = z`, x = o(o(7)): 1, 1+2, 3+2, 5+2.

## A-d · The check

◇ An event with g > 0 has a **LiveCheck**, no other has one. It passes if A + g ≤ L. A is taken then, with all operands and arguments still owned, so the values of arguments are in A, but their places aren't in g. This is an added gate only; use the exact final E4 classification and request. Its certified shl work refusal (positive left operand and b >= bits(W)+2) ends before any LiveCheck. shl.zero has its own bounded tariff even for huge shifts; far shr has a header-derived width 1. No invented machine-word cutoff changes a semantic work refusal. It comes after the checks of work and construction have passed and before the full hold:

| ◇ Row | Phases to the check |
|---|---|
| entry, call | Quote, WorkCheck, LiveCheck |
| paired: tuple, case, `compare`, `length`, a division by 0 or of a shorter number | Quote, PairCheck, LiveCheck |
| sized: every other operation that forms a value | Quote, WorkCheck, WorkHold, SizePass (not in the far row of `shr`), the inherited ConstructionCheck if construction is insufficient (then release and stop), otherwise LiveCheck |

◇ If it fails, the run ends there. Nothing is paid or formed, no logical result is published, no call opens, no name is given, and a live work hold is released. E4 explicitly permits size-pass/workspace storage (including product and division scratch) before this check. If a build cannot perform the required sizing, allocation or recording, its outcome is incomplete under E4-e/g, not a LiveCheck refusal. Do not promise that no storage proportional to a result has been used. So work is named first, then construction, then this limit, and a refusal by one of the first two says nothing of L. A stop planned "before-quote" wins over every check. Every refusal wins over one planned at "hold" or "commit".

- `length(⟨x⟩)`: 1, 1+2, 3+1. With L = 3 it is refused at the third, with L = 4 it returns.

## A-e · The record

1. ◇ Every LiveCheck, passed or not, is a fragment. It has `affordable`, `calls`, `deficit`, `growth`, `limit`, `phase`, `values`. `values` + `calls` is A, `growth` g, `limit` L, `deficit` max(0, A+g−L).
2. ◇ A refusal by L has `phase` "LiveCheck", `requested` [w,c], `deficits` [0,0], and in `terminal.stop` `axis` "live" and the same phase. A call by rules is followed by its rule-selection line "unreached", with this phase; E3's DECIDED lists have only "WorkCheck" there and only two axes, and this adds to both. The projection has `{"stop":{"axis":"live"}}`. A released work hold stands in `holds_reached` and `holds_released`.
3. ◇ The public-projection line, when there is one under E4, has `largest_alive`, for both observers and every semantic end: the largest A+g of the checks that passed, also if a stop at "hold" followed, else 0.
4. ◇ A planned stop has no member of its own for L beyond the LiveCheck fragment if that check was reached. A before-quote stop has no LiveCheck. A LiveCheck that passes just before a hold stop contributes its prospective A+g even though no new value was formed. Pre-entry refusal has no public-projection and no largest_alive member. An incomplete physical run is not a semantic end, and no complete projection is manufactured for it.
5. ◇Q3 A result, or the arguments of a failure, are shown as a list, `projection.blocks`, also if it is small. **This replaces, for this profile only, the DECIDED paragraph "Size of the answer" of E3-e ("The projection writes every value in full, a shared part again at each place where it stands, and its accesses do the same"), and in the first DECIDED paragraph of E3-e what it says of repeated paths, of the text of tuples and cases and of their accesses.** The rules:
   - Entries are `["natural",n]`, n a JSON number in decimal of any length, `["tuple",[places]]`, and `["case",choice,count,j,place]`. A *place* counts entries from 0.
   - Each different content stands once. Walk from the result, or from the arguments in order, parts from left to right, and enter each content when its parts are finished.
   - `result` is a place, `arguments` a list of places over one list. No name of a formed value stands there.
   - The accesses walk the value graph from the result, or failure arguments in order, depth first from left to right. On first visiting a semantic reference (including pool/canonical/builtin, not just formed names), emit its header or natural-payload access in E4 MEMBERS shape, then each outgoing slot access in written order; recurse after each slot. A repeated reference emits no second header/payload or its outgoing slots, but every slot of its first visited parent is emitted, including two slots that point to the same reference. Distinct equal-content formed names each get their own access traversal, even when merged in blocks. For failure arguments use the one-based position of the root whose walk first visits the value on every resulting access. This is a proposed precise order and may change Q3 A record bytes from the ambiguous draft; blocks still merge by content, not identity.
   - `⟨⟨x⟩,⟨x⟩⟩`: `[["natural",7],["tuple",[0]],["tuple",[1,1]]]`, `result` 2. A none is `["case","option",2,0,p]`, p the place of `["tuple",[]]`.

## A-f · What follows

Each point is an INFERENCE.

1. Fix W, C, the owner choices, the plan, and every part of the start except L. Let M = largest_alive, and if a LiveCheck failed let F be its request A+g. For a complete semantic run that did not fail LiveCheck, every L' >= M gives the same semantic end, paid events and passed requests; one less than M (if M>0) fails at the first request M. For a run refused by L, every M <= L' < F gives exactly the same semantic refusal prefix; at L' >= F it passes that check, and may end later or fail another one. There is no claim that M bounds a refused run's full demand. These statements compare logical record structure and values modulo the deliberately changed grant L, LiveCheck limit/deficit and derived fields, not byte equality. No statement about host incomplete outcomes. See PROOF.md.
2. When a run reaches the same complete returned result or unmatched-call failure without a grant-induced stop, its unrestricted deterministic path and its passed requests are independent of surplus grants (same choices and schedule); changing W, C or L can otherwise stop it earlier. An end caused by a plan has that plan fixed. Do not infer full demand from a refused run.
3. Between priced events, after a published event's new owners have been counted, new owner references can be acquired (for example a rule variable beside its parameter), but these structural changes cannot add formed values, new logical frames or suspended places. Thus A cannot grow between these post-Commit/checkpoint boundaries. Do not apply this assertion to a transient implementation copy or allocator workspace.
4. Values alone never exceed the construction paid. Calls can: `main(x) = x` pays none and has 1.
5. L is not a number of bytes. Even with content blocks it cannot bound an input or output value that was already present, or all the record accumulated over many events. The source text and running frame have no charge here, and size passes use working storage outside L. A physical memory/storage/time/record cap remains a distinct build limit, with incomplete outcome rather than semantic refusal.
6. The numbers are those of this page, not of a build: one that forms less or lets go earlier still counts what is said here.

◇ Not in this edition: counted loops, memo, changing sequences, handlers. Logical L is separate from real machine storage and E4 build limits. ◇Q4 still needs owner choice on rebuilding older frozen evaluator images; no earlier profile or record changed by this proposed page.

## Proposed clarification after a bounded independent reading (not adopted)

Terminology only: A-b's *owner place* means an occurrence-tagged logical owner. A-e5's *block index* means the numbered entry in the projected content list. These terms refer to different things. They do not change which owner contributes to a suspended logical call or which formed identity contributes cells.

The *first maximum check* means the first positive-growth check of the reference path whose A+g is its maximum; it is a descriptive test-table label, not a new normative record field. For a fixed ordinary path with covering W and C and fixed schedule, use the existing A-f plateau result. At L exactly the largest reached and passed request, the full intended path has that maximum; one unit below fails at the first such request. The public largest_alive is the maximum of the passed requests only, not the failed request. A planned hold stop after a passed check is part of this path even when there was no new formation. A before-quote stop has no such check.

Example: with a two-field formed tuple payload selected from a formed option case, the owner of the payload is acquired at choice and the case header ceases to own it; the tuple stays alive. A two-field result containing that same tuple twice requires requests 1,4,6,7 under A/A/A. The last request is from the one live tuple payload, one logical call and the new two-field tuple. The two slots do not make two formed payload identities. This is an ordinary mathematical example of the proposed semantics.

In the test table, W and C are covering; all prices, projection selection, before-quote/hold/commit schedule grammar and document admission still depend on the exact final E4 sources. The final eight patches in last-lines-four at its named public commit are the intended inherited draft baseline for these proposed examples, not an adopted new edition. No new a4-live reader, wire schema, compiler or physical limit is licensed by this page. Owner Q1–Q3 and Q4 remain open.
