# 0333 independent blind desk reader — agreement on five normalized predictions; field-level gap

SOURCE: see reader0333-FREEZE.md SHA 423c0fccf5d20f36c7029e83c1096bb012c559ecaf97ad19d8db19d9c8ab5201 and reader0333-FREEZE.sha256, frozen at 2026-12-23T07:10:33Z before opening work/panel/EXPECTED.jsonl. Five exact raw doc hashes and bound E3 page there. I did not work on the author's 0333 model, generator, capture or faults, did not read their report or expected results until the blind forecast was written and hashed. No native execution, no source modification, no external review claim.

## Comparison after freeze

All five source hashes in author EXPECTED match my frozen input hashes. Compare the semantic predictions at the granularity present in normalized EXPECTED:

| Start | Paid (W,C,N), end | Linked sample debit; available | Independent rule word and distinguishing fields | Agreement |
|---|---|---|---|---|
| R10-N | (6,0,6), return9 | (1,0);(95,30) | Rule0 reject position3 non-case/depth0, only header(3,0,v2), discard x1=v0,x2=v1; rule1 three vars, no access | MATCH |
| R18-N | (6,0,6), return11 | (1,0);(97,30) | First reject0 pos1/depth0 different-tag a.0 vs a.1, header only; select1 header then slot(v5), bind x at depth1. Self call prefix5 caller act2 callee3; restart select0 header(v5),slot(v4),payload-header(v4,depth1), no bindings; no jump line | MATCH |
| R13-N | (4,0,4), return11 | (1,0);(97,30) | selected0 variable, second equally applicable not tested, no rejected or accesses | MATCH |
| R23-N | (4,0,4), return option.0(empty) | (1,0);(97,30) | analysis-enter prefix1, subject literal #2, Q-CaseNone at prefix2, no else; call #3 supplies subject paid ordinal2, rule0 var binds builtin none, local #4 | MATCH on normalized fields; origin gap below |
| R11-R | (5,0,5), work cut | (0,0);(0,30) | four reads, then requested(1,0) debit0 at main.c WorkCheck, unreached with ready args v0..v3, argument ordinals2..5; no callee activation, rejected/selected or body | MATCH |

SOURCE/INFERENCE: exact event sites/order, activations null/1/2/3, visit1, cumulative paid pairs, return values/cut and timeline agree. Author rejection and substitution arrays confirm expected written position/depth and no excessive constructor access on mismatched tags. Main call samples correct even in tail jump case (R18) or refused call (R11). Ordinary projections no sample, both observer semantic answers agree. No discrepancy in compared normalized fields. 

## Remaining field-level gap, not asserted native bug

E3-c line71 requires bound_at_prefix on reads of rule variables. My hand predicted f.b1 in R10 at5, f.arg R18 at3, f.b0 R23 at3. Normalized EXPECTED events carry activation/prefix but no bound_at_prefix, so this cannot be counted as proven field comparison solely by this oracle. E3-c L69 and E3-e L150 explicitly say bare none is structural with supplying payment beside it in call argument; L150: "A variable that is bound inside an argument that is a bare none has argument_origin beside argument_paid_event." R23 EXPECTED ready_paid #2 and selected substitution [f.r0.x,builtin none,position1,depth0] confirm producer payment, chosen binder and logical reference, but normalized expected record does not retain argument_origin or argument_paid_event as fields of substitution. Therefore this reader cannot establish whether the author comparator checked these two literal binding fields or whether actual evaluator omitted them; the source page explicitly requires both alongside substitution for bare none. Recommend a separate literal-field comparison in actual record (not a new runtime test) or explicitly label these fields NOT CHECKED. Similarly, quote/PairCheck detailed field construction_affordable and refusal deficits, exact private access names inherited REF, and full published bytes/cleanup not established by this desk comparison. No observed mismatch claimed. 

**Verdict:** all five independent semantic normalized forecasts agree, with precise limits above. No broad reviewer certification of actual runtime or 25 faults; that evidence belongs to author. No change to frozen forecast or authored source.
