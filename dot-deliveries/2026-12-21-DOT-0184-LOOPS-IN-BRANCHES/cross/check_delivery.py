"""Read candidate bytes, replay their explicit program trees, report no code import."""

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

from audit_model import Replay, encode, read_document


def json_depth(x):
    if isinstance(x,dict):return 1+max((json_depth(y) for y in x.values()),default=0)
    if isinstance(x,list):return 1+max((json_depth(y) for y in x),default=0)
    return 0


def strict_tokens(x):
    if isinstance(x,str):
        assert x.encode('utf-8').decode('utf-8')==x
        assert not any(ord(ch)<0x20 or ch in ('\\','"') for ch in x), x
    elif isinstance(x,list):
        for y in x:strict_tokens(y)
    elif isinstance(x,dict):
        for k,v in x.items():strict_tokens(k);strict_tokens(v)
    elif x is not None:
        assert type(x) is int and x>=0


def paths_of_calls(d):
    result={}
    for definition,b in d['program']['definitions'].items():
        def traverse(n,path):
            tag,*x=b['sites'][n]
            if tag=='call':
                result[definition,n]=(path,x[0]); children=[(s,'argument') for s in x[1]]
            elif tag=='let':children=[(x[0],'let-init'),(x[1],'let-body')]
            elif tag=='case_of':children=[(x[0],'subject'),*((s,'selected') for _,s in x[2])]+([] if x[3] is None else [(x[3],'else')])
            elif tag=='tuple':children=[(s,'field') for s in x[0]]
            elif tag=='case':children=[(x[2],'payload')]
            elif tag=='prim':children=[(s,'primitive') for s in x[1]]
            elif tag in ('add','sub','compare'):children=[(s,'primitive') for s in x]
            elif tag in ('get','length'):children=[(s,tag) for s in x]
            else:
                assert tag in ('literal','local')
                children=[]
            for site,pos in children:traverse(site,path+(pos,))
        traverse(b['root'],())
    return result


def classify(path, same, mode):
    good={'selected','else','let-body'}
    inherit=set(path)<=good
    if mode=='REUSE_OTHER':return inherit
    if not same:return False
    if mode=='baseline':return inherit
    if mode=='lets-only':return set(path)<={'let-body'}
    if mode=='NO_NESTED':return inherit and sum(x in ('selected','else') for x in path)<2
    if mode=='NO_ROOT':return inherit and bool(path)
    if mode=='ANY_CHOSEN_LAST':return inherit or (bool(path) and path[-1] in ('selected','else'))
    if mode in ('NO_LET','NO_ELSE','NO_BRANCH'):
        return set(path)<=good-{{'NO_LET':'let-body','NO_ELSE':'else','NO_BRANCH':'selected'}[mode]}
    edge={'INIT_LAST':'let-init','SUBJECT_LAST':'subject','TUPLE_LAST':'field','PAYLOAD_LAST':'payload',
          'ARG_LAST':'argument','PRIMITIVE_LAST':'primitive','GET_LAST':'get','LENGTH_LAST':'length'}[mode]
    return set(path)<=good|{edge}


def depth_facts(d, event_trace, mode):
    paths=paths_of_calls(d); known={1:1}; first=None;reuse=Counter()
    for e in event_trace:
        if 'logical_new_activation' not in e:continue
        path,target=paths[tuple(e['site'])]
        assert e['target']==target
        act=e['logical_new_activation']
        same=e['site'][0]==target
        reused=classify(path,same,mode)
        if reused:reuse['self' if same else 'other']+=1
        dep=known[e['activation']]+int(not reused)
        known[act]=dep
        if dep>64 and first is None:
            first=dict(depth=dep,target=target,root=d['program']['definitions'][target]['root'],
                       activation=act,paid_prefix=e['ordinal'])
    return {'max_frames': max(known.values()), 'first_over64':first,'reuse':dict(reuse)}


def plain_value(x):
    if not isinstance(x,dict):return x
    if 'tuple' in x:return [plain_value(v) for v in x['tuple']]
    name,_,idx,payload=x['case']
    return {'choice':name,'number':idx,'payload':plain_value(payload)}


def expected(x):
    out={'paid':x['paid'],'work':x['used'][0],'construction':x['used'][1],
         'remaining':x['remaining'],'max_frames':x['peak'],'printed_lines':x['modeled_records'],
         'linked':x['sample'],'selected_event':x['selected_event'],
         'dispatch_reaches':x['dispatch_reaches'],'first_over64':x['first_over64'],
         'logical_activations':x['activations'],'formed_misses':x['formed'],
         'witness_assignments':x['assignments'],
         'records':{k:v for k,v in [('private-event',x['reached_priced']),
                                   ('private-structure',sum(x['structure'].values())),
                                   ('public-projection',1)] if v}}
    if x['status']=='returned':out['result']={'kind':'return','value':plain_value(x['answer'])}
    elif x['status']=='allowance-stop':out['result']={'kind':'allowance-stop','primary':x['cut']['phase']}
    else:raise ValueError(x['status'])
    return out


def disagreements(expected, got):
    return {k:[v,got[k]] for k,v in expected.items() if k in got and v!=got[k]}


def expected_cut(x):
    z=x['cut']; raw={'site':z['site'],'visit':z['visit'],'activation':z['activation'],
        'primary':z['phase'],'before':z['before'],'prefix':x['paid'],
        'requested':[z['work'],z['construction']],
        'deficits':[z['work_deficit'],z['construction_deficit'][0]]}
    if 'size_pass_reached' in z:
        if z['phase']=='work':
            raw.update(phase='WorkCheck',deficits=[z['work_deficit'],None],
                       c_image=[min(z['construction_deficit']),max(z['construction_deficit'])])
        else:raw['phase']='ConstructionCheck'
    else:raw['phase']='PairCheck' if z['construction'] else 'WorkCheck'
    return raw


def run(delivery):
    starts=defaultdict(list)
    for p in sorted(delivery.rglob('*.json')):
        try: d,h,n=read_document(p)
        except (ValueError,UnicodeError): continue # other reports may use another encoding
        if type(d) is not dict or not {'program','start','batch','grant','offered'}<=set(d):continue
        strict_tokens(d)
        raw=p.read_bytes()
        assert not raw.startswith(b'\xef\xbb\xbf') and b'\r' not in raw
        assert b'\\' not in raw
        assert json_depth(d)<=64
        starts[d['start']].append((p.relative_to(delivery).as_posix(),d,h,n))
    assert starts,'no selected documents yet'
    # Finiteness bound is for this independent run, not a claim that all
    # generated documents have been ranked or named in the selected cover.
    assert len(starts)<=40, ('outside independent count cap',len(starts))
    profile=delivery/'PROFILE.md'
    hp=hashlib.sha256(profile.read_bytes()).hexdigest()
    exactfile=delivery/'EXACT.json';cutfile=delivery/'SHORTAGES.json'
    metrics={} if not exactfile.exists() else {r['document']:r for r in read_document(exactfile)[0]}
    cutrows=defaultdict(list)
    if cutfile.exists():
        for row in read_document(cutfile)[0]:cutrows[row['document']].append(row)
    for label, versions in starts.items():
        _,d,_,_=versions[0]
        canonical=json.dumps(d,separators=(',',':'),ensure_ascii=False)
        assert all(json.dumps(v[1],separators=(',',':'),ensure_ascii=False)==canonical for v in versions), label
        assert d['context']['descriptors']['hash']==hp, label
        x=Replay(d).run(trace=True);y=Replay(d,'let-only').run()
        trace=x.pop('events');x.pop('structure_history')
        assert x['status']!='CAPPED' and y['status']!='CAPPED', (label,x['cut'],y['cut'])
        invariant=('status','answer','used','remaining','paid','reached_priced','sample','selected_event',
                   'formed','assignments','charged_kinds','structure','modeled_records','activations')
        assert all(x[p]==y[p] for p in invariant), label
        ident=Path(versions[0][0]).stem
        issues={};short_count=0;frame_comparisons=0
        if ident in metrics:
            a=metrics[ident]
            for mode, facts, supplied in [('baseline',expected(x),a['exact']),('lets-only',expected(y),a['lets_only']),
                                          (a['wrong']['policy'],{},a['wrong'])]:
                facts.update(depth_facts(d,trace,mode))
                issues.update({mode+'.'+k:v for k,v in disagreements(facts,supplied).items()})
                frame_comparisons+=1
        for row in cutrows[ident]:
            g=dict(zip(('W','C'),row['changed_grant']))
            cut=Replay({**d,'grant':g}).run()
            issue={**disagreements(expected(cut),row),**disagreements(expected_cut(cut),row['stop'])}
            issues.update({row['kind']+'.'+k:v for k,v in issue.items()})
            short_count+=1
        output={'start':label,'id':ident,'depth_of_json_containers':json_depth(d),
                'documents':[{'path':p,'sha256':h,'utf8_bytes':n,'hex_argument_characters':2*n}
                             for p,_,h,n in versions],
                'spelling_versions':len(versions),'same_ordered_content':True,
                'grant':d['grant'],'select':d['selection'],'branch_last':x,'let_only':y,
                'author_metrics_issues':issues,'shortages_compared':short_count,'frame_comparisons':frame_comparisons}
        print(encode(output))


if __name__=='__main__':run(Path(sys.argv[1]))
