"""Render the top of the report from the finished frozen scorer outputs."""
import csv
from pathlib import Path
p=Path('evidence/FIXED-PUBLIC-SURVIVORS.tsv')
notes={
'CASE_STAGE_ORDINAL_ONLY':'Assert the staged ordinal at G50 n4, not the final comparison.',
'COERCE_INTERVAL':'Inspect a funded work-refusal image with two endpoints; reject invented exact C.',
'COMPARE_FRESH_SAME_PAYLOAD':'Assert admitted u0 producer, not equal printed payload.',
'DEMAND_GENERIC_AT_ONE':'Assert positive-unit-divisor singleton demand on a funded work refusal.',
'DEMAND_LOWER_SIX':'Assert the 5 lower endpoint on a non-unit funded work refusal.',
'DEMAND_UPPER_PLUS_ONE':'Assert R as upper endpoint on a non-unit funded work refusal.',
'DROP_EXACT_BIND':'Require the symbolic binding even at a singleton clipped deficit.',
'DROP_EXACT_DEMAND_BIND':'Require the symbolic binding even at a singleton cheap demand.',
'DROP_REQUIRED_COMMIT_RECORD':'Assert retained Commit at G06 n1 and G33 n0, not just the accounting.',
'DROP_RIGHT_PRODUCER':'Assert the ordered right producer of a primitive attempt.',
'DROP_SYM_BALANCE':'Inspect binding of effective construction balance on funded work refusal.',
'DROP_SYM_DESCRIPTOR':'Inspect binding of descriptor on funded work refusal.',
'DROP_SYM_EQUATION':'Inspect the Euclidean size/deficit relation binding.',
'DROP_SYM_ROW':'Inspect binding of the funded division row.',
'DROP_SYM_SITE':'Inspect binding of the occurrence in the symbolic proof.',
'DROP_SYM_VISIT':'Inspect binding of the numbered visit in the symbolic proof.',
'FABRICATE_SELECTED_QUOTE':'Assert no private Quote where n0 has no attempted event despite purchased zero.',
'FALSE_SHORT_SIGN':'Inspect the positive-lower endpoint sign in the private width claim.',
'FALSE_SUFFICIENT_SIGN':'Inspect the mixed zero/positive interval sign, which is undetermined.',
'FALSE_ZERO_SIGN':'Inspect the sufficient sign of the all-zero deficit image.',
'FUNDED_FORGET_RELEASE':'Assert Release and the absence of live outstanding work on a funded construction cut.',
'HOLD_ON_REFUSAL':'Assert no Hold on the failed check: independent controls at G15 W3/C1 and G23 W3/C0.',
'HOST_DROP_PAID_RESULT':'Assert retained result in G33 paid Commit, even while physical stop is preserved.',
'HOST_FORGET_RELEASE':'Assert release at reached G32 after-full-hold interruption.',
'HOST_ROLL_BACK_SETTLED_DEBIT':'Inspect final settled ledger at G33; the earlier selected Commit sample is unchanged.',
'NO_INTERVAL':'Assert the clipped interval on a funded work refusal.',
'NO_SIZE_AT_ZERO':'Assert the private SizePass after funded work with C=0.',
'NO_SYMBOLIC_BIND':'Assert exact symbolic obligation on a funded work refusal.',
'OMIT_CERTIFIED_LOWER':'Inspect the certified lower-bound field on a funded work refusal.',
'OMIT_HIGHER_EQUALITY':'Inspect G45 or G51 digit witness for preceding higher equal positions.',
'OMIT_IDENTITY_BINDING':'Inspect both operand bindings in a paid identity witness, not the equal return.',
'OMIT_OTHER_DEFICIT':'Inspect the exact C deficit on a work-primary check; retained C can be zero.',
'ORDER_PROOF_BEFORE_FULL_HOLD':'Assert that the order proof is read under, not before, FullHold.',
'PREFIX_FORGET_ENTRY':'Assert the earlier paid entry in the reached-event prefix.',
'QUOTE_AFTER_CHILD_CUT':'Assert original n0 not quoted after a child cut (e.g. G06).',
'QUOTE_PAYLOAD':'Inspect quote access, not printed return or grant alone.',
'REACH_LATER_AFTER_CHILD_CUT':'Assert later operand does not reach after the earlier-cut child (G05).',
'REFUSE_STAGE':'Assert no Stage at a failed Check, even when returned public refusal agrees.',
'RELEASE_ON_PAIR_REFUSAL':'Assert no Release when failed PairCheck took no hold.',
'REUSE_SIZE_OUTPUT':'Inspect separate funded emission rather than reused read-only sizing output.',
'REVERSE_PAIR_TESTS_ONLY':'Work/C ordering inside the same aggregate PairCheck needs independently ordered test-action evidence; no recorded detail distinguishes it.',
'REVERSE_TUPLE_EVAL':'Inspect the visits of both written fields at P07 n4; staged slots stay in order.',
'REVERSE_TUPLE_FIELDS':'Both available n4 fields refer to the same P07 value. A new distinct-slot formation is needed; varying grants cannot help.',
'SHORT_SELECT_INPUTS':'Inspect the two staged constructed natural origins rather than printed q,r.',
'SIZE_ON_UNPAID':'Check no private SizePass after failing funded WorkCheck at P02 W3/C0.',
'SPURIOUS_SIZE_PASS':'Inspect fixed C-arm private fragments for an unauthorized size pass.',
'STAGE_BEFORE_FULL_HOLD':'Assert the correct paid Stage order in private evidence.',
'STAGE_BEFORE_HOST':'At G32 before-stage host stop inspect absence of Stage, not only the physical cause.',
'SWAP_SYM_ROLES':'Inspect which ordered immutable identity is dividend vs divisor in the symbolic refusal.',
'TUPLE_CHARGE_UNIQUE':'Inspect exact n4 tuple debit or full ledger; n0 sample can precede the undercharged tuple.',
'UNCLIPPED_IMAGE':'Inspect clipped width endpoints using the correct effective C grant.',
'WRAP_CHILD_STOP':'Inspect original child site and visit in the private propagation trace.',
'WRONG_COMPARE_SCANS':'Assert no natural digit access on the paid wrong-kind comparison (G47).',
'WRONG_KIND_CLASSIFIES':'Assert no natural divisor classification on the wrong-kind domain (G15).',
'ZERO_USE_OPERAND_ORIGIN':'Assert descriptor-origin selected quotient field distinct from the reached divisor producer.'
}
with p.open(encoding='utf-8') as f:rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==58
print('| Wrong version with no fixed public notice | Smallest bounded public notice, or missing evidence |')
print('|---|---|')
for r in rows:
 k=r['alternative']
 if r['search_result']=='separator':
  import json
  g=json.loads(r['grant'])
  desc=f"**{r['program']} W={g['W']}, C={g['C']}**, {'ordinary' if r['observer_0_ordinary_1_linked']=='0' else 'linked-exact'}; candidate {r['candidate_rank']} ({r['seed_rows']})."
 else:
  desc=notes[k]+' No public notice in 915 starts.'
 print(f'| `{k}` | {desc} |')
assert set(notes)=={r['alternative'] for r in rows if r['search_result']!='separator'}
