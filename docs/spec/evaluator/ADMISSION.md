# Admission in a context: obligations, identity and disposition

**SOURCE · Domain.** A *context* Γ gives the sort of each variable in scope (L01); two contexts that differ in any entry are different values, so statements holding them are different statements (L02). A *signature* f : (x₁:A₁, …, xₖ:Aₖ) → B gives a symbol's parameter sorts in order and its result sort; every symbol has one (L03, decided). A *sort node* is a sort as a value of the store; node identity is `same`, and a declared symbol's id is its theory's id with its position, names being metadata (L04, decided). An *obligation* is a claim the obligation generator emits; it carries its statement with its context and nothing else, and the generator settles nothing (L05, L06). Slice 1's statements include member(n, s, c), node n in context c is a member of sort s, and literal(v, s), value v is a literal of sort s (L07, L08). A *guard* is an unknown membership kept as a test at its call (L09). A *refusal* rejects the subject. Admission accepts or refuses a subject (L01).

**PROPOSED · Trial boundary.** Use the theory, signatures, complete test map, contexts, programs and stores in [Case inputs](CASES-ADMISSION.md). Build B0, slice 1, phase admission only: nothing is executed and there is no interruption. The amount of the literal checks' admission envelope and its charging are open (L10), so no start runs a check: every check run or finite comparison a start may read is a record in its store, read by [EVIDENCE.md](EVIDENCE.md). This trial has two tracks ([EVIDENCE.md](EVIDENCE.md)), and each gets its own Report and Record. The paper track is a judgment (J) on stated premises: node identity where two sort nodes are one ([EVIDENCE.md](EVIDENCE.md), section on membership). Both tracks share these premises: the membership test supplied for s7, a separately labelled hypothetical (section below); the qualification of each supplied record's manifest ([EVIDENCE.md](EVIDENCE.md)); and, as [Inputs the grid leaves open](CASES-ADMISSION.md#inputs-the-grid-leaves-open) states, the projected context for f11, whose multiplicity the grid does not give, and whether a mapping admits a tuple value as a literal's input.

## Checking and the order of emission

**SOURCE · Premises.** A term is admitted in a context by F-Var and F-App; a bound argument by F-Bound at its parameter's profile; a rule by F-Rule, its pattern variables taking the sorts at their positions (L11, L12, L13). In F-App, memberships are checked in parameter order with earlier arguments substituted (L12). A binder carries no sort of its own (L14, decided); it may stand only at the function place of an application or at a bound parameter, and elsewhere is refused (L15, L16). A formal sort reference resolves by its signature scope and position (L17).

**PROPOSED · Emission rule, a named trial convention.** This is the complete order in which admission generates obligations for a subject.

1. *Application* f(t₁, …, tₖ) in Γ. For i = 1 to k in parameter order: first emit everything that checking tᵢ in Γ emits; then emit member(tᵢ, Aᵢ[x₁:=t₁, …, xᵢ₋₁:=tᵢ₋₁], Γ), where tᵢ was checked at A′ᵢ. The application's own sort is B[x⃗ := t⃗]; the application emits nothing for itself.
2. *Variable.* Emits nothing; its checked sort is its resolved binder's sort (identity section below).
3. *Literal* v written at sort A. Emits literal(v, A); its checked sort is A.
4. *Bound argument* (y⃗ ↦ u) at a parameter whose profile is P = (y⃗:C⃗; D). Emit everything that checking u in Γ, y⃗:C⃗ emits, then member(u, D, Γ, y⃗:C⃗). No separate membership is emitted for the binder as an argument, since it has no sort of its own (L14).
5. *Binder elsewhere.* Refused at its site by the placement rule. Nothing below it is checked and nothing is emitted for it.
6. *Rule* f(p⃗) = u. The pattern context Γₚ gives each pattern variable the parameter sort at its position. Emit everything that checking u in Γₚ emits, then member(u, B*, Γₚ).

The subject's root emits no membership for itself unless it is a rule's right-hand side or a bound body. The walk is claimed only for the resolved forms of this grid: applications, variables, literals, bound arguments at a bound parameter, binders elsewhere, and rules over their pattern contexts. A binder at a function place, a bound-pattern variable and an instantiated pattern check are outside it; their contextual rules (L15, L18) are narrower and proposed. [L11, L12, L13, L14, L15, L05, L06]

**INFERENCE · Why inner first, and what else fits.** L11 and L12 require an argument to be checked before its checked sort is used, and memberships in parameter order. L05 and L06 say which statements to generate and keep generation apart from settlement. Three orders fit those words: a walk that completes each child and then its membership; a pass that generates every child's obligations first; and a generation pass followed by a reading pass. This trial takes the first, child first in parameter order, as a named convention. The order is an observable choice: it fixes the first diagnostic and, under the stopping rule below, which obligations are read. [L11, L12, L05, L06]

## Identity of resolved nodes

**SOURCE.** Names are metadata (L04, decided). Two declarations may share a display name and stay distinct by position (L19, proposed). A pass under one context never discharges a check under another (L02). Equal contents share one node (L20, decided), and a term is identified by its structure with binders made nameless (L21, decided).

**PROPOSED · Rule, for ground sorts.** This trial's sorts are ground: T1's families take no sort arguments, and every index is plain. For them, two sort nodes are one node exactly when they are the same declared sort, or they apply the same family declaration to index terms that are structurally identical as written after substitution, without evaluating them, in one context: a literal index by its value and its sort, an index symbol by its identity and its arguments in order. An argument term substituted for a parameter keeps its own identity, so two literal occurrences of equal value at one sort are one node. A display name never identifies a sort, a symbol or a variable. Beyond this trial, an applied sort's identity also holds its resolved sort arguments by identity, in order (L22, proposed); equality by content (L20) is for values other than sequences. A variable is identified by its resolved binder, and its sort is that binder's: a context entry; a rule pattern's parameter sort; or, inside a bound argument, the profile variable at the same position, the binder's variables aligned with the profile's by position whatever their spelling (L23). [L04, L19, L23, L17, L02, L20]

## Disposition of each obligation

**SOURCE.** An unknown membership with a test becomes a guard; with no test it is a refusal, unless the program assumes it by name (L09, L24, decided). Assumption by name is refused in slice 1 (L25, decided). Use only a test already specified for this membership, and refuse an unknown membership with none (L26, decided). A literal whose check runs out of fuel is refused (L27); a sort that names no check and gives no values admits no literal (L28); a value of a data sort is never a literal (L29); all three are decided. Conflict licenses nothing (L30, decided).

**PROPOSED · Disposition, complete within this trial's reachable domain.** Each generated obligation that is reached, read by [EVIDENCE.md](EVIDENCE.md), has exactly one effect. The rows are disjoint. A test applies only when it is specified for exactly this membership, its statement, sort node and context; here only the supplied hypothetical for s7 is, and a test keyed by a sort's name alone establishes nothing.

| Obligation and reading | Effect |
|---|---|
| member, yes | None |
| member at a call argument, unknown, with an applicable test | Guard selected at that call and argument position, with that test (see the decision below) |
| member at a call argument, unknown, no applicable test, the position assumed by name | Refusal: assumption by name is refused in slice 1 |
| member at a call argument, unknown, no applicable test, not assumed | Refusal: unknown membership with no test |
| member at a rule's right-hand side or a bound body, unknown | Refusal: a result has no guard site (PROPOSED; the other reading, a guard at the call that holds the bound argument, is a design choice left to the owner) |
| member, no or conflict | F-Other establishes only unknown from distinct nodes. Under a descriptor that admits evidence of no or conflict for membership, either would refuse (L30, L31). |
| literal, yes | None |
| literal, no, unknown or conflict | Refusal, naming the reading and, for unknown, what is missing |
| literal of a data sort, or of a sort with no account | Refusal by form, before any record is read; no reading is made (L28, L29) |
| literal whose value needs an input mapping that the start does not bind | Awaiting prerequisite: no reading, no record consumed and no refusal inferred; the subject stops there with no decision |
| obligation after the first stop | Unvisited after stop, by the stopping rule below: no reading and no effect |
| binder at a place other than a bound parameter or a function place | Refusal at the binder's site |

**PROPOSED · Generated and read obligations.** Admission generates every obligation of the emission rule whose statement can be formed, even after a refusal; this is the record's *generation inventory*, kept whatever is read. A placement refusal generates nothing below its binder. The *first stop* is the earliest refusal, or missing prerequisite, in emission order. Reads follow the emission order up to and including the first stop. Each generated row carries exactly one of the four readings, or one of three marks that are not readings:
- *excluded by form at a reached site* (a literal of a data sort or of a sort with no account);
- *awaiting prerequisite* (a reached literal whose input mapping the start does not bind);
- *unvisited after stop* (every row after the first stop).

**SOURCE · Owner decision (2026-11-28).** After the first refusal before a run, the evidence record stops. Every later row is left unread and marked unvisited after stop, even a row independent of the refused one, such as a remaining argument of the same call. The Report of first refusal is unchanged. The owner rejected continuing to read after a refusal. **PROPOSED · Missing prerequisite.** This trial also ends reads at the first missing prerequisite, with no admission decision. Under either stop, later rows have no reading, no evidence inspected or counted and no test considered.

L32 requires guard reporting and proposes recording obligations. L33 leaves the form of a refusal report open.

**PROPOSED · Decision and the first refusal.** The decision is taken at the first stop. If the first stop is a refusal of an obligation or a placement, the subject is refused there, a placement refusal taking its binder's position. If it is a missing prerequisite, the subject stops there with no decision, and no refusal is inferred from the absence. Otherwise, with no guard selected, it is admitted under its stated premises. With guards selected, the judgment splits between the meaning check and the manifest check: the meaning check (Mean) selects each guard, in emission order, which within a call is parameter order (L34); the fixed slice-1 bound permits an inserted guard to fail. With the other trial premises satisfied, Manifest's remaining guard premise is the specified test contract (L35, L36, L37, L38).

**SOURCE · Guard permission.** The fixed slice-1 bound permits the failure of a build-inserted guard or check (L35, owner decision, 2026-11-28). So Manifest never refuses a subject for the possible failure of a guard Mean selected.

**PROPOSED · What follows here.** After all admission checks succeed or select guards, a subject satisfying the other trial premises is admitted with its selected guards if each has a specified test contract. No test here has a reviewed contract (the s7 test is a hypothetical, below), so admission with the selected guards is conditional on that contract, and the Report says so. A refused subject is not built, so its Report names no guard (L32: each build prints the guards it put in); a test considered before the first stop is kept in the Record, labelled considered, not put in. A guard's charge rule is the one L39 gives: the test work that actually runs, on the existing meter, after the call's arguments and before its operation. No guard runs in this trial, and L34 gives no permission to run one during admission.

**PROPOSED · Runtime test premise.** The test map supplies testEven for s7. Its applicability to the exact membership, identity, scoped contract, index access, use-once handling, charge and failure behavior are hypothetical. A test name, literal check or finite set alone does not establish the contract. The requirements for new tests are proposed and their availability is open (L36, L37, L38).

**SOURCE · Scope of prepayment.** The owner’s written-call prepayment check covers calls written in the program. An implicit guard test that reuses the guarded call’s already paid argument values is exempt. The trial judges admission before either kind of call can run.

## Price and evidence

**SOURCE · P1 classification.**

| Rule | P1 class | Source |
|---|---|---|
| The checking judgment (F-Var, F-App, F-Bound, F-Rule) | Governing equation only, applied in this trial | L11, L13; L03 decided |
| Emission and its order | Governing rule (proposed), with the order PROPOSED here | L05, L06 |
| A binder's sort and placement | Adopted rule with its bound scope, and proposed placement detail | L14 decided; L15, L40 |
| Identity by node and position | Adopted rule (names are metadata), with proposed record detail | L04 decided; L19 proposed |
| Guard, refusal and assumption by name | Adopted rule with its bound scope: slice 1 | L09, L24, L25, L26 decided |
| The report of guards | Adopted rule | L32, decided first sentence |
| The literal accounts | Adopted rule; the cut on either axis proposed | L41 decided; L42 |
| The literal checks' admission envelope | Unpriced edge: amount and charging open; this trial proceeds as J on supplied records | L10; P1 |
| A guard's charge when it runs | Governing rule only; not reached, nothing executes | L39, proposed |
| The test supplied for s7 | A separately labelled hypothetical; test-contract requirements proposed, availability open | L37 proposed; L36, L38 open |
| Permission for guard failure | Owner decision: yes, the fixed slice-1 bound admits it | L35, owner decision |

## Observable records

**PROPOSED · Report observer, per track.** For each track it projects the subject, the admission phase and the decision:
- admitted under the stated premises;
- refused, with the first refusal's site (a call and argument position, a literal's site, a binder's site, a rule's right-hand side or a bound body) and its condition;
- guards selected by Mean, with admission conditional on each guard's test contract, naming each selected guard's call site, argument position and test and the pending premise;
- stopped at a missing prerequisite with no decision;
- or refused on a stated prerequisite, with that prerequisite named.

The Report names each guard actually put in, with its call site, argument position, test and charge rule. Keep the guards put in distinct from the tests Mean considered and from the conditions on Manifest. L39 gives the charge rule for a guard when run. [L32, L39]

**PROPOSED · Record observer, per track.** For each track it projects that track's Report together with the generation inventory in emission order. Each obligation comes with:
- its statement, that is its content member(n, A, Γ) or literal(v, A), with the site, node and context the locator resolves to;
- its reading, or its mark;
- what is missing, for an unknown;
- the evidence read as [EVIDENCE.md](EVIDENCE.md) states, each piece with its manifest.

The Record names each test considered and not put in. It labels each premise as a premise: on the paper track an identity premise, and on either track a manifest's qualification. The Record and the Report of one track agree at every start. Nothing here is an evaluator event: there is no event projection, debit or grant. A placement refusal generates no obligation below its binder. [L32, L06, L43]

## Governing source passages

**SOURCE.** The excerpts retain their original standing. The guard-failure permission above is the owner's answer to the question L35 puts.

> L01 · At a site a claim reads yes, no, unknown or conflict […].

> L12 · In (F-App), check memberships in parameter order with earlier arguments substituted […].

> L14 · A binder carries no sort of its own.

> L05 · It emits every membership that admission asks for: one for each argument of each application ([…] applies separately at each argument); one for the right-hand side of each rule and one for the body of each bound argument, against the declared result sort; one for each literal.

> L19 · Two declarations may share a display name at record level and stay distinct by position; explicit references identify which is meant.

> L25 · Assumption by name is a named opt-in: switched on in slice 2 with the permission controls, refused in slice 1, never under […].

> L32 · Each build prints the guards it put in under this item: for each, the call it stands at, the test it runs, and the rule for what that test is charged when it runs.

> L26 · Use only a test already specified for this membership. Refuse an unknown membership with none.

> L35 · The bound's permissions are the project owner's to grant, one by one, so this is put to the project owner.
