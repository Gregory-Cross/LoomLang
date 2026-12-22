"""Generate named fixtures and reproducible bounded paper evidence."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys
from frame_model import CAP_FRAMES,POLICIES,measure,ordered_json,read_doc
from programs import FAMILIES,VARIANTS,LABELS,build,enc,levels

SEEDS={f:levels(f) for f in FAMILIES}
EXPECTED={ # named fault, rule-consistent peak, fault peak
    'T01-else':('NO_ELSE',lambda n:2,lambda n:2+n),
    'T02-nested-let':('NO_NESTED',lambda n:2,lambda n:2+n),
    'T03-root':('NO_ROOT',lambda n:1,lambda n:1+n),
    'T04-let-join':('INIT_LAST',lambda n:1+n,lambda n:1),
    'T05-subject':('SUBJECT_LAST',lambda n:1+n,lambda n:1),
    'T06-field':('TUPLE_LAST',lambda n:1+n,lambda n:1),
    'T07-payload':('PAYLOAD_LAST',lambda n:1+n,lambda n:1),
    'T08-arguments/direct':('ARG_LAST',lambda n:2+n,lambda n:2+int(n>0)),
    'T08-arguments/bridge':('ANY_CHOSEN_LAST',lambda n:2+n,lambda n:2+int(n>0)),
    'T09-operands/left':('PRIMITIVE_LAST',lambda n:1+n,lambda n:1),
    'T09-operands/right':('PRIMITIVE_LAST',lambda n:1+n,lambda n:1),
    'T09-operands/get-subject':('GET_LAST',lambda n:1+n,lambda n:1),
    'T09-operands/get-index':('GET_LAST',lambda n:1+n,lambda n:1),
    'T09-operands/length':('LENGTH_LAST',lambda n:1+n,lambda n:1),
    'T10-other':('REUSE_OTHER',lambda n:2+n,lambda n:1),
    'T11-handoff':('NO_BRANCH',lambda n:2,lambda n:2+n),
    'T12-duplicate':('NO_BRANCH',lambda n:2,lambda n:2+n),
}
EXPECTED_HAND={
 ('T01-else',2): ([140,10],22,29,[0]),
 ('T02-nested-let',2): ([25,6],19,33,[0]),
 ('T03-root',2): ([12,4],7,9,None),
 ('T12-duplicate',1): ([94,8],20,25,[2,2]),
}
SHA=lambda b:hashlib.sha256(b).hexdigest()
fmt=lambda x:(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode('utf-8')

class Files:
    def __init__(self,action):
        self.action=action;self.names=[]
    def output(self,name,value):
        self.names.append(name)
        p=Path(name)
        if self.action=='write':
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(value)
        elif self.action=='verify':
            if p.read_bytes()!=value:raise SystemExit('byte disagreement '+name)
    def json(self,name,obj):self.output(name,fmt(obj))

def case_key(f,m,n):return '-'.join(filter(None,(f,m,str(n))))

def calibrate(f,n,m):
    if f=='T03-root':return (5*n+max(1,n.bit_length()),2*n)
    d=build(f,n,m); p=measure(d)
    if p['result']['kind']!='return':raise AssertionError((f,m,n,p['result'],p['stop']))
    return p['work'],p['construction']

def differences(a,b):
    if b['result']['kind']=='CAPPED':return 'CAPPED'
    out=[]
    if a['result']!=b['result']:out.append('ordinary')
    if a['linked']!=b['linked']:out.append('linked-exact')
    if a['record_sha256']!=b['record_sha256']:out.append('modeled-private-trace')
    if a['max_frames']!=b['max_frames'] or a['reuse']!=b['reuse']:out.append('frame-instrument')
    if any(a[k]!=b[k] for k in ('held_slots_peak','held_slots_end','released_slots','reads_after_early_slot_release')):out.append('held-slot-instrument')
    if a['paid']!=b['paid'] or a['remaining']!=b['remaining']:out.append('count-or-balance')
    return '+'.join(out) if out else 'same'

def narrow(r,keys):
    return {k:r[k] for k in keys}

def scan_site_positions(doc):
    entries=[]
    def collect(d,n,edges):
        op,*a=doc['program']['definitions'][d]['sites'][n]
        def go(k,edge):collect(d,k,edges+(edge,))
        if op=='call':
            entries.append({'site':[d,n],'target':a[0],'edges':edges,
                    'is_last_position':all(e in ('let-body','selected','else') for e in edges),
                    'is_direct_self':d==a[0]})
            for child in a[1]:go(child,'argument')
        elif op=='let':go(a[0],'let-init');go(a[1],'let-body')
        elif op=='case_of':
            go(a[0],'subject')
            for _,child in a[2]:go(child,'selected')
            if a[3] is not None:go(a[3],'else')
        elif op=='tuple':
            for child in a[0]:go(child,'field')
        elif op=='case':go(a[2],'payload')
        elif op=='prim':
            for child in a[1]:go(child,'primitive')
        elif op in ('get','length'):
            for child in a:go(child,op)
    for d,v in doc['program']['definitions'].items():collect(d,v['root'],())
    return entries

def experiment(files,skip_old=False):
    rows=[];short=[];matrix={};evidence={};scopeout={};cutidx=[];all_docs=[]
    hand={};loc={};boundary={};program_ids={};number=0
    highs={'max_model_frames':0,'max_reaches':0,'max_output_doc_bytes':0,'max_held_scope_slots':0}
    count=Counter()
    def run(d,mode='baseline',cap=CAP_FRAMES,trace=False):
        nonlocal number
        number+=1
        r=measure(d,mode,cap,trace)
        highs['max_model_frames']=max(highs['max_model_frames'],r['max_frames'])
        highs['max_reaches']=max(highs['max_reaches'],r['dispatch_reaches'])
        highs['max_held_scope_slots']=max(highs['max_held_scope_slots'],r['held_slots_peak'])
        return r
    for f in FAMILIES:
        for m in VARIANTS.get(f,['']):
            group=f+('/'+m if m else '')
            fault,correct,wrong=EXPECTED[group]
            for j,n in enumerate(SEEDS[f]):
                ident=case_key(f,m,n)
                budget=calibrate(f,n,m)
                number+=int(f!='T03-root')
                d=build(f,n,m,budget)
                signature=SHA(ordered_json(d['program']))
                assert program_ids.setdefault(group,signature)==signature
                base=run(d)
                expected_base='allowance-stop' if f=='T03-root' else 'return'
                assert base['result']['kind']==expected_base and base['remaining']==[0,0],(ident,base['result'],base['remaining'],base['stop'])
                assert budget==(base['work'],base['construction'])
                bl=run(d,'lets-only');bad=run(d,fault)
                assert base['max_frames']==correct(n) and bad['max_frames']==wrong(n),(ident,base['max_frames'],bad['max_frames'],correct(n),wrong(n))
                assert bad['result']==base['result'],(ident,fault,'not frame-only')
                assert bl['result']==base['result']
                assert bl['record_sha256']==base['record_sha256'],(ident,'lets-only shares priced logical record')
                assert (base['first_over64'] is not None)==(correct(n)>64)
                assert (bad['first_over64'] is not None)==(wrong(n)>64)
                for view in ('compact','readable'):
                    bb=enc(d,view=='readable')
                    assert len(bb)<=16300,(ident,view,len(bb))
                    highs['max_output_doc_bytes']=max(highs['max_output_doc_bytes'],len(bb))
                    name='documents/'+view+'/'+ident+'.json';files.output(name,bb)
                    all_docs.append({'document':ident,'format':view,'file':name,'bytes':len(bb),'sha256':SHA(bb)})
                keep=('result','paid','work','construction','remaining','max_frames','reuse','first_over64',
                      'max_frame_at','printed_lines','modeled_bytes','records','record_sha256','logical_activations',
                      'dispatch_reaches','linked','selected_event','formed_misses','witness_assignments','held_slots_peak')
                rows.append({'document':ident,'family':f,'mode':m,'n':n,'exact':narrow(base,keep),
                             'lets_only':narrow(bl,('max_frames','reuse','first_over64','logical_activations')),
                             'wrong':{'policy':fault,**narrow(bad,('max_frames','reuse','first_over64'))}})
                if j==0:
                    loc[group]=scan_site_positions(d)
                else:
                    key=fault
                    boundary[group]={}
                    for small in (0,1,n-1):
                        grant=calibrate(f,small,m)
                        number+=int(f!='T03-root')
                        anchor=build(f,small,m,grant)
                        a=run(anchor);b=run(anchor,key)
                        assert (a['max_frames'],b['max_frames'])==(correct(small),wrong(small)),(group,small,a['max_frames'],b['max_frames'])
                        assert a['first_over64'] is None and b['first_over64'] is None
                        boundary[group][str(small)]={'rule':key,'grant':list(grant),'compact_sha256':SHA(enc(anchor)),'base':narrow(a,('result','paid','max_frames','first_over64')),
                            'wrong':narrow(b,('result','paid','max_frames','first_over64'))}
                    minimum_peak=0 if f=='T10-other' else 2 if f=='T08-arguments' else 1
                    for small in (0,1):
                        assert (boundary[group][str(small)]['base']['max_frames']!=boundary[group][str(small)]['wrong']['max_frames'])==(small>=minimum_peak)
                    boundary[group]['first_shallow_peak_difference']=minimum_peak
                    assert max(boundary[group][str(n-1)][a]['max_frames'] for a in ('base','wrong'))==64

                for axis,grant in [('W-1',(budget[0]-1,budget[1])),('C-1',(budget[0],budget[1]-1))]:
                    chk=build(f,n,m,grant,axis)
                    q=run(chk)
                    assert q['result']['kind']=='allowance-stop',(ident,axis,q['result'],q['remaining'],q['stop'])
                    assert q['stop']['primary']=={'W-1':'work','C-1':'construction'}[axis],(ident,axis,q['result'],q['remaining'],q['stop'])
                    short.append({'document':ident,'kind':axis,'changed_grant':list(grant),
                                  **narrow(q,('result','stop','remaining','paid','work','construction','max_frames','linked','printed_lines','records','record_sha256'))})
                    cutidx.append({'document':ident,'variant':axis,'generated_sha256_compact':SHA(enc(chk)),
                                   'generated_start':chk['start'],'grant':list(grant)})
                if max(correct(n),wrong(n))>64:
                    who='baseline' if correct(n)>64 else fault
                    cap=run(d,who,64)
                    assert cap['result']['kind']=='CAPPED',(ident,who,cap)
                    scopeout[ident]={'model':who,'cap':64,**narrow(cap,('result','first_over64','max_frames','paid','remaining'))}
                # Model-only faults are not in the proof matrix until one occurrence actually distinguishes them.
                matrix[ident]={}
                for mutate in sorted(POLICIES):
                    r=run(d,mutate)
                    diff=differences(base,r)
                    count[diff.split('+')[0]]+=1
                    matrix[ident][mutate]=diff
                    if diff!='same' and mutate not in evidence:
                        ks=('result','stop','linked','selected_event','paid','work','construction','max_frames',
                             'reuse','held_slots_peak','held_slots_end','reads_after_early_slot_release',
                             'bad_assignment_count','record_sha256','transfer_sha256')
                        evidence[mutate]={'first_document':ident,'observation':diff,
                                         'baseline':narrow(base,ks),'mutant':narrow(r,ks)}
    for (f,n),(wc,paid,R,val) in EXPECTED_HAND.items():
        d=build(f,n,grant=tuple(wc))
        q=run(d,trace=True)
        trace_blob=b''.join(ordered_json(row) for row in q['rows'])
        assert len(trace_blob)==q['modeled_bytes'] and SHA(trace_blob)==q['record_sha256']
        files.output('traces/'+f+'-'+str(n)+'.jsonl',trace_blob)
        assert (q['work'],q['construction'],q['paid'],q['printed_lines'])==(*wc,paid,R),(f,n,q)
        if val is not None:assert q['result']=={'kind':'return','value':val},(f,n,q)
        hand[f+'-'+str(n)]={'exact':[wc,paid,R,val],**narrow(q,('result','stop','max_frames','linked','paid_by_kind','records'))}
    assert set(evidence)==POLICIES,(POLICIES-set(evidence),'mutant not distinguished')
    # Greedy set cover over fixed, byte-distinct definitions, not template labels.
    remaining=set(POLICIES);chosen=[]
    groups=[(g.replace('/','-'),g) for g in EXPECTED]
    support={m:[g for g,_ in groups if any(k.startswith(g+'-') and v[m] not in ('same','CAPPED') for k,v in matrix.items())] for m in POLICIES}
    while remaining:
        def coverage(g):return {m for m in remaining if g in support[m]}
        g,formal=max(groups,key=lambda x:len(coverage(x[0]))); c=coverage(g)
        assert c
        chosen.append({'program':g,'program_sha256':program_ids[formal],'new_notices':sorted(c),'remaining':len(remaining-c)})
        remaining-=c
    # Each named obligation has disjoint program support on this inventory, so 12 are needed here.
    disjoint_minimum=('OVERWRITE_INNER_BRANCH','INIT_LAST','NO_ELSE','NO_ROOT','SUBJECT_LAST','TUPLE_LAST',
        'PAYLOAD_LAST','ARG_LAST','PRIMITIVE_LAST','GET_LAST','LENGTH_LAST','REUSE_OTHER_AS_SELF')
    covered_groups=[g for m in disjoint_minimum for g in support[m]]
    assert all(support[m] for m in disjoint_minimum) and len(set(covered_groups))==len(covered_groups)
    assert len(chosen)==len(disjoint_minimum)==12
    old={}
    if not skip_old:
        location=Path('../inputs/dot-deliveries/2026-12-21-DOT-0176-FIRST-PROGRAM/programs')
        for k in ('H4','H6'):
            p=location/(k+'-FORM.json');d=read_doc(p)
            r=run(d);q=run(d,'lets-only')
            wanted={'H4':(2,1009,4460,346,5,11),'H6':(4,30255,146731,10929,17,194)}[k]
            assert (r['result']['value'],r['paid'],r['work'],r['construction'],r['max_frames'],q['max_frames'])==wanted
            assert r['record_sha256']==q['record_sha256']
            old[k]={'input_sha256':SHA(p.read_bytes()),'case_aware':narrow(r,('result','max_frames','paid','work','construction','printed_lines','record_sha256')),
                    'lets_only':narrow(q,('max_frames','first_over64','printed_lines','record_sha256'))}
    # Same-document ample controls separate certain lost values from a grant-induced earlier stop.
    supplemental={}
    for f,n,alt in [
        ('T11-handoff',1,'WRITE_ARGUMENTS_IN_PLACE'),
        ('T11-handoff',2,'STALE_ALTERNATING_BRANCH'),
        ('T11-handoff',1,'OVERWRITE_INNER_BRANCH'),
        ('T11-handoff',1,'OVERWRITE_OUTER_BINDER'),
        ('T12-duplicate',2,'DROP_ALIASED_ARGUMENT'),
        ('T12-duplicate',2,'DUPLICATE_ARGUMENT_WITNESS'),
        ('T12-duplicate',2,'VISITS_PER_ACTIVATION'),
        ('T10-other',1,'REUSE_OTHER_AS_SELF'),
    ]:
        d=build(f,n);a=run(d);b=run(d,alt)
        ks=('result','linked','paid','work','construction','max_frames','bad_assignment_count',
            'held_slots_end','reads_after_early_slot_release')
        supplemental[alt]={'document':f,'n':n,'grant':list(d['grant'].values()),'base':narrow(a,ks),'mutant':narrow(b,ks)}
    report={'counts':{'documents':len(rows),'styles':len(all_docs),'shortage_purchases':len(short),
        'variants':len(POLICIES),'matrix_rows':len(matrix),'matrix_cells':len(matrix)*len(POLICIES),
        'all_paper_purchases':number, 'explicit_64_frame_capped_probes':len(scopeout),
        'classification_counts_by_first_channel':dict(count),**highs},
        'small_hand':hand,'cross_source_0176':old,'ranked_cover':chosen,
        'inventory_minimum_witnesses':{m:support[m] for m in disjoint_minimum},
        'definitions':LABELS,'bounded_dimensions':{'model_frame_limit':CAP_FRAMES,'program_cases':len(rows),'frozen_atoms':sorted(POLICIES)}}
    files.json('RESULTS.json',report)
    files.json('EXACT.json',rows)
    files.json('SHORTAGES.json',short)
    files.json('DOCUMENT-INDEX.json',all_docs)
    files.json('CUT-DOCUMENT-DIGESTS.json',cutidx)
    files.json('MUTANT-EVIDENCE.json',evidence)
    files.json('AMPLIFIED-FAULTS.json',supplemental)
    files.json('FRAME-CAP-COUNTERFACTUALS.json',scopeout)
    files.json('SITE-POSITIONS.json',loc)
    files.json('MINIMAL-DEPTHS.json',boundary)
    files.output('MUTATION-MATRIX.tsv',('document\t'+'\t'.join(sorted(POLICIES))+'\n'+
        '\n'.join(ident+'\t'+'\t'.join(record[k] for k in sorted(POLICIES)) for ident,record in matrix.items())+'\n').encode())
    print(json.dumps(report['counts'],sort_keys=True))
    print('greedy smallest measured cover order:',[s['program'] for s in chosen])
    print('independent direct evaluator replays prior own author fixtures:',list(old))
    print(len(files.names),'deterministic files '+('checked byte-for-byte' if files.action=='verify' else 'written'))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--action',choices=['write','verify'],default='verify')
    parser.add_argument('--skip-old',action='store_true',help='Do not use the optional card-bound 0176 corpus.')
    parser.add_argument('--emit-cut',nargs=4,metavar=('FAMILY','DEPTH','MODE_OR_NONE','W-1_OR_C-1'))
    parser.add_argument('--emit-exact',nargs=3,metavar=('FAMILY','DEPTH','MODE_OR_NONE'))
    o=parser.parse_args()
    if o.emit_cut:
        f,n,m,ax=o.emit_cut
        n=int(n);m='' if m=='-' else m
        w,c=calibrate(f,n,m)
        if ax not in ('W-1','C-1'):raise ValueError('expected W-1 or C-1')
        d=build(f,n,m,(w-(ax=='W-1'),c-(ax=='C-1')),ax)
        sys.stdout.buffer.write(enc(d))
    elif o.emit_exact:
        f,n,m=o.emit_exact
        n=int(n);m='' if m=='-' else m
        sys.stdout.buffer.write(enc(build(f,n,m,calibrate(f,n,m))))
    else:experiment(Files(o.action),o.skip_old)

if __name__=='__main__':main()
