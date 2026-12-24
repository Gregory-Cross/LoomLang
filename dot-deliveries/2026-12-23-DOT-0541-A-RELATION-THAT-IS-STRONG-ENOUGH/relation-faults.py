"""Eight weakened local premises: explicit finite counterstates, not native mutations."""
import copy,json,hashlib
# Each named clause is a separate conjunct; weakening omits exactly one.
# Cases identify first obligation lost; 'next' mimics the corresponding small
# source-level guard or semantic obligation, not the whole runtime.
tests=[]
def add(name,good,bad,clauses,omit,next_step):
    def holds(s,skip=None):return all(f(s) for k,f in clauses.items() if k!=skip)
    assert holds(good) and next_step(good)=='OK'
    assert holds(bad,omit) and not holds(bad)
    next_bad=next_step(bad);assert next_bad!='OK'
    tests.append(dict(name=name,omitted=omit,good=good,counterstate=bad,weak_accepts=True,strong_accepts=False,next_obligation=next_bad))
g=dict(assigned=False,holder='arg',ordinal=3,position=3,live=True);b=g|{'assigned':True}
add('F1-assigned',g,b,{'fresh':lambda x:not x['assigned'],'holder':lambda x:x['holder']=='arg' and x['live'],'producer':lambda x:x['ordinal']==x['position']>0},'fresh',lambda x:'check_call faults assigned (RT966)' if x['assigned'] else 'OK')
g=dict(cell=False,pass_copy=True,transit=True,holder='old',owner_count=1);b=g|{'owner_count':2}
add('F2-transit-owner',g,b,{'phase':lambda x:not x['cell'] and x['pass_copy'] and x['transit'] and x['holder']=='old','unique':lambda x:x['owner_count']==1},'unique',lambda x:'receive produces one owner but block account claims two' if x['owner_count']!=1 else 'OK')
g=dict(prefix=(1<<62)-2,limit=(1<<62)-1,available=1,quote=1);b=g|{'prefix':(1<<62)-1}
add('F3-counter-bound',g,b,{'fits':lambda x:x['prefix']<x['limit'],'funded':lambda x:x['available']>=x['quote']},'fits',lambda x:'preflight fails commit ordinal (RT1100)' if x['prefix']>=x['limit'] else 'OK')
g=dict(request=2,expected=2,spent=4,grant=9);b=g|{'request':1}
add('F4-event-scratch',g,b,{'semantic-request':lambda x:x['request']==x['expected'],'funded':lambda x:x['spent']+x['request']<=x['grant']},'semantic-request',lambda x:'record settled/debit differs (REC563–70)' if x['spent']+x['request']!=x['spent']+x['expected'] else 'OK')
g=dict(stop='HOST',controlled=True,fault=False,resource=False,transport=False,status='DONE');b=g|{'controlled':False}
add('F5-terminal-controlled',g,b,{'semantic-host':lambda x:x['stop']!='HOST' or x['controlled'],'clean':lambda x:not(x['fault'] or x['resource'] or x['transport']) and x['status']=='DONE'},'semantic-host',lambda x:'incomplete exit3 (RT2012–14/CHILD580)' if x['stop']=='HOST' and not x['controlled'] else 'OK')
g=dict(src=2,dst=0,src_value=7,dst_empty=True);b=g|{'dst':2,'dst_empty':False}
add('F6-disjoint-tail',g,b,{'empty-disjoint-destination':lambda x:x['src']!=x['dst'] and x['dst_empty'],'ready-source':lambda x:x['src_value']==7},'empty-disjoint-destination',lambda x:'move then source-clear loses param if src==dst (RT1060–66)' if x['src']==x['dst'] else 'OK')
g=dict(refs=2,ticket=1,slot=1,pool=0);b=g|{'refs':1}
add('F7-live-owner-count',g,b,{'count':lambda x:x['refs']==x['ticket']+x['slot']+x['pool'],'owner-present':lambda x:x['ticket']==1 and x['slot']==1},'count',lambda x:'retire ticket frees block still referenced by slot' if x['refs']-1==0 and x['slot'] else 'OK')
g=dict(ticket_ordinal=8,producer_ordinal=8,assigned=False,slot=0);b=g|{'producer_ordinal':7}
add('F8-producer-provenance',g,b,{'match':lambda x:x['ticket_ordinal']==x['producer_ordinal']>0,'fresh':lambda x:not x['assigned'] and x['slot']==0},'match',lambda x:'check_call faults producer (RT970)' if x['ticket_ordinal']!=x['producer_ordinal'] else 'OK')
# Additional reader-originated counterstates, independent of eight.
extra=[
 {'name':'byte-length-only','actual':'x','expected':'y','accepted':1,'weak_count_matches':True,'strong_bytes_match':False,'obligation':'next correct send cannot fix prior byte'},
 {'name':'absent-sample-stale','sampled':False,'sample_cost':[1,0],'expected_absent':[0,0],'weak_nohit':True,'strong_default_matches':False,'obligation':'REC944 prints stored sample_cost even when unsampled'},
 {'name':'selected-result-assigned','returned_assigned':True,'expected_unassigned':False,'weak_fields_unchanged':True,'strong_assigned_matches':False,'obligation':'a1_return preserves assigned; later check_call faults'},
 {'name':'provisional-subject-producer','slot_ordinal':2,'argument_obtained':False,'weak_zero_until_obtained_violated':True,'strong_provisional_allowed':True,'obligation':'RT930–939,1117 eagerly land subject before branch completes'},
 {'name':'first-copy-cache','canonical_visit':2,'other_copy_visit':1,'other_copy_reached_currently':False,'weak_all_mirrors_equal':False,'strong_current_mirror_only':True,'obligation':'RT1524–29 copies only reached physical row'}
]
print(json.dumps({'weakening_controls':tests,'adversary_controls':extra,'passed':len(tests)},indent=2))
