# Review of 0349, "what others have done"

**Verdict: PASS WITH NITS, after `0349-corrections.patch`.** I found no claim of priority, proof or full verification for Loom. The delivery can go into the repository as an evidence folder once corrected. **It should not be shown to strangers as it stands**: it is dense, uses labels such as L04 and E3-c without explanation, and leaves out the closest neighbours. A one-page text for strangers still has to be written.

The delivery is a table of 17 outside works, a comparison with edition 3, five proposals, and an audit by a second reader of the same delivery. Its START and END stamps are under four minutes apart.

**My coverage falls short of the card.** It asks for ten cited sources opened. The hosts of all cited links are blocked in this session, for the shell and for page fetching. I read the official source text of **eight** cited works in their public GitHub repositories, and related official material for **three** more (L02, L10, L14), but not those papers. The rest are NOT OPENED.

## Findings, by weight

1. **The audit says a correction was made everywhere, and it was not.** REPORT.md: "All audit corrections applied". The audit moved the Ethereum fee schedule from §6 to §5. COMPARISON.md, first row of the neighbours table, still says "Ethereum Yellow Paper Shanghai §6". The Yellow Paper's source has the sentence in "Gas and Payment", which is §5. Patched.
2. **The closest proved neighbour is missing: CakeML.** Loom's README says that a compiled program may stop earlier "only for a resource it declares". CakeML proves a statement of that form: the behaviours of the machine code lie in `extend_with_resource_limit'` of the source behaviours. That set adds only runs that end early with `Resource_limit_hit` after a prefix of the output, and adds none for a program that `is_safe_for_space`. Loom has the rule and tests, and no proof. Added.
3. **The Wasmtime comparison omits the point that matters here.** The row on refusal sets Wasmtime's fuel beside Loom's exact refusal. Wasmtime's own page says: "Fuel accounting is not precise when WebAssembly traps." Patched.
4. **The main reason given for proposal 1 is out of date.** The delivery says that the ACL2 proof checker did not yet tie its result to the original formula "at publication". It does not say that this changed. The later ACL2 checker (copyright 2017) returns the formula it proved, can print it, and has a script `cnf_diff.sh` that compares it with the input. Patched.
5. **Proposals 3 and 5 partly exist in Loom already.** The author states that only README.md and EDITION.md were read.
   - `compiler/m2/development/e3_stops.py` stops each reached visit at the three boundaries. `stream_compare.py` separates agreement, incomplete and mismatch.
   - `playground/README.md` reports a second evaluator that agrees with the reference on 200 files and 38 further starts, with 37 planted faults found. That is its author's evidence. It also says that its output "is not byte for byte that of the reference".
6. **RISC Zero does count steps.** TABLE.md L16 says only that the receipt pages prescribe no pair meter. The guide of the same version says "Most RISC-V operations take exactly one cycle", and the host can set a session limit in cycles. Patched.
7. **"Multiple independent kernels" (L11) is too strong.** The Lean manual calls them "independently implemented", but describes con-ron as "a port of" con-leche and lean4lean as "a port of the official kernel". This matters to Loom, which also wants two evaluators. Patched.
8. **A heading that does not exist.** COMPARISON.md cites README "Current state". The heading is "Status". Patched.
9. **Bibliography.** L13 gives the paper's title and year to a library note. L10 names the conference paper but links the "Extended Technical Report". L02, L07 and L17 lack venue or pages. Patched; the pages come from search results.
10. **Loom's standing is incomplete for a stranger.** COMPARISON.md says "partial" but nowhere that "Nothing is proved in Loom" (README, table "Status"). Patched.
11. **"Independent" audit.** REPORT.md and HANDOFF.md use the word for a reader inside the same delivery. It covered TABLE.md only, which is how finding 1 got through. REPORT.md patched.

## The cited sources

| Work and the author's sentence | What the source says | Verdict |
|---|---|---|
| L04 Yellow Paper: "The fee schedule is specified in units of gas" | Same words, "Gas and Payment", commit efc5f9a, Shanghai version | true in TABLE.md; section number false in COMPARISON.md |
| L05 EIP-3155: "The CUT MUST output a `json` object for EACH operation." | Same words. Also "MUST NOT output a line for the `STOP` operation if an error occurred", field order "SHOULD", "optional for clients to implement", status Last Call | true |
| L06 Wasmtime: "Most WebAssembly instructions consume 1 unit of fuel." | Same words, `Store::set_fuel`, 53.0.0-dev | true, but finding 3 |
| L11 Lean: "of_decide_eq_true turns this into a proof of p"; "multiple independent kernels" | First: same words in the documentation of `decide`. Second: see finding 7 | true; imprecise |
| L12 SMT-LIB 2.6: "an `unknown` response that the search was inconclusive" | Same words, going on "because of resource limits, solver incompleteness, or other reasons"; release 2024-09-20; authors right | true |
| L13 hash-consing: "The field `tag` contains a unique integer" | Same words, going on "(for values hash consed with the same table)". The table states that limit | true; bibliography imprecise |
| L15 RFC 8785: "Whitespace between JSON tokens MUST NOT be emitted." | Same words in the authors' last draft, number 17, not the RFC page; sorting by UTF-16 code units; strings RECOMMENDED for larger numbers | true |
| L16 RISC Zero: "The journal contains the public outputs of the computation." | Same words, version 3.0. The fourth form, a fake receipt, "doesn't contain any proof at all" | true; step cost imprecise |
| L02 LRAT: ACL2 binding missing "at publication" | Paper NOT OPENED. ACL2 project README and code read | dated, finding 4 |
| L10 rr | Paper NOT OPENED. The rr README names the linked text as the Extended Technical Report | bibliography imprecise |
| L14 memory model: "Block identifiers are never reused" | Paper NOT OPENED. Today's CompCert `Memtype.v`: `nextblock` "increases by one at each allocation", and "[alloc] never fails" | consistent |

NOT OPENED: L01, L03, L07, L08, L09, L17. The wording of L09 appeared in a search result only. Whether the cited links work could not be tested. Section numbers inside L02, L11 and L12 were not checked.

## Important work that was missing

Opened, and added to TABLE.md by the patch as L18–L22:
- **Ethereum's execution specifications**: an executable reference implementation whose tests make fixtures for the clients. This is the nearest working model of "a reference and others that must match".
- **CakeML**: finding 2.
- **Metamath**: every change is checked by five verifiers "written in different programming languages by different people".
- **WebAssembly**: a reference interpreter and a deterministic profile, which still lets memory growth fail.
- **Unison**: definitions named by a hash of their content. Loom's DESIGN-EXPLAINED.md already names it.

CompCert appears only through its memory model. A page for strangers should also name it as a verified compiler, and name translation validation, which DESIGN-EXPLAINED.md gives as Loom's long-term route. CerCo, a compiler that carries costs back to the source, looks relevant to step prices, but I saw it in search results only. `docs/about/IDEAS.md` already has "Similar ideas elsewhere" under many of its ideas, and a new page should link to it.

## What holds, and how I checked it

- **The hand examples in COMPARISON.md are right.** I ran them on the reference evaluator: 11 checks, all hold, and each of three planted faults fails (RESULTS.md).
  - A: Add(2,3) costs (29,3). One less on each axis gives deficits (1,1), no hold and no payment.
  - B: forming 5 twice pays (29,3) twice and gives one name; only the second is marked interned.
  - C: the two JSON standards order U+E000 and U+10000 differently, and 9007199254740993 does not survive binary64. The author left open whether this can arise in E3. It can: choice names are keys in the record. Patched.
- The sentences on naming, pre-entry reports, unpaid refusals and record bytes agree with EDITION.md, by reading.
- The delivery's hashes: 13 of 13 outputs and 2 of 2 inputs match.
- The statement that no examined passage establishes all of E3 is true but weak. No outside work could meet a list of another project's exact clauses. It should not be read as a sign of novelty, and the author says so.

## The five proposals, in my order

| Order | Proposal | Cost now | Cost later if skipped | First work that depends on it | Leave out |
|---|---|---|---|---|---|
| 1 | **No. 1: a small separate checker that recomputes each paid row of a record** | Small: Add, one refusal, one wrong operand with the right final result | High: evaluator and compiler can share a wrong price or a missing row, and agreement will not show it | The first claim that a record can be checked without trusting its producer | Producer hints, until a row is too dear to recompute |
| 2 | **No. 2: the record format as a page of its own, with a few test records** | Small: E3-e has the rules, the test records are new | Medium: each new implementation finds the byte rules by trial | A second evaluator that writes the record, including no. 5 | JCS itself: its number and key rules differ from E3's |
| 3 | **No. 5: a second evaluator that writes the same bytes** | Medium: the playground gives results, prices and steps, but not the record | Medium: byte equality rests on one reference | Any claim of agreement between independent evaluators | Majority votes; receipts beyond what `run.py` binds |
| 4 | **No. 4: static bounds on the price** | Large: an analysis and a soundness argument | Low: it can be added without changing a rule | A tool that proposes a grant before a run | All of it for now |
| 5 | **No. 3: separate classes for unknown, refusal and transport failure** | Almost nothing: largely there | None, as long as it is kept | None | A new project for it |

**I would take no. 1 first.** It is the cheapest work that tests Loom's own sentence, that a record can be checked. It finds a fault that two agreeing evaluators can share. Include the control from no. 5 in its first version: a wrong input binding with an unchanged final result must fail. The costs are my estimates (INFERENCE).

## Patch

`0349-corrections.patch` changes COMPARISON.md, TABLE.md, REPORT.md and FIVE-THINGS.md of the delivery on the author's branch (a07cd05). Tested with `git apply` on a copy. AGENTS.md forbids editing a delivered folder, so apply it to an `-R1` copy. The digests in OUTPUT_BINDINGS.json must then be made again.

## NOT RUN

Outside software. The nine cited papers and pages not opened (L01, L02, L03, L07, L08, L09, L10, L14, L17). The live pages behind the cited links. Verifiable computation beyond L16. Dedukti: I read the start of its tutorial and did not add it.

## Source snapshots (GitHub, 2026-12-23)

ethereum/yellowpaper efc5f9a1f356, ethereum/EIPs 255a0b123e44, bytecodealliance/wasmtime 02fda6edc6f5, leanprover/reference-manual c78ce786b0df, leanprover/lean4 124876f27375, SMT-LIB/SMT-LIB-2 4191af1908e5, backtracking/ocaml-hashcons 4d10dc7721be, cyberphone/ietf-json-canon 8768614465ca, risc0/risc0 31f6d18c3aac, acl2/acl2 1b00e83dc6c2, rr-debugger/rr 73a7a5931847, AbsInt/CompCert a7ede2047840, CakeML/cakeml 6354c7063b03, ethereum/execution-specs 468aed2e7e5d, metamath/set.mm 414fbc0ee36b, WebAssembly/spec 7296ef2a49f9, unisonweb/unison e9b058fc14c5, Deducteam/Dedukti b828866d2163.
