"""Construct the author-only R2 model from the sealed R1 desk source; never run R1."""
from pathlib import Path
import argparse

P=argparse.ArgumentParser()
P.add_argument('r1',type=Path)
P.add_argument('output',type=Path)
A=P.parse_args()
s=A.r1.read_text(encoding='utf-8')
def replace(old,new):
 global s
 assert s.count(old)==1, (s.count(old),old)
 s=s.replace(old,new)
replace('Direct desk interpretation of seven pinned B8 documents; no runtime imports.',
        'R2 finite desk interpretation of seven pinned B8 documents; no runtime imports.')
replace('class Terminal(Exception):pass',"""RUN_STATS={'purchases':0,'max_reaches':0}
class Terminal(Exception):pass""")
replace(" pool,maps,progs,_=model\n pro=progs", " RUN_STATS['purchases']+=1\n pool,maps,progs,_=model\n pro=progs")
replace(" refused=None; entry='[entry]'", """ refused=None; entry='[entry]'
 suppressed_commits=set()
 committed_result_omissions=set()
 rollback=[0,0]
 selected_paid_stop=False""")
replace("  reached.append([s,vis[s],k,list(rem)])", """  reached.append([s,vis[s],k,list(rem)])
  RUN_STATS['max_reaches']=max(RUN_STATS['max_reaches'],len(reached))""")
replace("  nonlocal sample,sample_at\n  selhere", "  nonlocal sample,sample_at,selected_paid_stop\n  selhere")
replace("  f=lambda n:evmut(n,s,v)\n  a={'definition'", """  f=lambda n:evmut(n,s,v)
  if arm in ('entry','literal','local','wrong') and f('UNEARNED_SELECTION_C'):
   c+=1
  a={'definition'""")
replace("  wd=max(0,w-rem[0])\n  match=", """  # One compound PairCheck in the inherited record. Comparing C first is
  # a deliberately inert-on-that-record fault; no extra order token is logged.
  if arm in ('short','zero','cmp_equal','cmp_different','tuple_form','case_form') and f('REVERSE_PAIR_TESTS_ONLY'):
   early_cd=max(0,c-rem[1])
   wd=max(0,w-rem[0])
  else:
   early_cd=None
   wd=max(0,w-rem[0])
  match=""")
replace("   if wd and not f('SIZE_ON_UNPAID'):\n    lo,hi", """   if wd:
    lo,hi""")
replace("    if image[0]!=image[1] and f('COERCE_INTERVAL'):a['deficits']['C']=image[1]\n    stop(a,'allowance','work','WorkCheck')",
"""    if image[0]!=image[1] and f('COERCE_INTERVAL'):a['deficits']['C']=image[1]
    if f('SIZE_ON_UNPAID'):
     # Only the unauthorized read/size fragment; all normative cheap
     # evidence, deficit bounds, reservations and terminal fields stay put.
     nn,dn=ct()
     phase(a,'SizePass')
     a['reads'].append('altered: read-only size without any work hold')
     a['altered_size_only']=[bits(nn),bits(dn)]
    if f('HOLD_ON_REFUSAL'):
     phase(a,'WorkHold');a['holds'].append([w,0])
    if f('REFUSE_STAGE'):
     phase(a,'Stage');a['staged']='altered: inadmissible on refusal'
    stop(a,'allowance','work','WorkCheck')""")
replace("""   if wd:
    a['deficits']={'W':wd,'C':max(0,c-rem[1])};phase(a,'Release');stop(a,'allowance','work','WorkCheck')
""","")
replace("   cd=max(0,c-rem[1]); check=a['phases'][-1]", "   cd=early_cd if early_cd is not None else max(0,c-rem[1]); check=a['phases'][-1]")
replace("    if check=='PairCheck' and f('HOLD_ON_PAIR_REFUSAL'):phase(a,'FullHold');a['holds'].append([w,c])",
        "    if check in ('PairCheck','WorkCheck') and f('HOLD_ON_REFUSAL'):phase(a,'FullHold');a['holds'].append([w,c])")
replace("""  if match and schedule['stage']=='after_commit' and not f('IGNORE_COMMIT_STOP'):
   phase(a,'HostStop');stop(a,'physical',schedule['cause'],'after_commit')""",
"""  if match and schedule['stage']=='after_commit' and not f('IGNORE_COMMIT_STOP'):
   # Evidence retention is distinct from rollback and from sampled fields.
   if f('DROP_REQUIRED_COMMIT_RECORD'):suppressed_commits.add((s,v))
   if f('HOST_DROP_PAID_RESULT'):committed_result_omissions.add((s,v))
   if f('HOST_ROLL_BACK_SETTLED_DEBIT'):
    for i,n in enumerate(commits[-1]['debit']):
     rem[i]+=n
     rollback[i]+=n
   if selhere:selected_paid_stop=True
   phase(a,'HostStop');stop(a,'physical',schedule['cause'],'after_commit')""")
replace("""    rec['child_cut']={'site':cut['site'],'visit':cut['visit'],'terminal':cut['terminal']}
    if f('WRAP_CHILD_STOP'):rec['child_cut']['reported_site']=s""",
"""    rec['child_cut']={'site':cut['site'],'visit':cut['visit'],'terminal':cut['terminal']}
    for earlier in rec['actual_visits'][:-1]:
     # An earlier written operand which actually returned from its paid root.
     # Leave the first cut's already recorded WorkCheck pair untouched.
     prior=next((p for p in reversed(commits) if p['site']==earlier),None)
     if prior is None:continue
     key=(prior['site'],prior['visit'])
     if evmut('DROP_REQUIRED_COMMIT_RECORD',*key):suppressed_commits.add(key)
     if evmut('ROLL_BACK_PRIOR_OPERAND',*key):
      for j,n in enumerate(prior['debit']):
       rem[j]+=n
       rollback[j]+=n
    if f('WRAP_CHILD_STOP'):rec['child_cut']['reported_site']=s""")
replace("    return new(s,'case',(a[1],a[2],ref))",
        """    ordinal=(a[2]+1)%{'order':3,'option':2,'truth':2}[a[1]] if f('CASE_STAGE_ORDINAL_ONLY') else a[2]
    return new(s,'case',(a[1],ordinal,ref))""")
replace("    return attempt(s,v,'zero',args,widths,alpha+3+assembly,2 if f('ZERO_BOUND_TWO') else 3,zout,",
        """    c=(2 if f('ZERO_BOUND_TWO') else 3)+int(f('ZERO_SELECTED_CHILD_CELL'))
    return attempt(s,v,'zero',args,widths,alpha+3+assembly,c,zout,""")
replace(""" if observer=='linked-exact':
  if commits and sample and sam('OMIT_EARLIER_DEBIT'):sample['available']=[sample['available'][0]+commits[0]['debit'][0],sample['available'][1]]
  if sample:public['purchased']=sample
 cumulative=[sum(x['debit'][i] for x in commits) for i in range(2)]
 if mut not in ('KEEP_WORK_ON_C_REFUSAL','HOST_CHARGES_HOLD'):
  assert [x+y for x,y in zip(cumulative,rem)]==[grant['W'],grant['C']]
 return {'projection':public,'reached':reached,'attempts':attempts,'commits':commits,'flow':flow,'prefix_paid':cumulative,""",
""" if observer=='linked-exact':
  if commits and sample and sam('OMIT_EARLIER_DEBIT'):sample['available']=[sample['available'][0]+commits[0]['debit'][0],sample['available'][1]]
  if sample_at['when']=='commit':
   if sam('ALTER_SELECTED_COMMIT_DEBIT'):
    sample['debit']=[sample['debit'][0]+1,sample['debit'][1]]
   if selected_paid_stop and sam('HOST_DROP_SELECTED_SAMPLE'):
    sample={}
  if sample:public['purchased']=sample
 cumulative=[sum(x['debit'][i] for x in commits)-rollback[i] for i in range(2)]
 if mut not in ('KEEP_WORK_ON_C_REFUSAL','HOST_CHARGES_HOLD'):
  assert [x+y for x,y in zip(cumulative,rem)]==[grant['W'],grant['C']]
 if suppressed_commits or committed_result_omissions:
  commits=[({k:v for k,v in x.items() if k!='result'} if (x['site'],x['visit']) in committed_result_omissions else x)
           for x in commits if (x['site'],x['visit']) not in suppressed_commits]
 return {'projection':public,'reached':reached,'attempts':attempts,'commits':commits,'flow':flow,'prefix_paid':cumulative,""")
A.output.write_text(s,encoding='utf-8',newline='\n')
