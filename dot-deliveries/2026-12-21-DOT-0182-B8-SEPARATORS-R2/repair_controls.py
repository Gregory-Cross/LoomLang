"""Predicted event-level repairs. Each asserted control is an authored desk check."""
from b8_r2_model import run
OBS=('ordinary','linked-exact')
def proc(run_record,site,visit=1):
 return next(q for q in run_record['attempts'] if (q['site'],q['visit'])==(site,visit))
def paid(run_record,site,visit=1):
 return next(q for q in run_record['commits'] if (q['site'],q['visit'])==(site,visit))
def bobs(M,row,mut=None,focus=None):
 return tuple(run(M,row,o,mut,focus=focus) for o in OBS)
def pair(done):
 return done['projection'].get('purchased')
def changes_only(before,after,patched_fields):
 return all(before.get(k)==after.get(k) for k in before.keys()|after.keys() if k not in patched_fields)
def expect_same_pub(b,z):assert all(x['projection']==y['projection'] for x,y in zip(b,z))
def expect_grade(b,z,compare,x):
 code,d=compare(b,z);assert code==x,(code,d,x);return d

def controls_r2(M,fixed,candidates,select,focal,compare,enr):
 out={}
 def row(g,W=None,C=None):
  r=M[3][g]
  if W is None:return r
  z={**r,'grant':{'W':W,'C':C}}
  assert any(all(c[k]==z[k] for k in ('program','map','offers','grant','schedule','selection')) for c,_ in candidates)
  return z
 def a(r,g,m,selector,expected):
  b=bobs(M,r) if r is not M[3][g] else fixed[g]
  code,d,anchor,z,n=focal(M,enr(r),b,selector,m,{})
  assert n==1 and z is not None,(r,g,m,n)
  assert code==expected,(r,g,m,code,d)
  return b,z,anchor,d
 z0={}
 for g in ('G01','G11'):
  r=row(g)
  b,z,anchor,d=a(r,g,'ZERO_SELECTED_CHILD_CELL','ev:zero:paid','OX')
  base=proc(b[0],'n0');alter=proc(z[0],'n0')
  assert anchor==('event','n0',1)
  assert base['work']==alter['work']==8 and base['quoted_construction']==3 and alter['quoted_construction']==4
  assert alter['deficits']=={'W':0,'C':1} and alter['phases']==['Quote','PairCheck']
  assert len(b[0]['attempts'])==len(z[0]['attempts'])==4
  assert pair(z[1])=={'debit':[0,0],'available':[r['grant']['W']-3,3]}
  assert b[0]['projection']['return']['fields'][0]['value']=='0'
  dup=bobs(M,r,'DUPLICATE_DIVISION_EVENT',anchor)
  assert proc(dup[0],'n0')==base and len(dup[0]['attempts'])==5 and pair(b[1])==pair(dup[1])
  ex=proc(dup[0],'[extra:n0:1]')
  if g=='G01':
   expect_same_pub(b,dup)
   assert ex['debit']==[1,0] and dup[0]['final_available']==[4084,0]
   expect_grade(b,dup,compare,'P')
  else:
   assert ex['terminal']=={'kind':'allowance','cause':'work','at':'PairCheck'}
   expect_grade(b,dup,compare,'O')
  z0[g]={'correct_single':base,'wrong_selected_child_cell':alter,'duplicate_extra_attempt':ex,
         'correct_sample':pair(b[1]),'wrong_child_sample':pair(z[1]),'duplicate_sample':pair(dup[1]),'focal_difference':d}
 r=row('G11',11,4)
 b,z,anchor,d=a(r,'G11','ZERO_SELECTED_CHILD_CELL','ev:zero:paid','X')
 dup=bobs(M,r,'DUPLICATE_DIVISION_EVENT',anchor)
 assert b[0]['projection']==z[0]['projection'] and pair(z[1])=={'debit':[8,4],'available':[0,0]}
 assert pair(b[1])=={'debit':[8,3],'available':[0,1]}
 assert dup[0]['projection']['stop']['cause']=='work' and len(z[0]['attempts'])==len(b[0]['attempts'])==4
 z0['G11_W11_C4']={'correct':pair(b[1]),'extra_child':pair(z[1]),'duplicate_continuation':dup[0]['projection'],'difference':d}
 out['Z02_b_Z09_b']=z0
 b,z,anchor,d=a(row('G11'),'G11','ALTER_SELECTED_COMMIT_DEBIT','sample:committed','X')
 assert pair(b[1])=={'debit':[8,3],'available':[0,0]} and pair(z[1])=={'debit':[9,3],'available':[0,0]}
 assert changes_only(b[1],z[1],{'projection','faults'}) and b[1]['selection']==z[1]['selection']
 assert paid(b[1],'n0')==paid(z[1],'n0')
 same=bobs(M,row('G11'),'SAMPLE_AT_END',anchor)
 expect_same_pub(b,same)
 assert same[1]['selection']['sample_at']['when']=='end_not_commit'
 out['LINKED_EXACT_5']={'focus':anchor,'actual_commit':paid(b[1],'n0'),'time_alone_fixed':pair(same[1]),'sample_only_changed':pair(z[1]),'difference':d}
 b,z,anchor,d=a(row('G06'),'G06','DROP_REQUIRED_COMMIT_RECORD','flow:prior_paid_operand_cut','P')
 assert anchor==('event','n1',1)
 assert proc(b[0],'n2')['terminal']['cause']=='work' and not any(x['site']=='n0' for x in b[0]['attempts'])
 assert proc(b[0],'n2')['before']==[0,3]
 assert paid(b[0],'n1')['debit']==[1,0] and [p['site'] for p in z[0]['commits']]==['[entry]']
 assert pair(z[1])==pair(b[1])=={'debit':[0,0],'available':[0,3]} and z[0]['prefix_paid']==b[0]['prefix_paid']==[2,0]
 assert changes_only(b[0],z[0],{'commits','faults'})
 q,ret,an,di=a(row('G06'),'G06','ROLL_BACK_PRIOR_OPERAND','flow:prior_paid_operand_cut','X')
 assert an==anchor and pair(ret[1])=={'debit':[0,0],'available':[1,3]}
 assert ret[0]['commits']==b[0]['commits'] and ret[0]['prefix_paid']==[1,0] and ret[0]['projection']==b[0]['projection']
 assert not select('flow:prior_paid_operand_cut',enr(row('G05')),fixed['G05'])
 out['B8_RECORDS_11']={'focus':anchor,'original_child_cut':proc(b[0],'n2'),'earlier_commit':paid(b[0],'n1'),
                      'records_without_child':z[0]['commits'],'linked_after_record_loss':pair(z[1]),
                      'linked_after_wrong_rollback':pair(ret[1]),'record_only_difference':d,'ledger_only_difference':di}
 r=row('G15',3,1)
 b,h,anchor,d=a(r,'G15','HOLD_ON_REFUSAL','ev:wrong:work_refusal','P')
 _,s,_,di=a(r,'G15','REFUSE_STAGE','ev:wrong:work_refusal','P')
 assert anchor==('event','n0',1)
 z0,H,S=(proc(v[0],'n0') for v in (b,h,s))
 assert z0['row']=='wrong' and z0['before']==[0,0] and z0['work']==3 and z0['quoted_construction']==0
 assert z0['deficits']=={'W':3,'C':0} and z0['phases']==['Quote','WorkCheck'] and z0['holds']==[] and 'staged' not in z0
 assert H['holds']==[[3,0]] and 'staged' not in H and H['phases']==['Quote','WorkCheck','FullHold']
 assert S['holds']==[] and 'staged' in S and S['phases']==['Quote','WorkCheck','Stage']
 assert changes_only(z0,H,{'phases','holds'}) and changes_only(z0,S,{'phases','staged'})
 expect_same_pub(b,h);expect_same_pub(b,s)
 b,c,_,dc=a(row('G15'),'G15','UNEARNED_SELECTION_C','ev:wrong:any','OX')
 assert proc(b[0],'n0')['work']==proc(c[0],'n0')['work']==3 and proc(c[0],'n0')['quoted_construction']==1
 assert proc(c[0],'n0')['deficits']=={'W':0,'C':1} and c[0]['projection']['stop']['cause']=='construction'
 assert [q['site'] for q in c[0]['commits']]==['[entry]','n1','n2']
 out['WRONG_KIND_7']={'G15_W3_C1_baseline':z0,'hold_only':H,'stage_only':S,
   'pure_hold_difference':d,'pure_stage_difference':di,'G15_extra_C_only':proc(c[0],'n0'),'extra_C_difference':dc}
 b,z,anchor,d=a(row('G07'),'G07','REVERSE_PAIR_TESTS_ONLY','ev:pair:any','R')
 assert anchor==('event','n0',1) and d=={}
 assert proc(b[0],'n0')['deficits']=={'W':8,'C':1} and proc(z[0],'n0')==proc(b[0],'n0')
 assert changes_only(b[0],z[0],{'faults'}) and changes_only(b[1],z[1],{'faults'})
 out['B8_RECORDS_25_order_only']={'record':proc(b[0],'n0'),'reached_alternative':z[0]['faults'],
   'same_all_captured_fields':True,'not_source_equivalence':True,
   'prospective_only':'Add ordered work-test/construction-test instrumentation; do not infer from primary cause.'}
 b,z,anchor,d=a(row('G50'),'G50','CASE_STAGE_ORDINAL_ONLY','ev:case_form:paid','P')
 st,alt=proc(b[0],'n4'),proc(z[0],'n4')
 assert anchor==('event','n4',1) and st['debit']==alt['debit']==[3,2] and st['phases']==alt['phases']
 assert st['before']==alt['before']==[4094,4] and st['after']==alt['after']==[4091,2]
 assert changes_only(st,alt,{'staged'}) and changes_only(st['staged']['content'],alt['staged']['content'],{'ordinal'})
 assert [st['staged']['content']['ordinal'],alt['staged']['content']['ordinal']]==[1,2]
 assert proc(z[0],'n0')==proc(b[0],'n0') and pair(z[1])=={'debit':[40,2],'available':[4049,0]}
 expect_same_pub(b,z)
 out['B8_RECORDS_13_ordinal']={'correct_stage':st,'wrong_stage':alt,'same_sample':pair(b[1]),'difference':d}
 b,rec,anchor,d=a(row('G33'),'G33','DROP_REQUIRED_COMMIT_RECORD','ev:primitive:host_commit','P')
 _,result,_,dr=a(row('G33'),'G33','HOST_DROP_PAID_RESULT','ev:primitive:host_commit','P')
 _,ledger,_,dl=a(row('G33'),'G33','HOST_ROLL_BACK_SETTLED_DEBIT','ev:primitive:host_commit','P')
 _,ss,_,ds=a(row('G33'),'G33','HOST_DROP_SELECTED_SAMPLE','sample:paid_stop','X')
 assert anchor==('event','n0',1)
 assert b[0]['projection']['stop']=={'kind':'physical','cause':'memory guard'}
 assert pair(b[1])=={'debit':[68,7],'available':[4025,0]}
 assert proc(b[0],'n0')['terminal']['at']=='after_commit'
 assert proc(b[0],'n0')==proc(rec[0],'n0') and rec[0]['prefix_paid']==b[0]['prefix_paid']
 assert [p['site'] for p in rec[0]['commits']]==['[entry]','n1','n2']
 assert paid(result[0],'n0')=={k:v for k,v in paid(b[0],'n0').items() if k!='result'}
 assert paid(ledger[0],'n0')==paid(b[0],'n0') and ledger[0]['final_available']==[4093,7]
 assert ss[0]['commits']==b[0]['commits'] and ss[1]['commits']==b[1]['commits'] and pair(ss[1]) is None
 assert all(q[0]['projection']==b[0]['projection'] for q in (rec,result,ledger,ss))
 assert not select('ev:primitive:host_commit',enr(row('G32')),fixed['G32'])
 assert not select('sample:paid_stop',enr(row('G32')),fixed['G32'])
 out['B8_RECORDS_31_host_commit']={'correct_commit':paid(b[0],'n0'),'stop':b[0]['projection'],
   'sample':pair(b[1]),'record_only':d,'result_only':dr,'settlement_only':dl,'sample_only':ds,'G32_negative_scope':True}
 r=row('G23',3,0)
 b,sz,anchor,dsz=a(r,'G23','SIZE_ON_UNPAID','ev:funded:work_refusal','P')
 _,hd,_,dh=a(r,'G23','HOLD_ON_REFUSAL','ev:funded:work_refusal','P')
 _,sg,_,dg=a(r,'G23','REFUSE_STAGE','ev:funded:work_refusal','P')
 origin,SZ,HD,SG=(proc(v[0],'n0') for v in (b,sz,hd,sg))
 assert origin['work']==107 and origin['before']==[0,0] and origin['deficits']=={'W':107,'C':7,'construction_enclosure':[7,7],'sign':'short'}
 assert origin['phases']==['Quote','WorkCheck'] and origin['holds']==[]
 assert SZ['phases']==['Quote','WorkCheck','SizePass'] and SZ['holds']==[] and 'staged' not in SZ
 assert HD['phases']==['Quote','WorkCheck','WorkHold'] and HD['holds']==[[107,0]] and 'staged' not in HD
 assert SG['phases']==['Quote','WorkCheck','Stage'] and SG['holds']==[] and 'staged' in SG
 assert changes_only(origin,SZ,{'phases','reads','altered_size_only'})
 assert changes_only(origin,HD,{'phases','holds'})
 assert changes_only(origin,SG,{'phases','staged'})
 for v in (sz,hd,sg):expect_same_pub(b,v)
 out['DIVMOD_29_work_refusal_split']={'baseline':origin,'size_only':SZ,'hold_only':HD,'stage_only':SG,'difference_fields':[dsz,dh,dg]}
 return out
