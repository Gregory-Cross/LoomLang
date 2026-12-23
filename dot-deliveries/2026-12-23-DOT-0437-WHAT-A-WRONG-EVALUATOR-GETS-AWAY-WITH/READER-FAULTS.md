Independent reader's 20 hypotheses supplied via coordinator privately (reader was read-only; did not inspect source, bank or results). Literal scope: hypothesized effects, not defects established in any evaluator.
R01 entry activation1 not null.
R02 deduplicate repeated written local operand in add(P,P).
R03 add reserve max width rather than max+1.
R04 sub(1,2) signed rather than truncating to zero.
R05 refused arithmetic peeks digits, leaks size before work.
R06 case contribution follows nested payload width rather than contribution1.
R07 tuple deduplicates slots.
R08 intern/reuse equal empty tuple formation.
R09 same-width compare continues beyond first difference.
R10 unequal-width compare emits digit reads.
R11 empty tuple get outside incorrectly reads index.
R12 get index0 treated as outside/one-based.
R13 paired both-short axes choose construction instead of work.
R14 wrong-choice analysis enters else rather than structural none.
R15 nested call ready argument provenance uses final local rather than caller's written call Commit.
R16 failed multi-position rule loses discarded binding before later match.
R17 unmatched rule reported pre-entry rather than after paid call.
R18 full hold stop releases twice.
R19 selected linked sample overwritten by final balances.
R20 ordinary unknown selection erroneously refused instead of executing.
Reader-mutants execute these as conditional **wire effects** (first discrepancy only, no downstream semantics). Some overlap primary AST rules, some differ. The honest measure is record detectability on the prechosen enlarged set, conditional on fault represented by the explicit wire change; not a 20 independent end-to-end engine mutation experiment. No feedback from these hypotheses used to select the covering documents. For R05, R09, R10 physical reads that are not reported cannot be detected by wire comparison; here a reported leak/read is modeled. R06 only admitted pool nested payload is recognized, not all dynamically formed nests. R15 ordinal+1 is a distinguishing incorrect origin, not a full reproduction of final local selection; R17 marks rule-selection wrongly pre-entry instead of recreating complete erroneous admission. Any absent hit is unknown if predicate incomplete. Other predicates have exact first visible member corrections.
