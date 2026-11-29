# Artefact manifest, root and the second bound check

**Words used here.** An *artefact* is the built program, a finite byte string (F4). Its *actual dependencies* are a supplied finite list of dependency records, each (name, kind, role, acting time, references). The *artefact manifest* M_a is the completed join in R-A2, with classified sources and paths retained and the possible-failure entries of artefact-only checks. The *root offer* is a supplied list of dependency records claimed at the root of the graph. *Checking* again means evaluating the bound predicate on M_a. The *plain path* is the fixed default representation with no planner, so no choice is made. Loom has no types: we say sort, theory, model and carrier.

**SOURCE · Scope.** "Join actual artefact dependencies to the meaning manifest and perform the second check." Slice 1 uses the plain path with no planner (L25, L30).

**SOURCE · Batch 18 standing.** A-B (a), A-C (a), A-O (b), A-P (a) with the reached interruption record of R-A5, and A-R (a) are the owner’s readings for this paper trial. TP-INS (a) is the owner-confirmed working premise at R-A2.

## Governing clauses

- **SOURCE L06 [decided].** "In slice 1 the default representation's tracking claim is settled never; hence the root manifest names the lowering and the backend."
- **SOURCE L08 [proposed: working rule].** "A check only the artefact makes is in M_a."
- **SOURCE L13 (untagged).** "M_a starts from M_m and adds actual artefact dependencies, operations and checks, each with source, role and acting time: default trackers and tracking claim; named reader and elaborator; boxing memory stops; the stack as its own named resource on memory's terms; the machine-model conditions no test can show, as trusted under the build part each rests on; artefact-only guards and build and load checks. The completed manifest is checked again (§6.4). The root manifest of §19.2 is M_a of the whole program, at the root of its graph."
- **SOURCE L23 [decided]; L24 untagged.** "The manifest is checked before representations are chosen and again after." Stage 3: "A failure here is final."
- **SOURCE L25 (untagged list item).** "Represent has no planner … The second check still runs. M_a is M_m joined with what only the artefact does … Represent ends with M_a made and checked."
- **SOURCE L30 [decided].** Done when "(4) the root manifest gives the backend, the lowering and the reader of text by name".
- **SOURCE L10, L38, L39.** The bound refuses open choice. It permits memory and stack stops and failure of a build-inserted guard or check.

## Rule

**PROPOSED · Order.** The artefact judgment runs R-A1, then root agreement (R-A4), then the join (R-A2), then the second check (R-A3), and gives the outcome by R-A5. Root agreement needs only the root offer and the actual dependency list, both supplied, so it comes first.

**PROPOSED · R-A1 Applicability.** The artefact judgment starts only after the first check of the meaning rules has passed on the same source start. A refusal at admission, a failed first check, or an unanswered first check leaves the second check *not applicable*. Nothing is joined and no root comparison is made (L24). Where the first check is unanswered because a supplied interruption came before it, the record is the meaning judgment's incomplete record in full: the boundary, the retained M_m and the retained uses (meaning rules, R-M4); it adds no root comparison, no M_a and no second-check answer. The roots and graph used are the supplied direct roots and dependency graph, for local J only; no actual-build claim follows.

**PROPOSED · R-A2 Join.** Start with M_m. Add the actual dependency records and the closure of their references (a dependency record's references field is its only outgoing edge). Each added record has its supplied role and time, with an artefact source and every origin path, in first-reach order. Use the path-local return rule of R-M2 item 8 when collecting dependency origins. R-S3 determines membership of the closure. When the same full dependency record occurs in both manifests, or is reached by two artefact paths, list it once and preserve every source and path record. The join also enters a possible failure of each artefact-only, build-inserted guard or check, with source artefact, role action, the check's acting time and one failure origin for every retained actual path to that guard or check. This completes the retained M_a before the second check is attempted. Neither the meaning entries nor their settlements are replaced (L07, L13).

**Working premise TP-INS (insertion).** After the first check passes, treat each distinct guard or check reached from the artefact’s actual dependency list and absent from M_m as inserted by the build that made the artefact. Apply R-A2 on that premise. The inputs give the dependency's kind, role, acting time and references. They omit an insertion origin.

**PROPOSED · R-A3 Second check.** Evaluate b0 afresh on the completed M_a from R-A2, by the first-check predicate in the meaning rules. The check reads the existing entries without adding any. The bound admits the possible failure of a build-inserted guard or check. An open choice reached only through the artefact fails the second check. Name reader, elaborator, lowering, backend and tool entries as trust or tool entries outside b0's limited classes.

**PROPOSED · R-A4 Root agreement.** Compare the root offer with the actual direct dependencies. Records are compared by dependency identity: the whole record (name, kind, role, time and references, under the profile), never by name or key spelling.
- *agree*: the same set, and the offer names a reader, a lowering and a backend.
- If both lists lack a reader, a lowering or a backend, report a root mismatch and name each missing dependency kind. Continue to compare the supplied records for omissions, extra records and substitutions, and keep the second-check answer separately.
- *omits X*: an actual direct dependency X is missing from the offer.
- *names unactual Y*: Y is in the offer but is not an actual dependency. A same-kind Y beside an omitted X is reported as a substitution.

Under L13 the root manifest is M_a. The root record therefore reports M_a as derived and states the offer's disagreement. The offer never replaces M_a.

**PROPOSED · R-A5 Outcome.** The second check is computed on M_a and the root fault, if any, is reported beside it, never instead of it. The outcome is *accepted* when the second check passes and the root agrees. It is *refused at second check* when the check fails. It is *root mismatch* when the check passes and the root disagrees. Both are reported if both hold. A supplied interruption before the second check leaves it unanswered. The record is then incomplete: it gives the boundary, the retained M_a and the root agreement, which was reached before the interruption.

## Observers

- **Record.** The root manifest M_a, the root agreement when reached, and the applicable check answers; where R-A1 stops at an interrupted first check, the retained M_m and uses with the boundary.
- **Provenance.** Give the reached meaning base, its uses, and the origin of any first-check answer. If the artefact judgment starts, also give the root offer and the added actual dependencies with their origins. Give M_a as the origin of a completed second-check answer. At an interrupted check give its boundary and the record retained there.

## Where the numbers and limits come from

- Two checks, with no planner, come from L23 and L25.
- Requiring the reader, lowering and backend at the root comes from L30 (4).
- The source fixes neither the priority of a root fault over the second check nor the order of the two (L13, L25). This page fixes both: the fault is reported beside the check, and the offer is compared first, since R-A4 needs nothing the second check makes.
- The supplied dependency tuple has no insertion field. TP-INS supplies that premise for these inputs. Revisit it when the input record is revised to carry insertion origin.
