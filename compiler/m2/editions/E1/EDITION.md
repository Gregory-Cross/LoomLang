# E1 · The A-1 program edition

**PROPOSED — Review draft.** A profile selects price rows. A row gives an event's charge or a structural rule. A hold reserves unspent credit. A projection is the purchased observation of a run. A reading is a start's instruction for interpreting it. A receipt identifies a run and its inputs. The descriptor is the exact finite specification encoded by descriptor.json.

SOURCE — P denotes reference/ocaml/src/program.ml at 1c56c6e3837ffafeda026d586b096995c668510d, I denotes reference/ocaml/PROGRAM-INPUT.md and D denotes docs/design/DESIGN.md. Other page names refer to docs/spec/evaluator. PLAN R4:171–185,223–239,271–292 and SPEC-A1 R4:65–80,121–147,160–163,221–235,244–287,410–425 supply the proposed scope. Source rules retain their original standing.

## E1-a · Complete forms in A-1

PROPOSED — Each profile has a unary top entry. Every call matches its definition's arity. A let has an initializer and a body. Each primitive takes two ordered operand sites. Every written operation needs its prerequisite rows even when unreachable. Recognition for diagnosis does not admit an operation for execution.

| Profile | Forms including implicit entry | Ordinary call | Reading | Basis |
|---|---|---|---|---|
| b2-pair | entry, local, literal | none | absent | P353, I49 |
| b3-pair | entry, local, literal, call, let | positive arity | absent | P354,1968–1981, I49,65, CALL:17 |
| b13-pair | entry, local, literal, call, let, prim sub | unary | metered | P357,1142–1162, I134–146 |
| a1-add-pair | entry, local, literal, call, let, prim sub, prim add | unary | metered | b13 forms plus SPEC-A1:67–80,160–163,250–251 |

SOURCE — P1415–1418 checks entry and offer. P1972–1979 excludes nullary calls on call profiles and restricts multi-argument calls there only on non-rule b4. P1151 independently requires unary definitions with a reading. Counted loops require A/B outside this edition (P1155–1162, I139,143).

INFERENCE — CB1's three arguments fit b3. Keep all CB on b3. Restricting calls to the installed arities one and two would lose CB1. Generalizing metered definitions already fails at two parameters.

PROPOSED — The new name preserves b13 and adds two arithmetic rows to its nine. Reuse metered unary validation and statement (null or distinct codes, I145). This costs one AG routing branch and preserves the reader suffix. Adding prices directly to b13 saves the branch but loses the missing-row control at FZ. Omitting readings saves one line per run but creates a separate interpretation for mirrored programs. Revisit wider arity at the first metered multi-argument purchase.

## E1-b · Schedules

PROPOSED — All profiles admit no-external-interruption. Only metered profiles also admit an object with selection [definition, occurrence, positive visit], after equal to before-quote and a cause. Select a priced site or the top entry and a positive visit. Interrupt only if that visit is reached. Admission checks eligibility without requiring reachability (P1163–1175,3526–3555). An earlier cut or a never-reached second visit leaves the timer unfired. AG includes Add in the priced-site test. No hold or commit schedule. G34 exercises the scheduled interruption.

SOURCE — P880–902,1163–1175,3526–3550,3695–3703,3945–3952. B8 has a full-hold stop. Sub checks before quoting at P4063, measures at 4191 and proceeds straight from FullHold to staging at 4203–4209.

INFERENCE — A funded Sub defeats a parser-only extension. Supporting hold uniformly would add arithmetic interruption and release paths and tests for both primitives now. It saves scripted expectations there but leaves b3 and b13 needing scripts. Before-quote needs no new hold path. FZ maintains one producer under SPEC-A1:412–425. Revisit when repeated new-profile controls justify the extra reference paths.

PROPOSED — For every after-hold expectation use FZ's bound script. Bind the reference prefix before the funded event, site, visit, cause, phase and outstanding full pair. Keep quote, checks and hold evidence, record HostStop at after_full_hold, discard staging, Release, unwind and project interruption. Use stack guard on depth stops subject to G3's field review. Apply E1-e. An after-commit plant keeps the paid event. Record producer and keys per variant (PLAN:291–292).

## E1-c · Descriptor and replay

PROPOSED — descriptor.json SHA-256 is `5b8894baa252169b53590f420b4e339d1ddfba96bb7870c6ae7f578bcbfc184b`. Compact JSON, recursively sorted keys by Unicode scalar value, UTF-8 without BOM, literal non-ASCII, comma and colon separators without spaces, one final LF. No self-hash field. checks.json binds each mixed example by its exact bytes.

SOURCE — I22, P632–636 and all 18 b2, 28 b3 and 27 b13 documents show the three descriptor fields and placeholder values K0 and H0. P683–691 accepts declarations as an object or list. The installed metered b13 sources use empty lists. M2-offer-1 requires an empty object (SPEC-A1:250–252).

PROPOSED — Retain K0/H0 and profile in the offer. Require the recomputed descriptor digest, the image manifest digest for the descriptor and the run receipt’s descriptor digest each to equal the independent edition pin above. For the metered mixed examples also require fixture_key to equal batch + '/' + start + '@' + that full lowercase digest before replay. Reject missing or stale keys. The reference checks family and invocation agreement (P5199–5210), so the replay check supplies this extra binding. The rule leaves installed keys and the two unmetered examples alone. Bind image, exact source and emitted offer digests, profile, complete key including reading and variant, observer and expected stream digest. Reject missing or inconsistent bindings before comparison. Require exit 0 and byte equality of complete ordered canonical streams through the final line. Bind any empty-object conversion separately from its source. One offered handle, natural pool, empty declarations object and 8,000,000-byte frame. No rewriting old captures.

INFERENCE — A changed byte behind unchanged placeholders requires external verification. This costs a digest comparison per replay. Real hashes in offers alone or in both places need new reference validation now and change copied contexts at freeze. Reconsider for a consumer without receipts. No new descriptor key or reader field.

## E1-d · Refusals and rows

SOURCE — P5199–5212 validates input and call scope. P2037–2051,2355–2387 assembles configuration, selection, admission including handles, then profile checks. Selection may establish configuration or admission. An unknown profile is configuration. Collection order gives no winner. On covered A-1 documents zero grounds allows entry, one defined ground gives one pre-entry report, multiple grounds give tool error 2 (P1801–1822,5222–5254, I55–65). Unknown selected occurrence and zero visit together suffice. Malformed input fails separately.

PROPOSED — Preserve that classification. A recognized missing operation row gives one profile ground per occurrence before entry (P1947–1965, I61, D1927). A first-category shortcut would save collection work but change multi-fault outcomes immediately.

SOURCE — Row definitions follow P1 union.json and the following pages. Structural rows have no separate invoice.

| Row | Rule or (work, construction) | Source |
|---|---|---|
| top.entry | bind once at commit (1,0) | ENTRY:7 |
| literal.read | each reached pool read (1,0) | LITERAL:7 |
| local.read | each reached binding read (1,0) | LOCAL:7 |
| call.ordinary | all k positive positions obtained, includes callee entry (1,0) | CALL:11–19,27–31 |
| arguments.order | structural, once left to right, concatenate prefixes until first stop | ARGS:7–11 |
| let | structural, initialize once, extend, body, discharge and forward | LET:5–13 |
| return.transfer.propagate | structural, transfer and forward result or original stop and prefix | CALL:11–21 |
| add.natural | R=m+1, z=x+y | ADD:7–11, D1966 |
| sub.natural | R=a, z=max(x−y,0) | SUB:11–18,24–35, FUELED-RUN:48–69, D1967 |
| add.wrong-kind | (h(x)+h(y)+1,0), admitted none | D1958,1965 |
| sub.wrong-kind | (h(x)+h(y)+1,0), admitted none | D1958,1965 |

SOURCE — Each quoted position requires a distinct earlier paid event across the run even on refusal. A local read, literal or primitive supplies its own commit, including Add and Sub. A returned call supplies the call's own commit. A let takes its body's producer recursively. Record that event at the producing commit in the position fixed by the written program. Before affordability at every reached quote, require distinct live unassigned tickets held by their respective position cells and equality of each ticket's witness to that position's recorded producer. Then mark the tickets assigned. Assignment moves with the ticket until retirement (SPEC-A1 R4:318–322). Aliasing saves no position. A child stop suppresses the enclosing quote. No second body entry charge.

SOURCE — bits(0)=1, otherwise binary length. a=bits(x), b=bits(y), m=max(a,b), p=bits(2(a+b+2)). Quote w=a+b+R+4p+2(m+1) from headers only. If W<w report work first and w−W. Add S is {a+1} for a=b≥2 and {m,m+1} otherwise. Sub S is {1} for a<b, [1,max(1,a−1)] for a=b, [1,a] for a=b+1 and {a−1,a} otherwise. Intervals include endpoints. Keep D={max(0,s−C) for s in S}, min D, sufficient if max D=0, short if min D>0, otherwise undetermined. A singleton certifies the deficit. Retain max(0,bits(z)−C) symbolically bound to descriptor, row, reached event, ordered immutable references and effective C. No payload scan.

SOURCE — Otherwise hold (w,0), measure c=bits(z) read-only even at C=0. If C<c report construction, c−C and zero work deficit, then release. Otherwise hold the full pair and required capacity, stage privately and commit result, record and debit together. Refusal spends neither component and keeps the prefix (D1927,1952–1958, SPEC-A1:221–235).

INFERENCE — AW13 and AW14 have a=b=33, p=8, R=34, w=200 and c=34. At the operation (199,33) reports work with S={34}, D={1}. (200,33) reports construction and releases. Add paid prefix costs to initial grants. Construction-first would read unfunded digits and misclassify AW13.

## E1-e · Observer table

PROPOSED — Both means ordinary and linked-exact. R means exactly one check-reader after one projection on return, execution refusal or interruption. Exhaustion gives unknown, interruption unknown with cause. N ends at projection. Every pre-entry report stands alone even if it contains a reading field. Internal negative controls use their own detectors. See I57–58,134–154, P1895–1912,2341–2353,5158–5182 and R4 reading note §1.

| Population | Purchases and suffix |
|---|---|
| Every step | Both, b2 T01–T18 N. Preserve five M1 subjects and G2's 95 measured rows separately. Repeat earlier populations. |
| A-1a | Both, b13 G24–G33, X01–X08 and SELECTED-ENTRY R, plus AG, AW and MR |
| AG | Both, 11 Add on a1-add-pair and 3 Sub on b13 R, unadmitted handle pre-entry |
| AW | Both, 01–04 and 13–14 Add on a1-add-pair, 05–12 Sub on b13 R. Keep 14 obligations and map duplicate evidence explicitly. |
| MR | Both, b13 missing Add, pre-entry only |
| A-1b | Both, b3 G01–G15 and G18–G28 N, CB1–4 and CB3x on b3 N. b13 G35–G37 and X14–X16 R subject to X16 below. CP1 and CP3a/b use metered Sub, CP4 follows CB4, CA1 uses ordinary calls. CV1 buys linked-exact visits 1 and 2 separately. |
| A-1c | Both, b3 G16–G17 N, b13 G34, G38–G40 and DC controls R where entered. G40 missing W pre-entry. |
| Graph and obtained | ordinary and trial-exact, own conventions. 11+3 graph mirrors get fresh program records. 5+28 obtained and 18 grid starts supply harness evidence only. |

SOURCE — X16 ordinary ignores dq and returns 0. Linked-exact gives configuration unknown-occurrence without projection or reader (SPEC-A1:133). A B3 interruption such as CB3 ends at projection. A B13 staging interruption owes the line.

INFERENCE — An unconditional suffix saves a branch but breaks X16 and CB3. Testing reading presence after entry preserves exact comparison at FZ.

## E1-f · MR and changed records

PROPOSED — AG recognizes shared metered prim add syntax alongside sub (P594–602,1154,1173), preserves b13's rows, adds a1-add-pair to rows and metered routing, and checks required rows even with a reading. P2362–2374 currently bypasses profile_faults. Use the located profile missing-operation-row convention at P2375–2384 for a single missing Add on b13. Use valid selection, grants and handles. No fifth profile. Confirm this route before FZ. Return any conflict to Claude A.

INFERENCE — No current profile provides MR. Today b13 rejects Add during decoding. Under AG the same syntax yields a profile report on b13 and runs with ample credit on a1-add-pair. Simply adding a row name misses the reading-path check. A separate negative profile would need another offer spelling and future compatibility checks contrary to SPEC-A1:251.

PROPOSED — No unchanged M1, b2, b3 or metered b13 purchase gains a row. CB3's controlled before-commit stop replaces the diagnostic only for the new control (SPEC-A1:332–334). Preserve the original. Newly supported Add purchases are AG's exact, work-short, construction-short, equal parameter, equal literal, carry, unadmitted handle, entry cut, local cut, literal cut and paid-local-before-Add-cut, AW01–04 and AW13–14, and MIX4. MR-example demonstrates the b13 side. These are fresh identities. Freeze all 29 AG/AW/MR obligations before A-1a authoring, including unchanged Sub cases. Compare exact keys, retain old editions and refreeze each changed record separately. A mutable table saves storage but loses the first changed refusal's evidence.

## E1-g · Domains and desk evidence

INFERENCE — Natural inputs, pool literals, bindings, natural arithmetic and forwarding through calls preserve natural values inductively. Neither wrong-kind edge can execute. Keep both definitions with no A-1 code. An impossible reach is an internal fault. h is natural width or one for tuple or built-in none when defined. Dropping the two rows saves two entries now but loses the shared contract at B11 G01. A-2 first implements them. Nullary price, input extensions, other case contributions and choice scope remain open (PLAN:234–239). Reject k=0 outside this fragment.

SOURCE — checks.json records author desk results. At every ordered width pair 1 through 97 the check compares both endpoints of each operand interval against a second transcription using binary string lengths and exact result extrema. The eight descriptor plants and three suffix plants are listed individually. For both recorded observers of primitive-cut, Sub commits at 4 and the call refuses for work. Substitution of the earlier local read at 2 fails producer equality even though both publish v0 and the read is paid and unused by any other call. The desk check also rejects the three stale mixed keys. M1 overlap uses INTERFACE.md:36–41 and m1_runtime.c:29–31.

INFERENCE — Sum and truncated difference attain every intermediate integer between the extrema, so the intervening widths give exactly S. The construction checks sample endpoints, without exhaustive value coverage. Future forms are inferred from prerequisites and P1's A-2 and A-3 entries. Check actual syntax again when those descriptors exist.

PROPOSED — mixed/ contains four starts and a negative companion. Expect MIX1 and MIX2 to read 5, MIX3 to compute 1−1=0 and MIX4 to compute 1+1=2. Both metered examples have null statements. Buy both program observers. These examples exercise profile routing within A-1a's forms. **NOT RUN** — AG owns reference execution and A-1a owns compiled replay. Codex C reviews, Claude Arch checks conflicts and Codex Y confirms paths before authorized application. No gate closes here.
