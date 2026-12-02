# Choices, their identity and admission of case analysis

**SOURCE · Domain.** A *choice* is declared `name has k cases`, its case numbers running from zero below k. A choice's identity is its name and its count together (R01). Every program has three built-in choices it did not write: `order` with 3 cases, `truth` with 2 and `option` with 2 (R02). A *case* `name.j(v)` is one value marked as case j of a choice, holding exactly one value; a case with nothing to hold holds the empty tuple ⟨⟩ (R03, R04). A *case analysis* `case e of a.j(x) => e; .. [else => e]` names one choice a, has *branches* (a case number with a binder and a body) and may have an *else* body (R05, R06). *Admission* is the check of a program, its input and its starting state before the run; a program it refuses has no reached event (R04 and the [trial entry clauses](CASES-ANALYSIS-CHOICE.md#composed-transitions)). A *root* of admission is a place from which a case can reach the run: a literal of the program, the admitted input, or the starting state.

**PROPOSED · Trial boundary.** Use the programs, declarations, pool, complete maps and grants of [case inputs](CASES-ANALYSIS-CHOICE.md). A program's declarations are given as a sequence of (name, count) pairs in written order, so that the same name can be written twice. The analysis and its binding are on [ANALYSIS.md](ANALYSIS.md).

## Resolving a choice

**SOURCE.** A program's own declarations differ in name from each other and from the three built-ins, so `name.j(e)` means one choice: one name, one choice in a program (R04, decided). A declaration does not limit what a case holds, since the evaluator has no sorts (R04).

**PROPOSED · Rule.** Admission collects the declarations, checks that their names are distinct and differ from the built-ins, and resolves every constructor, analysis and branch before entry. Each written choice name resolves to exactly one choice of the program: a built-in, or the one declaration with that name. Admission retains, for each analysis, the resolved choice's identity (its name and count), the map from each branch's case number to its written branch position, and the else target if any. The run uses those retained identities and maps; it does not look a display name up again after the subject is evaluated.
- A validated case belongs to the resolved choice a exactly when its descriptor has a's name and count. Counts and ordinals are naturals. Admission checks the ordinal j against the case's own count k, with 0 ≤ j < k.
- A branch ordinal is local to its resolved choice.
- Names are compared as written. When DESIGN orders values it orders choices by name, shorter first and then byte by byte (R07). That order requires no scan of a display name at dispatch and fixes no byte form here.
- Account once for admission-prepared descriptors and branch maps in the initial state or in the separately bounded bookkeeping that retains them. Dispatch uses these resolved identities and maps. [R08, R09, R10, R01, R04, R07]

## Refused before the run

**SOURCE.** Refused before the run: a constructor, a `case` or a branch that names a choice not declared; a case number not below its count; two branches for one number. Every case in a literal, the input or the starting state is checked against its own name, count and number, to every depth (R04, proposed). Omission of else requires a branch for every case of the choice (R05); else may be left out when every case of the choice has a branch (R11, decided).

**PROPOSED · The sufficient grounds for batch 6.** Admission refuses a start, before any event, when at least one of these grounds holds. Each is a complete condition on the resolved program, its roots or the start's configuration; none depends on which branch a run would take.

| Ground | Source |
|---|---|
| Two declarations of the program have one name | R04, decided |
| A declaration has the name of a built-in choice | R04, decided |
| A constructor, an analysis or a branch names a choice that is neither built in nor declared | R04, proposed |
| A constructor's case number is not below the resolved count | R04, proposed |
| A branch's case number is not below the resolved count of its analysis's choice | R04, proposed |
| Two branches of one analysis have one case number | R04, proposed |
| An analysis has no else, and some case number below the resolved count has no branch | R05; R11, decided |
| A case at any depth of a root has a case number not below its own count | R04, proposed |

The roots here are the program's literals, the admitted input and the starting state. This trial's starting state adds no root: its starting pool holds only the admitted input, the program's literals, the built-in choices and the program's declaration descriptors ([case inputs](CASES-ANALYSIS-CHOICE.md)). A catalogue entry that no root reaches has no effect on admission. A fault in a branch or literal that a run would never reach still refuses the program, since admission reads the whole resolved program and every root.

Constructor admission follows the [case formation clause](CASES-ANALYSIS-CHOICE.md#case-formation). This page supplies the rows for analyses and branches. [R04]

**PROPOSED · Configuration and lookup.** As in batches 2 to 4, two more grounds apply. A start whose grant map lacks W or C is refused as configuration. A start whose offered handle is absent from its complete map is refused at admission of the input. A refused start has no event projection under either observer (see [case inputs](CASES-ANALYSIS-CHOICE.md)).

**PROPOSED · More than one fault.** A start may meet several grounds. Its private refusal record may identify any established ground. A ground that uses a declaration's count requires a unique resolved declaration. An ambiguous name supplies a declaration fault and leaves that count unavailable. Independently established grounds may still be reported.

## A case whose choice the program does not declare

**SOURCE.** R01 makes a choice's identity its name and count, and R04 checks a case in the input against its own name, count and number. R08 refers to an admitted declaration, R09 identifies the starting pool, and R12 leaves the map from outside values to nodes open. None of these says whether an input may carry the descriptor of a choice that the program neither declares nor builds in, with the same name as a declared choice and a different count, or whether every outside value is limited to the program's own choices.

**SOURCE · B6 trial decision.** Claude A chose program-only admission under the owner's delegation. In this trial, an offered choice descriptor must belong to the program's declarations or built-ins. Admission checks the case against its own descriptor as well. Refuse an offered descriptor outside the admitted domain before entry, including a matching name with a different count. The trial decision is revisable. The general policy for admitting outside descriptors remains open.

**PROPOSED · Rejected trial alternative.** Independently admit the outside descriptor, then validate the reachable cases against their own descriptors and check all the other admission and configuration premises. If such a subject is obtained, compare its full identity with the retained choice for Q-Case or Q-CaseNone.

## Price and evidence

**SOURCE · Price and evidence.** Admission precedes execution and charges neither allowance. A pre-entry refusal has no reached-event witness.

| Rule | P1 class | Source |
|---|---|---|
| Distinct declaration names, differing from the built-ins | Adopted rule with its bound scope | R04, decided |
| Identity by name and count; the built-in table | Governing rule, proposed (R13 stand under R04's proposed marker; no separate decided tag) | R13, R04 |
| The refusals before the run, and checking every root to every depth | Governing rule (proposed), applied in this trial | R04; R05 |
| Else omission with full coverage | Adopted rule | R11, decided |
| Resolution before entry and the retained branch map | PROPOSED trial form | R04, R07, R08, R09 |
| An input case of a choice the program does not declare | Program-only for the B6 trial. Independent admission is the rejected alternative. The general domain stays open. | Delegated B6 trial decision and R12, R08, R09, R01, R04 |
| Several faults at one start | No priority is promised. An externally required priority needs the owner. | R04 and the trial's pre-entry rules |

## Governing clauses

**SOURCE.** The following excerpts retain their local standing.

> R05 · | case e of name.j(x) => e; .. [else => e]  -- omission requires a branch for every case of name

> R01 · A program declares its choices, `name has k cases`, the count from zero up; a choice's identity is its name and its count together.

> R04 · A program's own declarations differ in name from each other and from these three, so `name.j(e)` means one choice: one name, one choice in a program. `[decided]`

> R04 · Refused before the run: a constructor, a `case` or a branch that names a choice not declared; a case number not below its count; two branches for one number. Every case in a literal, the input or the starting state is checked against its own name, count and number, to every depth.

> R11 · `else` may be left out when every case of $a$ has a branch. `[decided]`

## Identity of a rooted content defect

In the rooted-content trial that buys defect identity, count one defect for a failed content predicate on one scoped catalogue node. Retain all relevant paths from admitted roots to that failure in a finite recoverable account. Two paths to the same node and the same failed predicate give one defect with both origins. Distinct nodes, distinct failed predicates, and distinct situated placement obligations remain distinct. A catalogue node with no path from an admission root supplies no ground. This equivalence imposes no order on witnessing paths. [Situated obligations](ADMISSION.md) · [Manifest origins](MANIFEST.md)

## Several grounds in a program purchase

The installed program record edition retains its tool diagnostic when several grounds are established. In an edition explicitly purchasing a mixed report, a refusal may identify any independently established sufficient ground with a checkable locus for that same offer. Keep the purchased subject, phase and other fixed fields. Compare the reported cause and locus by membership in the set of grounds established on their own premises. Two different verified members satisfy this mixed-ground comparison. A missing unique declaration count cannot establish a range violation that needs that count. This comparison gives no precedence to the order of discovery. B16 keeps its first situated refusal and its purchased prefix of reads. [B16 admission](ADMISSION.md)
