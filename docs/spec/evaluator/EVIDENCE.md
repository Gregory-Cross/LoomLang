# Reading evidence at an admission site (slice 1, direct reading)

**SOURCE · Domain.** A claim's *status* is yes, no, unknown or conflict. It is a reading of the claim's evidence, never stored, and it depends on the site, bound and store state (L44, L45, L30, decided). One kind of *evidence* is a run record: program, input, output, step bound and the build that ran it (L46). A run proves first what its checker reported; a literal answer follows from it only under the check's specified account and its agreement and soundness obligations (L47). In slices 1 to 3 every claim is settled by a run (L48, decided). Slice 1 does not yet run slice 2's reader of evidence at a site; its direct reading still records each statement, the admitted evidence and the evidence manifest (L43). A *record* below is a run record in the start's store. Reliance by B0 requires a run it made or replayed, the applicable account and the qualified manifest (L06, L49). The statements read here are those [ADMISSION.md](ADMISSION.md) emits.

**PROPOSED · Trial boundary.** Each store in [Case inputs](CASES-ADMISSION.md) supplies the complete records available at that start. Admission computes no new record. On the paper track the judgment J may use identity of two resolved ground sort nodes as a stated premise. On the direct track F-Same requires a completed affirmative, qualified same result for the required pair at that occurrence and scope, made or replayed by B0. Inspect the supplied store. A stopped run or a receipt for a different pair or scope cannot establish this premise. Derive a Report and Record on each track under [ADMISSION.md](ADMISSION.md).

## Membership

**SOURCE.** With ≡ the identity of nodes, by a run of `same`: if the checked sort A′ is identical to the parameter's sort A, the membership is yes (F-Same); if not, node identity alone leaves it unknown, and from A′ ≢ A nothing follows: never no by that (L50, L51, L52).

**PROPOSED · Rule.** For member(t, A, Γ) with t checked at A′, compare the nodes by the identity rule of [ADMISSION.md](ADMISSION.md). On the paper track, one node gives yes, with the identity premise as its evidence. On the direct-reader track, one node gives yes only with a counted, qualified `same` receipt as above; without one the reading is unknown, missing `no qualified same receipt`. Two different nodes give unknown on both tracks, missing `node identity alone`; never no by that. With an unknown, the record also names the applicable test, or `no specified test`.

## Literal

**SOURCE.** A literal check completed with acceptance or rejection gives the corresponding answer, subject to its specified account and its agreement and soundness obligations; exhaustion gives unknown, and the literal is refused (L27, L47). A cut on either axis of the admission envelope leaves the membership unknown and the literal is refused (L42, proposed). A finite literal reads yes on a match with the declared values, no on completed rejection of every value, and unknown on an unfinished comparison (L53). For a sort declared finite, the given values decide, whatever a check named beside them passes; the claim that such a check agrees with the values is owed, and until it is yes the check admits nothing (L54, proposed). A sort that names no check and gives no values admits no literal (L28), and a value of a data sort is never a literal (L29).

**PROPOSED · Statement and scope.** Two occurrences can ask for the same literal(v, A) in one context. Their occurrence positions locate separate inquiries. Inspect a record at a reached inquiry when its statement, context, and site or verified scope apply. Preserve its checker or comparison, origin, build, bound and dependencies. Counting it toward literal membership additionally requires the right evidence kind for A's account, a qualified manifest and a run B0 made or replayed. This trial supplies no cross-occurrence reuse without verified scope or applicable replay. [L06, L43, L55, L08]

**PROPOSED · Manifests.** The grid supplies record summaries. For every record inspected, cite its symbolic manifest M(r) and the status of the qualification premise. A summary identifies the reported site, statement, kind, checker or comparison, build label, origin and end. Both tracks take the applicable bound, dependencies and authentication as premises wherever they rely on the run. If those premises are unavailable, the summary alone establishes only the reported fields. For a conflict, cite the two qualified records with their separate manifests. [L30, L56]

**PROPOSED · Rule, by the literal's sort account.** For literal(v, A), take the records of the start's store that are read, and of those only the ones that count for B0. The complete rule:

| Account of A | Records read | Reading of each counted record | What is missing if the result is unknown |
|---|---|---|---|
| Check | Check runs of A's named check | accepted: yes; rejected: no, each as the checker's reported output, lifted by A's defining account (an account-defining checker owes no agreement with itself); allowance stop on either axis: unknown | For a stop, `cutoff` and its axis; with no counted record, `no counted run` |
| Finite | Finite comparisons | completed: yes if v is a given value, no if not; unfinished: unknown | `comparison unfinished`; with no counted record, `no counted run` |
| Finite and check | Inspect applicable finite comparisons and runs of the named checker. Only the finite comparisons can count toward literal membership in this trial. Retain each checker's output and the separate claim that it agrees with the given values. | As for a finite account | As for a finite account |
| Data | None | Refused by form before any record is read; no reading is made | Not unknown: `data sort: never a literal` is the form's ground |
| None | None | Refused by form before any record is read; no reading is made | Not unknown: `no account: admits no literal` is the form's ground |

For every inspected record, record its build, checker or comparison, origin, manifest and role. A foreign run without B0 replay cannot settle the membership for B0. A B0 checker run beside a finite account can report what the checker returned. Its agreement with the declared values is a separate claim. With a data or no-literal account the form is excluded before inspecting any receipt.

## Combining several records, and the three distinctions

**SOURCE.** For one statement with several pieces of evidence: a yes from one and a no from another is a conflict; a yes with no no is yes; a no with no yes is no; and where no piece gives yes or no the reading is unknown, with what each piece that gave unknown is missing (L31, decided). Conflict licenses nothing, and its message gives both pieces of evidence without saying which is at fault (L30, decided; L57 applies it in the direct reading).

**PROPOSED · Rule.** Combine the readings of the counted records of one statement by L31. Admitted yes and no together read **conflict**, naming both records with their manifests (L43). A completed rejection reads **no**. The reasons for **unknown** are two for a membership and three for a literal:
- membership: `node identity alone`, or, on the direct-reader track, `no qualified same receipt`;
- literal: `cutoff` with its axis for a check run that stopped on its envelope, `comparison unfinished` for an unfinished finite comparison, or `no counted run` when no inspected record qualifies for this account and build. The last case includes an empty applicable store, a foreign record without a B0 replay, and an account supplied only with an ineligible evidence kind.

For an unknown membership the record also names the applicable test or `no specified test`; that explains the disposition, not the reading. A cutoff is not a fifth status and is not a completed no. A refusal by form is not an unknown: no reading is made.

## Price and evidence

**SOURCE · P1 classification.**

| Rule | P1 class | Source |
|---|---|---|
| Status vocabulary, reading as a function of site and store, conflict | Adopted rule with its bound scope | L44, L45, L30 decided |
| Combining pieces by L31 | Adopted rule | L31 decided |
| Membership by `same` | Governing rule (F-Same, F-Other); on the paper track node identity is a stated premise of J, not a run | L50, L51, L52 |
| Literal readings by account | Adopted exclusions (L58), proposed paired cut and finite-account precedence | L41, L42, L54, L47, L53 |
| Counting only runs B0 made or replayed | Governing rule (proposed) | L06, L49 |
| A check run's envelope | Unpriced edge; J on supplied records | L10; P1 |

## Governing source passages

**SOURCE.** The following excerpts give the rules for reading evidence.

> L30 · Where admitted evidence gives yes and admitted evidence gives no for one statement at one site, the reading is a conflict. A conflict licenses nothing.

> L31 · For one statement with several pieces: a yes from one and a no from another is a conflict; a yes with no no is yes; a no with no yes is no; where no piece gives yes or no the reading is unknown, with what each piece that gave unknown is missing.

> L52 · Identical sort nodes: a run of `same` gives the membership answer of […]. Different nodes alone: unknown, never no by that.

> L47 · A literal check completed with acceptance or rejection gives the corresponding answer, subject to its specified account and its agreement and soundness obligations. Exhaustion: unknown, and refusal.

> L53 · A finite literal is checked against the declared values: a match gives yes; completed rejection of every value gives no; an unfinished comparison gives unknown.

> L57 · Admitted yes and admitted no for the same statement at the same site give conflict and license nothing.

> L49 · A build relies on runs it made or replayed; naming a build alone authenticates nothing.

> L42 · A cut on either leaves membership unknown and the literal is refused.
