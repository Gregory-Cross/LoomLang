# B20.observation · Results, failures, requests and resource-stop evidence (reader copy)

**Words.** A *record* is a finite map from field names to values that a named *producer* supplies for a named *observer* and *matched start*. A *fact* is one element of a record's ordered list of facts. An *observation* is the finite tuple this page derives from one record. A *request list* is a finite sequence of requests, each a port, an occurrence and an ordered list of argument values. A *prefix* of a sequence is an initial segment. A *use map* u is a finite map from pairs (name, activation) to natural counts; its *per-value total* is u(x) = Σ_α u(x, α). A *holdings map* is a finite map from names to holder activations. A *manifest* is a finite set of resource names; a *bound* is a finite set of permitted resource names. A *guard* is a prepared runtime check that turns a resource shortage into a controlled stop. A *window* is a pair of endpoints over one run's trace; its *delta* is the componentwise sum of the debits of the events it contains. A *partition* of a set is a family of pairwise disjoint subsets whose union is the set.

**Standing.** SOURCE identifies governing text, INFERENCE its consequences and PROPOSED additional candidate clauses. The independent linked receipt, explicit failure account and memory-pilot test are the rules for this batch. Paid windows are an open comparison.

## Governing text

**SOURCE.** "Requests: those of $r_c$ are those of $r_r$, in order and with equal observed arguments. Outcome: the same failure with an equal payload, or a result related to the reference's as the tracking claim says, which at an observed sort is equal. Use: $r_c$ consumes each use-once value as $r_r$ does, value for value and activation for activation, except where a claim licenses a change (§1.17) …" [L10]. "the reference's own count does not show the compiled side. That is shown by checked evidence that the lowering keeps use, or by a way of watching the compiled run that is itself checked. A match of requests and outcome without it is recorded as that and no more, with use not checked." [L12]. "At a failure the compiled run holds the values the reference holds. … $Q_c$ is a prefix of $Q_r$ and $u_c(x) \le u_r(x)$ for every $x$. Such a run is recorded as stopped for a resource and never as agreement." [L17, decided]. "The record of a resource stop names (a) the resource and its cause, (b) what the program was doing, (c) the artefact manifest entry and applicable bound that permit the stop; and (d) it binds the stop to the run and tracking claim … Naming an entry alone does not establish permission or discharge the comparison. Where the applicable manifest and bound are established and do not permit the stop, it violates §8.10. Missing or unchecked evidence of that permission is reported as such, not treated as permission or by itself as proof of a mismatch." [L18, decided]. "The guard that makes a stack stop clean on the C route is unqualified; an uncontrolled overflow gives no permitted-stop evidence" [L22, decided]. "Exact metering, the meter's readings, is observed only where a boundary opts in, one boundary at a time." [L23, decided]. Open: "the record's fields and bytes" [L19].

**SOURCE.** An observer selects visible moves and maps terminal configurations to terminal observations. A finite terminal run carries its terminal observation. A finite maximal non-terminal run carries δ(ρ), its outstanding duties and held use-once handles. A finite run neither terminal nor maximal carries ∘. Under the default prefix mark the image also contains (w, ∘) for every finite execution in the set with visible word w. [L29].

**INFERENCE · Supplied balances.** For a reference end derived from a funded Commit on the same grant and scope, require an admissible pre/post balance transition. If a supplied funded pair would require a negative debit, identify the inconsistent funding premise and leave that start-derived end conditional. Keep record-attributed observations and the evidence that checks them separately.

## Rules

**Rule V1 · Participation.** From the bundle, keep each record whose observer and matched start equal the row's. Its producer's kind fixes its role: reference, compiled, runner, independent checker, result check. List the kept records in bundle order. A record for another start or observer is excluded and listed as excluded. No record is completed from another record of the same producer.

**Rule V2 · Normal form of a run record.** For a reference or compiled record, derive ⟨Q, end, u, H, attempts⟩:

- Q: the `publish` facts in their order, each ⟨id, port, occurrence, arguments⟩. Request ids are local labels; position in Q is the identity used for comparison.
- end: `value v` gives returned(v); `payload f args` gives failed(f, args); `suspension id s` gives asked(id, s); `resource ρ g T ℓ` gives stop(ρ, guard g, permission input T, locus ℓ); `runner-signal s` gives uncontrolled(s); `unpaid ℓ axis` gives cut(axis, ℓ). With none of these, end is *not reported*.
- u: for each `consume x ref α n`, add n to u(x, α).
- H: each retained x ref α binds x to holder α. The paper fact ["holdings",[]] explicitly reports the empty map. Keep absence distinct from this fact. A suspension with a supplied state attributes its held names and holders to that state. Conflicting holder assignments, or an explicit empty alongside any retained name, are inconsistent evidence for that account.
- attempts: `resume` and `offer` facts, kept apart from Q.

Two facts of the same kind for one end are kept in order; an end with two different end facts is *inconsistent* and is reported so.

**Rule V3 · Checked fields.** An independent-checker record's `evidence kind r c F` fact from a participating checker naming these participating records r and c checks their correspondence for exactly the fields in F, among request, value, payload, holdings, use and origin. A field outside F is *not checked*. A `guard-link g c h` fact links guard g in compiled record c to runner record h. The evidence kind string is carried unchanged. Without a checker record no field is checked. The checker's claim is attributed to its producer only. Use an independent linked receipt identifying the builds, matched start, selected observer, actual request and use locations, and tracking claim for the offered correspondence. Link each checked field to the compared observations through its independent producer. The supplied checker fact stands for these links within its offered scope. Equal labels from one emitter cannot establish correspondence. Where the links needed by a claim are missing, list the unchecked field.

**Rule V4 · Returned values.** Both ends returned: the values are related when equal in full content, since every sort in these inputs is observed. The comparison of values is checked only when F contains value.

**Rule V5 · Failure payloads and holdings.** For two participating semantic failures, compare payloads under their checked correspondence. When their checker offers holdings, each failure record must supply retained-name facts for its nonempty account or the explicit empty fact `["holdings",[]]`. Compare the accounts under the checked name correspondence. [L11, L17].

For each participating record, a supplied consistent account has format status *admissible*. An absent account has status *malformed(missing-holdings)*. Conflicting bindings or an explicit empty alongside a retained name give *inconsistent-evidence*. Omission or inconsistency removes holdings from effective coverage. Neither establishes a semantic difference by itself. If the ends are not both semantic failures or holdings was not offered, the format status is *inapplicable* for each participating run record. Keep independent witnesses and apply V8 separately.

**Rule V6 · Ordered requests.** The common extent n = min(|Q_c|, |Q_r|) is the smaller number of published requests in the two finite input sequences. Compare the port, occurrence and argument bytes at corresponding positions. The first difference is ⟨position, field, argument index, byte offset⟩. Report *none up to the common extent* when the sequences agree at every position through n. A checked first difference needs no evidence about later argument bytes.

**Rule V7 · Use.** Report u_c and u_r per (name, activation) and per value. Names are matched across the two records only as the checker's use field establishes; equal labels from one emitter are no correspondence evidence.

**Rule V8 · Resource-stop evidence.** For a compiled end stop(ρ, g, T, ℓ), fill the four parts of [L18]:

- (a) *cause and control.* The candidate control evidence is present when a guard-link fact links g to a runner record whose facts include a guard-branch signal at ℓ, a resource field equal to ρ and a prepared buffer. An actual overflow is uncontrolled. A missing link leaves control unverified; absence of evidence establishes no particular physical failure.
  Apply the memory-pilot rule to the prepared memory branch. Require independent evidence of the reached guard, preservation of the committed prefix and the linked allowance/account witness. A stack guard needs its own equivalent qualification and cleanup proof. In this paper interface the linked runner record supplies the guard branch and prepared buffer, (b) identifies the operation, (c) checks the permission input, and the independently matched prefix, per-value use account and origin in (d) supply the tracking witness. V5 adds no holdings-format test on a resource stop. Actual runtime qualification requires evidence on that route. A checked denial or tracking violation stands even if control is unverified.
- (b) *what the program was doing*: ℓ.
- (c) *permission.* Let M be the bundle's manifest input; when present it is the applicable manifest and bound for this start (a premise). If M is present and ρ is missing from M's manifest or from its bound's permitted set: *established denial*, whatever T says. Otherwise, if M or T is absent, or T does not name M: *permission evidence absent*. Otherwise (T names M, and both M's manifest and its bound contain ρ): *permitted*.
- (d) *binding.* When F covers request: Q_c is a prefix of Q_r with equal arguments, or not. When F covers use: u_c(x) ≤ u_r(x) for every x, or the first x violating it. For an unfinished reference, excess over the prefix or count seen so far is pending if a continuation could supply it. A checked unequal published byte is final. Establish excess only against a complete reference account or checked finite bound. A part F does not cover is *unchecked*. Stop qualification also requires checked origin linking the stop, compared run and tracking claim. Its absence leaves this part unchecked.

Status: *permitted resource stop* when (a) controlled under the applicable memory-pilot or separately proved stack qualification, (b) identifies the operation, (c) permitted and (d) binds the compared records and passes both checked parts; *violation* when (c) is an established denial or a checked part of (d) fails; *diagnostic only* otherwise, naming the missing part. A physical stop is never agreement [L17]. The stack is qualified separately from memory [L22]; an uncontrolled stack overflow alone supplies no positive stop evidence.

**Rule V9 · Runner records.** A runner record is observed as a physical-stop witness only through V8 (a). Its own facts are reported with its producer; they do not extend to the compiled run's acts.

## Exported paid windows · open comparison

**PROPOSED.** A window query names a parent and ordered children, each with a `from` endpoint ⟨locus, Quote⟩, an `until` endpoint ⟨locus, leave⟩ and the fallback *enclosing boundary*. Common definitions under both readings:

- An endpoint ⟨ℓ, Quote⟩ is *reached* when ℓ's event reached its Quote fragment, whatever fragment ended it. An endpoint ⟨ℓ, leave⟩ is reached when ℓ's event committed and its result was forwarded.
- A window is *entered* when its `from` endpoint is reached, and *unreached* otherwise. An entered window whose `until` is unreached closes at the run's end after cleanup (the fallback).
- An event belongs to an entered window when its Quote occurs at or after `from` and its Commit, if any, at or before the close. The window's delta is the componentwise sum of the debits of its committed events; a refused or interrupted event contributes (0,0).

For a comparison purchase, derive the named readings under their own contracts. Under defer, use linked-exact F3 alone and retain SPAN at its installed scope. No window-specific status, residual or additive claim is purchased under defer.

- **Independent named extents.** Answer each window alone with its entered status and delta. No additive claim is made. A sum of children may be claimed equal to the parent only with a separate proof of disjointness and coverage; without it report *no partition claim*, naming any shared or uncovered locus found.
- **Ordered partition.** The children must be ordered and pairwise disjoint inside the parent. Report each child's entered status and delta, and the residual = parent delta − Σ child deltas for uncovered events. Require admission evidence that the extents are ordered, contained and disjoint. Refuse a shared event with its locus. Refuse an uncertifiable partition as unverified.

Neither reading changes the linked-exact sample of LINKED-EXACT.md, and neither is purchased unless a boundary opts in [L23].

**INFERENCE · quote locality.** A window delta reads only debits already recorded by paid events, so any later price for a window purchase can satisfy [L25] if its quote reads only the number of endpoints in the purchase. This page sets no such price.

## Observers

**PROPOSED.** *Participating reports* lists V1's kept and excluded records with roles. *Ordinary* projects each participating run record's end slot (V2) and, for the start itself, the reference end derived under the outcome page. *Account* projects u and H per side and the V5 account-format status by participating record identity, including inapplicable when its test is outside scope (V2, V5, V7). *Comparison* is the verdict of the comparison page on this observation. *Window query* projects the window section's entered status, close and delta per window, under each specified reading.

## Numbers and limits

**INFERENCE.** No number is introduced. The order of the four parts follows [L18]'s (a)–(d). Window counts are not limited here; a maximum count would follow only from a memory or record budget or a chosen export contract.

## Open

A particular physical guard and its cleanup still need independent evidence. Permission and tracking must cover the compared run. Concrete receipt bytes and any new window purchase or price remain to be specified. [L22, L18].

## Rule standing by subject and edge

| Subject | Standing | Bound scope |
|---|---|---|
| V1–V7 | Batch rules for matched origin and explicit holdings | Independent linked evidence, effective checked fields, per-record format status, requests and use. |
| V8, V9 | Memory-pilot rule over the stop-record requirements | Cause, operation, permission and binding. Qualification depends on the supplied evidence for the particular guard. |
| Paid windows | Comparison only; purchase price absent under this descriptor | No price or consumer contract is installed. |
