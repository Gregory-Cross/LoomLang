# 0333 blind independent five-start predictions (before opening author EXPECTED)

SOURCE: pinned E3/EDITION.md SHA 877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564; raw panel input hashes:
- R10-N 199001f2fcdbca23d60222a74a9caf987ed08ffb63b9542d706e57a0dd07c074
- R18-N c1ad44cac6e674295867c10f7f898d7409607db8898bbbd8de6db9cbb9123123
- R13-N 65b66c531cd4dd105d473a3423e4038e951dbce1a6cd84c8aebb61dba95100ec
- R23-N 220a7f53a1f479ec5fe2ef071fe44e2a5028c744a0d1c2fa485ef03832b00351
- R11-R 3daba905741fb329940b45a23a55b6994b25adffa0616e8560ea59b0716a57f3

Only these documents and E3 page inspected. H0,K0 are labels (L15); external descriptor binding/admission assumed. L23–51: each entry/read/call (1,0), analysis/matching structural; L29,30 ordered arguments, one paid call after them; L3,71,75,77 activation order, bind prefix, restart each rule set from zero and tail jump no additional fee. L124,128,130,132,148–150 commit/WorkCheck records, L122 samples. Hand predictions below. All paid events visit1 in these starts. Entry activation null, body activation1, caller act1 then callee act2; every paid event has Quote+PairCheck+FullHold+Stage+Commit as applicable, debit(1,0), construction zero, cumulative ordinals and balances increment by one W. Structural lines do not change paid prefix. No new pooled contents formed, no numeric zero. Available after ordinal k = [grantW−k,30]. All projections public_actions=[], later_readable_state={}; ordinary no sample; linked sample for main.c, visit1, immediately after call commit or (0,0) and final available if no commit. Exact byte schema for private access reference spellings depends on REF, not supplied here solely by edition; predict semantic read order and binding evidence, not invented fields.

## R10-N
- paid order: entry(null) #1; main.x1 literal7 act1 #2; main.x2 literal8 #3; main.x3 literal9 #4; main.c call f(7,8,9) act1 #5; rule-selection act1/callee2 at prefix5 ([95,30]); f.b1 local f.r1.x3 act2 #6, bound_at_prefix5.
- rule0 parameter1 variable x1 tentatively binds7; position2 x2 binds8; position3 constructor a.0 on natural9 fails kind, failing_position=3, payload_depth=0, reason=non-case, no case slot read or descent, discarded tentative x1/x2 (in order). Rule1 variables positions1,2,3 all match and bind 7,8,9 respectively; first complete selected rule1, body b1, no rejected rule after it. Rule0 body b0 not visited. Caller ready args in this order, supplying event ordinals 2,3,4, rule1 bindings have corresponding argument events. 
- total W6,C0,N6, return natural9; ordinary {result:9,...}; linked adds selected_debit [1,0], available [95,30]; final [94,30]. Natural projection payload only.

## R18-N
- entry #1; main.x1 literal v6=a.1(a.0(empty)) act1 #2; main.c call f(v6) act1 #3; rule-selection act1/callee2 prefix3, avail[97,30].
- rule0 at position1 tests kind and full tag; outer a.1≠a.0, reason different-tag, expected a.0 observed a.1, depth0; no payload read and no discarded binding. Rule1 checks a.1 header/tag then follows one slot to v5=a.0(empty), variable x binds v5. Selected rule1 body again. 
- f.arg local act2 #4, bound_at_prefix3, returns v5. f.again self-call f(v5) act2 #5, fresh callee activation3 (tail jump is recorded exactly as call; no extra entry). Second rule-selection act2/callee3 prefix5, avail[95,30]. It restarts from rule0: a.0 matches and explicit empty payload is tested after reading case slot, payload header/empty tuple check, no substitution; selected body b0, no rejected rule, rule1 not tested. f.b0 literal11 act3 #6. 
- total W6,C0,N6; return11. Selected main.c ordinal3 debit[1,0] available[97,30]; final[94,30]. No unmatched, no recursion return extra fee or jump-specific record.

## R13-N
- entry #1; main.x1 literal7 #2; main.c call f(7) act1 #3; rule-selection act1/callee2, prefix3 [97,30]. Both written heads variable and both fit but only rule0 tested/selected, substitution x=7, supplied by #2; no later-head access, no rejected rule. f.b0 literal11 act2 #4; b1 literal12 never reached.
- total W4,C0,N4; return11. Selected debit[1,0], available[97,30]; final[96,30].

## R23-N
- entry #1; main.x1 analysis-enter act1 visit1 (prefix_before=1, avail[99,30]); main.subj literal7 act1 #2; analysis-select prefix2 [98,30], natural subject wrong choice a, selection kind Q-CaseNone, structural option.0(empty), no payload read and else literal8 skipped. None origin structural (main.x1 visit1,act1); supplying paid event #2 from outside subject. L9,69 preserve bare none origin; supplying payment stands beside origin in call argument only, no new paid event for analysis. 
- main.c call f(none) act1 #3, rule-selection act1/callee2 at prefix3 [97,30], ready arg none with both argument_origin structural and argument_paid_event #2. Rule0 variable x binds none, first match body b0; substitution preserves argument_origin beside argument_paid_event (L150). No rejected head. f.b0 local f.r0.x act2 #4, bound_at_prefix3. 
- total W4,C0,N4, result string "option.0(⟨⟩)" and projection access pattern case header, slot, empty tuple header. Selected debit[1,0], available[97,30]; final[96,30]. No pre-entry on bare none, no added call/body charge or case formation.

## R11-R
- grant W5,C30. entry #1 and main.x1,x2,x3,x4 literals 7,8,9,10 act1 ordinals #2,#3,#4,#5. Balance [0,30]. main.c reached visit1 act1 with all four arguments; Quote requested[1,0], PairCheck work_affordable=false construction_affordable=true (L124), work deficit1,C deficit0; no FullHold/Stage/Commit/debit at refused call. Terminal work refusal, committed_prefix=5, committed_pair=[5,0], available[0,30], no outstanding hold. 
- Immediately after refused event rule-selection unreached phase WorkCheck, caller main.c act1 visit1,target f, ready arguments all four supplied events #2..5; no callee_activation, call_commit_ordinal, rejected/selected/failure. No head at all tested (rule0 would fail fourth position only if paid but not here); no rule body or extra activation. No pending analysis subjects. Projection stop axis work (exact wire spelling may be inherited REF); ordinary no sample, linked selection never commits => selected_debit [0,0], available [0,30]. W5,C0,N5, six private event reaches (5 paid+1 refused), no result or unmatched failure.

INFERENCE: every normal start is precisely funded by 100W/30C; R11-R only stop. Expected matched rule words [1],[1,0],[0],[0], and unreached only. Unknown from supplied page alone: exact access record key names and certain header/slot field-level subaccesses inherited REF (L150), order of rule variable records beyond written position if REF specifies additional encoding; don't claim byte complete private record prediction. No native execution.
