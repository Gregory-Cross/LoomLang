"""Source-anchored R2 map. Inherited unaltered rows stay exact. No model run."""
import argparse,csv
from pathlib import Path

P=argparse.ArgumentParser()
P.add_argument('previous',type=Path)
P.add_argument('output',type=Path)
A=P.parse_args()
def tsv(p):
 with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def write(p,header,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(header);w.writerows(rows)
def save(p,rows):
 write(p,rows[0].keys(),(r.values() for r in rows))

original=tsv(A.previous/'evidence/CLAUSES.tsv')
old={q['id']:q for q in original}
rule={r:{**q} for r,q in old.items()}
prevs={r['id']:r['one_changed_rule'] for r in tsv(A.previous/'evidence/ALTERNATIVES.tsv')}
alts=dict(prevs)
edits=[]
def replace(k,sel,m,d):
 q=rule[k]
 new={**q,'selector':sel,'alternatives':m,'assertion':d}
 rule[k]=new
 edits.append([k,'refocus/split',q['alternatives'],m,d])
def add(k,base,sel,m,d):
 assert k not in rule
 rule[k]={**old[base],'id':k,'selector':sel,'alternatives':m,'assertion':d}
 edits.append([k,'new consequence',base,m,d])
def extra(k,d):
 assert k not in alts
 alts[k]=d
def modify(k,d):assert k in alts;alts[k]=d
alts['HOLD_ON_REFUSAL']=alts.pop('HOLD_ON_PAIR_REFUSAL')
modify('HOLD_ON_REFUSAL','Insert just an illegal reservation at a failed check, without stage, release or settled charge; FullHold on paired and simple checks, WorkHold on funded WorkCheck.')
for k,q in list(rule.items()):
 if 'HOLD_ON_PAIR_REFUSAL' in q['alternatives']:
  replace(k,q['selector'],q['alternatives'].replace('HOLD_ON_PAIR_REFUSAL','HOLD_ON_REFUSAL'),q['assertion'])
modify('SIZE_ON_UNPAID','Do a read-only size pass after funded WorkCheck refusal; preserve both cheap deficit fields, with no hold, stage, release or debit.')
extra('ZERO_SELECTED_CHILD_CELL','Add one construction cell for selecting the quotient child in the original zero-divisor quote. Do not change work, reference choices or request count.')
extra('ALTER_SELECTED_COMMIT_DEBIT','Increase just the work component in the purchased selected-Commit debit by one. Leave the true Commit, sample timestamp, available pair and result alone.')
extra('ROLL_BACK_PRIOR_OPERAND','Refund an earlier paid operand of a later-cut primitive; leave its historical Commit record, the actual cut and prior entry alone.')
extra('DROP_REQUIRED_COMMIT_RECORD','Delete only the required retained Commit list entry of an earlier paid operand on a later operand cut or of the selected event on after_commit; keep actual accounting and the sample.')
extra('REVERSE_PAIR_TESTS_ONLY','Compute construction comparison before work inside atomic PairCheck; retain work as primary, both exact deficits and the same recorded aggregate fragment.')
extra('CASE_STAGE_ORDINAL_ONLY','Stage the next valid ordinal for a written case, using the very same resolved choice and payload; charge and phase sequence unchanged.')
extra('HOST_DROP_SELECTED_SAMPLE','Remove just the bought linked-exact sample at a reached physical after_commit; keep true Commit, balances and physical stop.')
extra('UNEARNED_SELECTION_C','Add one construction cell to a priced reference selection (wrong-kind result, entry, literal or local), without changing its work or selected reference.')
extra('HOST_DROP_PAID_RESULT','Drop just the committed result from its retained Commit record after a physical after_commit, not the event, debit or bought fields.')
extra('HOST_ROLL_BACK_SETTLED_DEBIT','Refund the actual selected Commit debit after the physical after_commit cut, leaving the retained record and committed sample untouched so the ledger isolates the loss.')

replace('D02.a','ev:funded:paid','FUNDED_SPEND_FIVE','Exact measured construction on the paid funded arm.')
add('D02.a.short','D02.a','ev:short:paid','SHORT_FIXED_FIVE','Exact width-definite construction on the paid short arm.')
replace('D05.a','ev:funded:width1','WIDTH_ONE_IS_ZERO','Positive width-one comparison is performed.')
add('D05.a.use','D05.a','ev:funded:width1','WIDTH_ONE_IGNORE_IDENTITY','The actual width-one comparison result is used.')
replace('D09','ev:funded:work_refusal','SIZE_ON_UNPAID','Unpaid work check forbids scratch-only normalized sizing; no hold or stage changed.')
replace('D11','ev:funded:cons_refusal','KEEP_WORK_ON_C_REFUSAL','A construction refusal does not charge held work.')
add('D11.release','D11','ev:funded:cons_refusal','FUNDED_FORGET_RELEASE','A construction refusal releases the outstanding work reservation.')
replace('D23','ev:funded:work_refusal','SIZE_ON_UNPAID','On work refusal there is no size pass, isolated from the hold and stage.')
add('D23.hold','D23','ev:funded:work_refusal','HOLD_ON_REFUSAL','On work refusal there is no work hold, isolated from sizing and staging.')
add('D23.stage','D23','ev:funded:work_refusal','REFUSE_STAGE','On work refusal there is no stage, isolated from sizing and holding.')
add('D23.debit','D23','ev:funded:work_refusal','—','See ranked cap inventory: no work or construction charge even if refusal evidence is emitted.')
rule['D23.debit']['selector']='absent'
replace('D24','ev:funded:cons_refusal','FUNDED_FORGET_RELEASE','Release the held work after the construction refusal.')
add('D24.debit','D24','ev:funded:cons_refusal','KEEP_WORK_ON_C_REFUSAL','Do not settle a charge on construction refusal.')
add('D24.size','D24','ev:funded:cons_refusal','FUNDED_BOUND_AS_CHARGE','Deficit uses measured construction rather than the safe bound.')
add('D25.b.record','D25.b','ev:funded,short:host_commit','DROP_REQUIRED_COMMIT_RECORD','Keep the paid Commit record on a reached after-Commit positive-division stop.')
replace('Z02.b','ev:zero:paid','ZERO_SELECTED_CHILD_CELL','A selected child adds no construction charge inside the original quote.')
replace('Z09.b','ev:zero:paid','DUPLICATE_DIVISION_EVENT','A successful zero request publishes once, with no second requested event after Commit.')
add('Z07.order','Z07','ev:zero:any','REVERSE_PAIR_TESTS_ONLY','The paired work comparison precedes construction, distinct from its primary cause.')
add('Z09.a.hold','Z09.a','ev:zero:pair_refusal','HOLD_ON_REFUSAL','No reservation on a failed zero PairCheck.')
add('Z09.a.stage','Z09.a','ev:zero:pair_refusal','REFUSE_STAGE','No staging on a failed zero PairCheck, independent of the reservation.')
add('C11.order','C11.b','ev:cmp_equal,cmp_different:any','REVERSE_PAIR_TESTS_ONLY','Keep component comparison order separable from the primary work cause.')
replace('K01','ev:wrong:paid','WRONG_RESULT_TUPLE','Select the admitted none on successful wrong-kind payment.')
add('K01.domain','K01','ev:wrong:wrong_div','ZERO_BEFORE_KIND','Dispatch on kind before trying a zero-divisor route.')
replace('K03','ev:wrong:any','WRONG_PRICE_NO_UNIT','One work unit pays for the selected wrong-kind result, in addition to both input contributions.')
add('K03.c','K03','ev:wrong:any','UNEARNED_SELECTION_C','Wrong-kind selection has zero construction, independent of work.')
replace('K04','ev:wrong:work_refusal','REFUSE_STAGE','A wrong-kind WorkCheck refusal does not stage.')
add('K04.hold','K04','ev:wrong:work_refusal','HOLD_ON_REFUSAL','A wrong-kind WorkCheck refusal does not reserve a hold.')
add('K04.deficit','K04','ev:wrong:work_refusal','OMIT_OTHER_DEFICIT','The refusal records its exact construction deficit of zero.')
add('R06.a.c','R06.a','ev:entry:any','UNEARNED_SELECTION_C','Entry has zero construction.')
add('R06.b.hold','R06.b','ev:entry:work_refusal','HOLD_ON_REFUSAL','A refused entry does not reserve.')
add('R07.a.c','R07.a','ev:literal:any','UNEARNED_SELECTION_C','Literal read has zero construction.')
add('R07.b.hold','R07.b','ev:literal:work_refusal','HOLD_ON_REFUSAL','A refused literal retains no hold.')
add('R08.a.c','R08.a','ev:local:any','UNEARNED_SELECTION_C','Local read has zero construction.')
add('R08.c','R08.a','ev:local:work_refusal','REFUSE_STAGE','A refused local never stages a value.')
add('R08.d','R08.a','ev:local:work_refusal','HOLD_ON_REFUSAL','A refused local never reserves a hold.')
add('R09.d','R09.a','flow:prior_paid_operand_cut','ROLL_BACK_PRIOR_OPERAND','An actually paid earlier child stays paid after a later operand cuts, keyed by its own site/visit.')
add('R09.e','R09.a','flow:prior_paid_operand_cut','DROP_REQUIRED_COMMIT_RECORD','Retain the earlier paid child Commit record, independently of the debit.')
add('R14.d','R14.a','ev:case_form:paid','CASE_STAGE_ORDINAL_ONLY','Stage the written resolved ordinal, independently of price, timing, choice and payload.')
add('R23.c','R23.a','ev:pair:any','REVERSE_PAIR_TESTS_ONLY','Place work comparison first inside the compound fragment; current record cannot identify this order by itself.')
replace('R27','ev:funded:cons_refusal','KEEP_WORK_ON_C_REFUSAL','Failed construction settles no actual debit.')
add('R27.release','R27','ev:funded:cons_refusal','FUNDED_FORGET_RELEASE','Failed construction releases the work reservation last.')
replace('R34','ev:primitive:host_commit','IGNORE_COMMIT_STOP','Stop at the scheduled after-Commit boundary; no continuation.')
add('R34.record','R34','ev:primitive:host_commit','DROP_REQUIRED_COMMIT_RECORD','Keep the paid Commit record, with actual ledger and sampling held fixed.')
add('R34.result','R34','ev:primitive:host_commit','HOST_DROP_PAID_RESULT','Keep the committed value in the paid record, with the record, accounting and sample otherwise unchanged.')
add('R34.debit','R34','ev:primitive:host_commit','HOST_ROLL_BACK_SETTLED_DEBIT','Keep the already settled debit on after-Commit stop, independently of the retained record and sample.')
add('R34.sample','R34','sample:paid_stop','HOST_DROP_SELECTED_SAMPLE','Retain the exact purchased Commit sample across an after-Commit stop, independently of the Commit record.')
replace('R45.a','sample:unreached','PRIOR_DEBIT_FOR_UNCOMMITTED','Valid unvisited positive selection has zero debit, not the earlier debit.')
add('R45.a.presence','R45.a','sample:unreached','OMIT_UNCOMMITTED_SAMPLE','Valid unvisited positive selection supplies a sample rather than no sample.')
replace('L02','sample:committed','SAMPLE_AT_END','Buy available pair immediately after selected Commit rather than at run end; keep the purchased debit.')
add('L02.debit','L02','sample:committed','ALTER_SELECTED_COMMIT_DEBIT','Buy the true selected debit separately from its sample time and available pair.')
add('L02.host','L02','sample:paid_stop','HOST_DROP_SELECTED_SAMPLE','Do not discard a bought Commit sample on later physical stop.')
# An unscored capacity item is an explicit disposition, not a fake tested row.
assert alts.keys()=={k for r in rule.values() for k in r['alternatives'].split(',') if k!='—'}
assert len(prevs)==118 and len(alts)==128
assert set(old)<=set(rule)
order=[]
for r in original:
 k=r['id'];order.append(rule[k])
 order+= [rule[a] for a,b,base,_,_ in edits if b=='new consequence' and base==k]
assert len(order)==len(rule) and len({r['id'] for r in order})==len(rule)
save(A.output/'R2-CLAUSE-MAP.tsv',order)
write(A.output/'R2-MUTANTS.tsv',('id','one_changed_rule'),sorted(alts.items()))
write(A.output/'R1-TO-R2.tsv',('row','change','old_alternative_or_parent','new_alternative','scope'),edits)
