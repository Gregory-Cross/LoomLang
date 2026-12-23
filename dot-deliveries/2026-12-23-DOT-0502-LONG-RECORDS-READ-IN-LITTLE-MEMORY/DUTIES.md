# E3 duties grouped by storage obligation
SOURCE: EDITION.md E3-a to E3-h. Classification is INFERENCE; execution coverage below is explicit.
L=line alone, F=line + fixed counters/identity (number bit lengths still grow), V=live values/frames, H=history or replay. "Fixed" counts mathematical variables, not bounded machine bits.
| Duty group | Storage | Implemented |
|---|---|---|
| E3-a domain, declaration identity, admission, sort/choice/descriptor binding, document/observer schedule | V with start | NO |
| E3-d canonical UTF8, sorted fields, LF, number spelling, duplicate fields, exact report | L | LF, strict JSON unique members, no fractions, pre-entry envelope only |
| E3-e common batch/start/observer, constant start_context | F | yes |
| start_context grant, offered, selection, choice names, manifest and admitted_input against actual start | V | NO |
| E3-h row kind, required/conditional members, no extras | L | subset, forbidden interned recursively |
| identity definition, occurrence, site relative to program, activation and visit | V if control reconstructed; H if arbitrary reuses searched | NO |
| source entry/local/literal/let/branch/argument/operand provenance; completed/ready positions and origin/paid_event identities | V if replayed, H otherwise | NO |
| E3-b ordered arguments, suppress later on stop | V | NO |
| price row (unit, tuple, case, arithmetic headers, get/length, wrong kind) | L conditional on trusted reached headers | unit only |
| independently check headers, contributions, digits, arithmetic sizing, order, tuple accesses | V | NO |
| width possible set, deficit image, classification, symbolic deficits | L | NO |
| exact work/construction balances, initial, paid debits, prefix counts, latest, totals and attempted flags | F | yes |
| Quote, WorkCheck/PairCheck, WorkHold, SizePass, ConstructionCheck, FullHold, PositionCheck, Stage, Commit, HostStop, Release phase order and obligations | L | partial commit count/copy/full hold only |
| hold reached/released/consumed, outstanding, held_account/request/trail prefix | L | consumed, outstanding and empty lists only |
| Stage result reference and slots, paid-event publication equivalence, fresh backing | V / H for freshness unless monotone ordinals | commit identity copy only |
| pending frames and completed operands, construction/primitive/loop conditional omission | V | NO |
| primitive route/result_source/position_check | L plus V | NO |
| let extension, rule selection rejected/selected heads, substitution/discarded binding, failure argument details, admitted headers | V | structure ledger only |
| analysis enter/select/cut nesting, identity, access, choice, subject_header and branch binding/origin | V | stack of identity keys only |
| terminal stop cause/phase/axis/limiting scope/schedule and exact interruption semantics | V | prohibits subsequent event, not full cause |
| public projection actual result/stop/failure, linked sample and access sequence | V | projection final only, analysis stack unless failure |
| no omitted/reordered events, exact execution and full byte equality to reference | H if only record known; V plus independent start-derived interpreter/checker if available | NO |
E3-h nested objects include site, paid event, origin, completed operand/argument, ready argument, header, contribution/digit accesses, result/payload sources; all require shape (L) and referent checking (V). Stage/Commit.publication and width_evidence conditional members belong to above duties. Bare none, origin alongside argument_paid_event, and conditional projection accesses remain unchecked. References to other clauses not reproduced here cannot be exhaustively resolved from edition alone.
INFERENCE: arbitrary history queries need historical storage or replay, but correct execution can be verified by lockstep derivation with live state + counters if all semantic rules and start available. Freshness may be compressed by monotone allocated IDs. This diagnostic does not do that. Even one line can be exponentially large in prior sharing (E3-e size of answer); an analysis-stack depth and integer digit length can grow. Thus "constant memory" cannot mean uniform bytes across arbitrary valid E3.
