# Sentence-by-sentence authority map (scoped to calls and resource/record rules)
SOURCE: The following are direct readings of the named bound files. No adoption inferred from “PROPOSED” pages. All locations original line numbers or section headings.

| Location | Operative statement and standing | Consequence |
|---|---|---|
| docs/design/DESIGN.md §8.2, lines1140–1152 | reference is call by value, arguments before operation left-to-right; reference fixed; compiled must agree [decided]; particular discussion of compiled self-tail stack points to §10.5 [proposed] | order matters, not a source-level permission to erase argument work |
| DESIGN §8.3,1154–55 | argument runs on each reached operation; variable names bound value in activation; only explicit binding shares [proposed] | extra reads/argument positions charged separately |
| DESIGN §10.5,1497 sentence1 | classify each admitted site once including guards/checks independently of build [proposed] | compiler does not freely choose eligibility |
| §10.5,1497 sentence2 | target must be enclosing definition, outside bound arguments/count loops, whole value and no residual operation, binding, guard, result check, memo installation or handler [proposed] | lexical tail alone insufficient |
| §10.5,1497 sentence3 | root/rule-body root; descend only let bodies and case arms/else [proposed] | syntax witness |
| §10.5,1497 sentences4–5 | use-once finish is operation; ordinary local release not operation [proposed] | pending linear consumption prohibits jump |
| §10.5,1497 last sentence | result-map return check and memo completion exclude jumps [proposed] | don't erase post-return action |
| §10.5,1499 sentences1–2 | self tail call adds nothing to compiled call stack; excludes cross-definition and function-valued calls [decided] | present owner stack decision |
| §10.5,1499 sentences3–5 | initial depth1; self preserves; all other calls add one; all checked compiled stack limits/bounds count only counted activations [proposed] | even/odd grows logical depth |
| §10.5,1499 sentences6–8 | helpers still reserved; agreement §§8.10,8.12; no heap/helper-depth/termination claim [proposed] | bounded depth alone not bounded bytes |
| §10.5,1501 | report eligibility, residual action and actual jump; between-definition cycle reported ordinary with depth cost; check admitted program and emitted control flow [proposed] | separate build/report validation |
| DESIGN §15.6/1879, §15.13/1919 | milestone B partial evaluator supports self/mutual unary and exact naturals; prior price and record distinct [built partial] | not a promise of native SCC support |
| compiler/m2/editions/E3/EDITION.md line3 | draft edition; activation includes replacement at jump; numbering from committed calls, entry activation1 [PROPOSED] | jumped activations still receive fresh ordinal |
| E3-b line30 | ordinary call 1/0 after k≥1 operands, includes callee entry; each argument needs distinct earlier paid event [SOURCE of draft row] | no extra callee-entry charge; inserted pad reads are real |
| E3-b line42 | let structural, initializer evaluated once, body read paid separately | no hidden read coalescing |
| E3-c line69 | bare none allowed for calls; nested call supplies caller-site Commit even through jumps; distinct argument receipts, no mark before all checks | preserve caller receipt/lineage |
| E3-c line75 | charge once, then transfer; ruled matching after commit; failure preserves paid call, ordered argument vector, empty held | no rule/failure semantics dropped |
| E3-c line77 sentence1 | only self in whole-result position through plain/rule root, lets, selected continuations, no residual | mirrors Design scope |
| E3-c line77 sentences2–3 | stage all arguments; release nested binders then parameters in reverse; check before writes; replace activation/keep depth; other calls grow depth | proof needs actual owner transfer |
| E3-c line77 sentence4–5 | preserve creator for return and latest incoming call for failure; check visits/frame/ticket bounds separately; no capacity claim | cannot just replace stack by pointer without lineage |
| E3-e line132 | entry activation null; Commit activation1 | observable numbering |
| E3-e line136 | jump leaves no mark; same call record with next activation number | depth inferred from source, not directly recorded |
| E3 final line164 | reference has no frame limit; compiled has one; controlled stack stop never agreement; self tail never meets it | resource qualification distinct |
| cloud-deliveries/2026-12-23-limit-on-live-memory/text/EDITION.md L-a | explicit draft, no adoption; L added after E3; older profiles unchanged; fresh names; W/C unchanged | actual base run cannot measure L |
| same L-b table, paragraphs | scope ends at return/jump, old/new operands retained during Commit; ordinary caller held, jump ends old activation bindings | separate live values and frame reservation |
| L-c room | room=1+k+max static places; rules add variables; all arms count; R sum of open rooms; jump takes old room | draft count includes unused branches |
| L-c growth row, L-d | ordinary call g=target room, self jump g=0; check W,C then positive growth L before Commit | extending to differing room needs new growth rule |
| L-e | positive growth LiveCheck contains V,R,g,L; largest_alive checked committed peak, no mark for g0 | records would change for cross-tail optimization in live profile |
| review-of-live-memory/REPORT.md owner q4 | keep for now; even/odd n100 983 vs one flag 26 from their draft tests; making cross-tail free may help but every compiler must implement it | related reported result, not replayed here |
| limit-on-live-memory/text/DEFINITIONS.md end §1 | unpatched base retains old holders for self-tail, record doesn't show; patch adds release for new profile | actual E3 W/C and result cannot certify physical stack or draft L |
| review-of-live-memory/REPORT.md and patch/PATCH.md | draft patch RETURN: room computation repeated shared graph path exponential; text/proof nits and fixes, not adopted | do not install or claim validated implementation |
| dot-deliveries/...0344.../REPORT.md | prior independent symbolic model partial, no full admission/record bytes; live drafts never actually executed in that card | current model restricted; compare only supported fragment |
| DESIGN §§8.10,8.12 lines1242–1292 | established agreement requires requests in order, related outcome, use-once per value/activation; eligible resource stop incomplete not agreement; manifest, bound, prefix and held evidence required [decided] | equal returned number on two differently priced source programs is only result equality, not compiler agreement |
| DESIGN §15.13 line1995 | proposed ceiling I+C0+B where bookkeeping B depends on W even if no formations; construction debit can exceed new cells on hits | W/C alone not actual live storage |
