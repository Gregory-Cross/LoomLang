# Positive coverage: 477/477 profile-specific representatives in eight offers

**INFERENCE · Authored exact desk replay, not installed execution.** The three
`a3a-pair` offers cover **187/187**, and the five `a3b-pair` offers cover
**290/290**. The longest offer has **199 committed event steps**. The largest
observed logical open-call count is **2**, or **3 active definition frames**
including entry. Work allowance W is not an event count and can exceed 199.
Neither executions for larger arities nor native wire/cleanup coverage is
claimed here.

## Target and controls

- **SOURCE ·** E3:9,15,25,38,43,49,65,67–71,112 says which operations are
  available in the two profiles, which child runs next, what is structural and
  how call donors are selected. `PAIR-TABLE.tsv` spells out every allowed,
  conditional, and excluded classified combination. The generator verified the
  positive ID set against that table; the nine live direct-analysis exclusions
  in a3b and the a3a missing-operation rows were not treated as runtime pairs.
- **INFERENCE ·** A witness is a reached, completed direct child and its reached
  parent, each with source site, visit and activation. Tuple field and call
  argument use actual zero-based indices 0 and 1 for first/later. These
  witness two representatives, not all later indices. Add, Sub, Compare and
  Get distinguish both operands. Analysis subject, mapped arm and else are
  distinct; same-choice unmapped ordinal selects else. For a subject witness,
  an outside value may legitimately take structural none and not enter either
  branch. Each active let in a screened operand has a body clear of analysis
  under B14's repeated let peeling. The two body slots use the actual plain
  dispatch or the selected ruled dispatch; the call Commit occurs before that
  body, and there is no new priced body-entry event. The top root does not add
  a fictitious parent form.
- **INFERENCE ·** Every packed witness rebuilds a self-contained, admitted
  document around a plain unary entry, scoped sites, distinct earlier paid
  producers at ready call positions, and matching arities. The literal pool
  uses a rooted empty tuple and none, a scalar input, and same-choice branch
  examples. The two-argument call constructions may use equal values but
  still have distinct written sites, ordinal suppliers and positions. Wrong
  kind is a valid charged route for those operators that define it; “form
  covered” does not mean every operational price/error branch of the form.
- **INFERENCE ·** `cover_replay.py` requires the sealed evaluator hash, checks
  the actual LF-terminated offer bytes and tests the written parent-child
  position independently against the named sites observed in the desk trace.
  It checks that the inner completes, that a priced child has its own
  Commit, and whether the parent's Commit follows that inner, precedes the
  called body, or does not exist. The positive run is re-funded with exactly
  the returned [W,C], then replayed under both observers and required to finish
  with [0,0]. Ordinary and linked-exact answers agree except for the linked
  sample. `cover_observed.py` counts overlapping calls along the actual
  reached parent chain and checks the static no-recursion bounds. These
  records show logical obligations only, not physical holders or wire bytes.

## How the offers coalesce

**INFERENCE ·** Post-freeze, generate a singleton per allowed pair and a
small fixed pool of sibling bundles. For bundles, align allowed child forms
by a fixed cyclic offset across operand/field/let/call positions; do not
assume an arbitrary analysis subject selects a requested arm. Using the
author trace, score each component by newly covered IDs per non-entry Commit
(integer cross-multiplication; stable tie-break). Take the deterministic greedy
cover and first-fit-decreasing pack. Each offer has one entry and one final
packing tuple; all other component steps are preserved by the replay. The
author freeze preceded the first candidate run.

| Profile | Allowed / reached | Candidates | Chosen components | Packed offers | Commits |
|---|---:|---:|---:|---:|---:|
| a3a-pair | 187 / 187 | 264 | 96 | 3 | 513 |
| a3b-pair | 290 / 290 | 390 | 159 | 5 | 812 |

**INFERENCE ·** Different positive components share one full document and a
profile-specific entry rather than opening a new start per pair. Of the 477
indexed witnesses, 457 were explicit targets of selected components and 20
were additional completed pairs in them; none rely on the outer packing tuple.
Programs and offers remain separate across profiles: an a3b purchase never
stands in for an a3a purchase. Both observer purchases use the same full
offer bytes; “eight offers” means eight documents, not eight observations.
Each coverage row factors `(profile, outer, slot, inner)` through its own
relative offer path, named outer/inner sites, selection and reached identity.
An index witness can therefore be located even when the pair was incidental
to the packed start's primary components.

## Size and lower bounds

| Offer suffix | Paid steps | W | C | Open calls |
|---|---:|---:|---:|---:|
| a3a-deck-01 | 199 | 1,207 | 111 | 2 |
| a3a-deck-02 | 199 | 818 | 132 | 1 |
| a3a-deck-03 | 115 | 495 | 93 | 1 |
| a3b-deck-01 | 199 | 880 | 86 | 2 |
| a3b-deck-02 | 199 | 1,065 | 109 | 2 |
| a3b-deck-03 | 199 | 729 | 115 | 1 |
| a3b-deck-04 | 199 | 769 | 147 | 1 |
| a3b-deck-05 | 16 | 36 | 13 | 0 |

**INFERENCE · Unconditional within the stated funded-witness taxonomy.**
There are 170 a3a and 253 a3b classes with a priced inner. One paid inner
reach has only one immediate incoming position and therefore witnesses at
most one of these classes. With at most 199 Commits including one entry
Commit that witnesses none, each funded start contributes at most 198. At
least one a3a and two a3b offers are needed: **three** overall. This does not
apply to a taxonomy that credits a write, a blocked attempt, or an unfunded
trace as a paid inner witness.

**INFERENCE · Conditional on the selected components and packing scheme.**
Packing offers use two fixed Commits for entry and wrapper, leaving at most
197 component Commits. The selected a3a components require 507 and the a3b
components 802 of those steps in total. The ceilings are three and five
respectively, and the deck attains both. Thus repacking the same components
alone cannot shrink this deck. The global minimum is **not** established.
Allowing one form to discharge several rare obligations along a deeper
branch could be a better generator; it was not tried or claimed.

## Reproduce

From the `q0197` directory, before replay verify `delivery/FROZEN-DESK.sha256`:

```sh
(cd delivery && sha256sum -c FROZEN-DESK.sha256)
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/cover_replay.py --verify --evaluator-sha256 8799e34a6b31db4d8c04e6f07eb5831c5b85b4294e1fac2584e3595fe51df813'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/cover_observed.py --verify'
```

**SOURCE ·** The first candidate-selection run, exact replay and measured
figures are in `COVER-RUN.log`. `coverage/COVER-SUMMARY.json` binds the
evaluator, generator, selector, component choices and offer/answer paths.
`coverage/COVER-INDEX-a3a.jsonl` and `coverage/COVER-INDEX-a3b.jsonl` are the
row indexes. Each `*.offer.json` is an entire E3 document; each
`*.answer.json` is its exact desk return, linked sample and ordered
paid-event ledger (not the full private capture).
