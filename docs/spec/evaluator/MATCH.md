# First match and rule selection

**SOURCE.** Call by value evaluates written arguments left to right. G-Ctx evaluates the next argument in context. G-Rule applies when the obtained arguments pass the membership guards in parameter order and then the condition tests. It selects the least written rule index whose whole head matches. First match is decided. A *head* is the vector of patterns at the parameter positions. Each pattern variable occurs once in that vector. A *substitution* maps the variables to obtained references. (L01, L02, L03, L04, L05)

**PROPOSED · Trial.** Use the setup and schedule in [Case inputs](CASES-MATCH.md). The premises about guards, condition tests and use-once sorts are fixed there. This trial extends the leaf rules to case-valued input and pooled case literals and extends local reads to resolved pattern binders. (L06, L07, L08)

## Patterns

**SOURCE / PROPOSED.** A declared choice is identified by its name and count, with alternatives numbered from zero. Name uniqueness is decided. The single held payload, with the empty tuple ⟨⟩ for a case with no held field, is the proposed representation. Built-ins and their counts are in [Case inputs](CASES-MATCH.md). The built-in none is option alternative 0 holding ⟨⟩, decided. (L09, L10, L08, L11)

**PROPOSED.** A variable matches any obtained value and binds its reference. For a constructor pattern, require a case of the same declared choice, by name and count, and the same number. A head with no subpattern in that constructor requires the empty tuple as its payload. A constructor with one subpattern recurses on the held reference and contributes that match's bindings. A different case, a non-case or a failed recursive test makes the pattern fail. A distinct terminal disposition for a reached kind mismatch would require its own rule. (L02, L04, L09, L08)

Compare positions in parameter order for the private record. Report failing parameter positions starting at one. A head matches when every position does. Discard its tentative substitution on the first failure and try the next written rule. On the first complete match, bind the selected rule's variables and evaluate its body. Each bound variable has the resolved identity d.ri.x, for variable x of rule i of definition d. A written local selects its bound reference at each reach, as in [Local read](CASES-MATCH.md#match-local). Logical inspection is non-consuming, at proposed standing. Comparing tags and following held-reference slots supplies only the premises for this structural rule. A variable binder selects an already obtained reference. (L02, L04, L05, L12, L06, L07)

## Transition and accounting

**SOURCE / PROPOSED.** [Ordinary call](CASES-MATCH.md#match-call) gives the positive-arity quote, work check and assignment of earlier paid witnesses. A stop or failure while evaluating an argument propagates with its original record and prevents later arguments and the quote for that call. When payment is possible, stage the ordered parameter bindings and Commit before selection. The owner chose U2. A ready unmatched call pays its one ordinary work unit before trying rules. An unaffordable quote stops at WorkCheck and leaves selection unreached. (L01, L04, L07, L13, L14, L15)

**PROPOSED.** In the new callee activation, try heads and evaluate the selected body under its rule's substitution. Selection, trying and reference binding are structural. They have no separate event, fragment or debit. If the inspected sequence has no match, use [UNMATCHED.md](UNMATCHED.md). The argument, call and reached body fragments concatenate in that order, ending at any terminal refusal. Each recursive invocation has a fresh activation and a site visit advances when reached. Each reached priced event needs its own applicable row. (L04, L16, L07, L13, L17, L18)

## Private record

**PROPOSED.** A *fragment* is a logical step of the private event record. The complete phase sequences for these event kinds are as follows. (L19, L20, L21, L22)

| Reached event | Refusal | Payment |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding's reference → Commit |
| Ordinary call | Quote → WorkCheck | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |

The trial quotes (1,0) for each event kind in the table. Compare 1 with W at WorkCheck. The constant construction test is 0 ≤ C. At work refusal the pair stays (0,C), the deficit is (1,0), the debit is (0,0) and no hold, stage or release occurs. At an affordable event reserve the pair and required workspace and record space before staging. Commit publishes the staged reference or binding, the (1,0) debit and the mandatory record together. This atomic publication is decided. After Commit the pair is (W−1,C) and the outstanding hold is (0,0). Separate allowances and spending neither on an unaffordable pair are decided. (L16, L18, L19, L20, L21, L22)

Record the subject, occurrence, kind, definition, visit and activation. Record the resolved origin, ordered obtained positions and earlier witnesses when quoting a call, exact request, balances before the attempt, preceding paid prefix and phase, limiting root, deficit, hold, stage, terminal phase, debit and settled balances. The single serial root is the limiting root. The committed prefix gives the latest committed debit and the cumulative pair. Physical tag or reference access needs evidence at the actual phase. (L12, L19, L20, L21)

For a reached call keep separate private matcher evidence. At refusal record that selection was unreached. At a match record the chosen rule, its substitution and the first failing position and discarded tentative bindings of each rejected earlier rule. At an inspected non-match record the failing definition and the obtained positions, with each inspected rule's failure. For a paid call, record the selection or inspected non-match after Commit. At a refused call quote, record that selection was unreached at the terminal WorkCheck. The ready vector and witness assignment belong to Quote. A pre-entry refusal has the subject, locus, cause and phase specified below. (L04, L12, L23)

**SOURCE / PROPOSED · Projections.** Use the contracts in [Case inputs](CASES-MATCH.md). A failure is a public result. Only linked-exact buys the selected event debit and available pair under [linked-exact sampling](LINKED-EXACT.md). Rule selection, substitutions, sites of propagated stops and pre-entry reports stay in the private record. (L24, L25, L26, L27, L28, L29)

## Admission of rule definitions

**SOURCE / PROPOSED.** Check the resolved program before the top-entry event. A declared symbol with no rules and no other way to run is refused, decided. A structurally admitted symbol with rules may have the unmatched failure as a way to run. Record possible unmatched failure in the meaning manifest if coverage is not established. The manifest records the possible effects checked by the bound. This bound admits that effect. (L30, L31, L32, L33)

**PROPOSED · Head checks.** Require one pattern per declared parameter, distinct variables over the entire head, and a declared or built-in choice at each constructor pattern, with the number in range for that choice. Refuse before execution at the affected definition and rule when a check fails. Arity and variable use come from the rule grammar. Resolving and checking constructor identities in rule heads extends the proposed constructor checks. Use [Entry](CASES-MATCH.md#match-entry) for the separate configuration and handle premises and the shape of a pre-entry report. (L34, L02, L04, L08)

**SOURCE · Pre-entry record.** Claude A chose a revisable trial convention under the owner’s delegation. The resolved program is the subject of the pre-entry refusal. A separate locus identifies the affected definition, rule head, handle in its admission map, or export. Record the cause and pre-entry phase with them.

## Located constructor refusal

In the B14 record edition that adds a constructor locus, issue a pre-entry admission report if the only defect is a written constructor whose choice is neither declared nor built in or whose ordinal lies outside its resolved choice. The subject is the resolved program. The locus is (constructor, resolved definition ID, resolved occurrence ID) of the written constructor. Report the failed condition and pre-entry phase. There is no event projection. Other locus forms keep their existing scopes. [Constructor admission](CASE.md#admission-of-constructors) · [Situated admission](ADMISSION.md)

## Evidence for an unselectable body

Keep matcher and supplied-read traces as controls bound to the edition, input and purchase that produced them. When a provider relies on a body being unselectable, require a separately checked proposition that the resolved ordered heads and stated input domain exclude selection of that body. The provider may attach the proposition and its checked evidence to the consuming transformation. A valid unconditional first head can establish the exclusion for the later body under first-complete matching. Replacing it by a conditional head requires checking the premise again. A finite trace with no visit to the body does not establish the proposition for all inputs.

The reference meaning manifest continues to record possible unmatched failure when coverage is unproved. Purchased observations have the scope given by their observer. Check a provider's dependency when that provider uses it. [Meaning manifest](MANIFEST.md)
