#!/usr/bin/env python3
"""Bounded symbolic generator/probe model. No repository import or writes to model sinks."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import argparse, hashlib, json, re

PIN = '0f6015e48b41d4b4fd397a8b2576f6c147934bb1'
CAP_CASE, CAP_ROWS, CAP_ACTIONS = 900, 84, 512
ID_NONE = None
DEC = re.compile(r'0|[1-9][0-9]*')
POW = re.compile(r'2\^([0-9]+)')
SIMPLE = {'entry', 'literal', 'variable', 'call', 'return'}
ARITH = {'add', 'sub', 'mul'}
NONS = {'none', 'empty', 'nested'}
MARKERS = {'exact', 'one-less', 'zero'}
PRE = {
    'pre.request': ('request', 'request_open', None),
    'pre.expected': ('expected', 'expected_open', None),
    'pre.stale.early': ('derivation', 'json_decode', 0),
    'pre.stale.success': ('derivation', None, None),
    'pre.stale.open-fault': ('derivation', 'derivation_open', None),
    'pre.stale.write-fault': ('derivation', 'derivation_write', None),
}
DESC_PHASE = {'malformed_json':'json_decode', 'invalid_funding':'funding_selection',
              'through_zero':'funding_prefix','preceding_id':'duplicate_id'}

class Cap(Exception):
    pass

class Halt(Exception):
    def __init__(self, phase, at=None):
        self.phase, self.at = phase, at

def assert_cap(ok, which):
    if not ok:
        raise Cap(which)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def strict_pairs(ps):
    d={}
    for k,v in ps:
        if k in d:
            raise ValueError('duplicate JSON object member')
        d[k]=v
    return d

def decode(s):
    return json.loads(s, object_pairs_hook=strict_pairs)

def part(s):
    if s in NONS:
        return 1
    m = POW.fullmatch(s)
    if m:
        return int(m[1])+1
    assert DEC.fullmatch(s), repr(s)
    return max(1, int(s).bit_length())

def arithmetic(op, a, b):
    high = max(a,b)
    if op=='add': return (a+b,high+1,0,high)
    if op=='sub': return (a+b,a,0,high)
    assert op=='mul'
    return (a+b,a+b,0,a*b)

def quote(step):
    k,*args=step
    if k in SIMPLE:
        assert not args
        return (0,0,0,int(k!='return'))
    if k=='bits':
        o,a,b=args
        assert o in ARITH and int(a)>0 and int(b)>0
        return arithmetic(o,int(a),int(b))
    if k=='unavailable':
        o,reason=args
        assert o in ARITH and reason.strip()
        return None
    if k=='tuple':
        return (sum(map(part,args)),len(args)+1,0,0)
    assert k in ARITH and len(args)==2
    a,b=map(part,args)
    return (a+b,0,0,1) if NONS.intersection(args) else arithmetic(k,a,b)

def prep(case, index):
    widths = list(map(quote,case['steps']))
    through = case.get('through', len(widths))
    if not 1 <= through <= len(widths):
        raise Halt('funding_prefix',index)
    t=sum(sum(q) for q in widths[:through] if q is not None)
    f=case['funding']
    if f=='exact': budget=t
    elif f=='one-less' and t>0: budget=t-1
    elif f=='zero': budget=0
    elif f.startswith('spare:'): budget=t+int(f[6:])
    else: raise Halt('funding_selection', index)
    assert budget >= 0
    return through,budget,widths

def validate_measures(text):
    m=re.search(r'(?ms)^let provisional_prices = \[\n(.*?)\n\]',text)
    assert m
    rows={}
    for line in m[1].splitlines():
        k,a,r,t,w=re.fullmatch(r'\s*([A-Za-z_]+)_row,\s*\((\w+),\s*(\w+),\s*(\w+),\s*(\w+)\);',line).groups()
        assert k.lower() not in rows
        rows[k.lower()]=(a,r,t,w)
    expected={
        **{k: ('Zero','Zero','Zero','Zero' if k=='return' else 'One') for k in SIMPLE},
        'add':('Sum_parts','Max_plus_one','Zero','Max_part'),
        'sub':('Sum_parts','Left_part','Zero','Max_part'),
        'mul':('Sum_parts','Sum_parts','Zero','Product_parts'),
        'wrong_kind':('Sum_parts','Zero','Zero','One'),
        'tuple':('Field_sum','Width_plus_one','Zero','Zero')}
    assert rows == expected
    return rows

@dataclass(frozen=True)
class Case:
    ordering: str
    kind: str
    at: int | None = None

def scenario_panel():
    for order in ('forward','reverse'):
        for k in DESC_PHASE:
            for i in range(int(k=='preceding_id'),CAP_ROWS):
                yield Case(order,k,i)
    yield Case('forward','healthy')
    yield Case('reverse','healthy')
    yield Case('empty','healthy')
    for k in ('request_write','expected_write'):
        for i in range(CAP_ROWS):
            yield Case('forward',k,i)
    yield Case('forward','derivation_write')
    for label in PRE:
        yield Case('forward',label)

def status_obj(state, count=None, roster=None):
    return [state,count,roster]

def classify(orientation, plan, paths, outcome, n_trace, actions, later):
    q,e,d=paths
    aq = q[0]=='current'
    ae = e[0]=='current'
    expect_same = aq and ae and q[1]==e[1]
    if aq:
        ph = ['conditional',q[1],f'PROCESSED {q[1]}',0 if q[1] else 2]
    elif q[0]=='absent':
        ph = ['missing_request_path',None,None,2]
    else:
        ph = ['unknown_preexisting_contents',None,None,None]
    obj = {
        'paths':{'request':q,'expected':e,'derivation':d},
        'trace_prefix':n_trace,
        'failure':outcome[0], 'first_position':outcome[1],
        'normal_exit':outcome[2], 'generator_marker':outcome[3],
        'later_source_rows_not_modeled':later, 'actions':actions,
        'probe_if_invoked':ph,
        'checks':{'both_exist':q[0]!='absent' and e[0]!='absent',
                  'equal_known_counts':expect_same,
                  'same_known_ordered_ids':expect_same,
                  'full_ordered_plan_in_pair':expect_same and q[1]==len(plan),
                  'derivation_exists':d[0]!='absent',
                  'fresh_derivation':d[0]=='fresh',
                  'fresh_full_derived_plan':d[0]=='fresh' and d[1]==len(plan),
                  'generator_success':outcome[2]==0,
                  'probe_would_return_zero':ph[3]==0,
                  'probe_would_match_expected_ids':aq and ae and ph[1]==e[1],
                  'full_pinned_84_pair':expect_same and len(plan)==CAP_ROWS and q[1]==CAP_ROWS},
    }
    return obj

def transition(spec, seq, roster):
    # Each event is abstract. The original requests/expected/derivation do not exist here.
    ev=[]
    def action(k, i=None):
        ev.append([k,i])
        assert_cap(len(ev)<=CAP_ACTIONS,'abstract actions')
    pre,fault,pos=PRE.get(spec.kind,(None,spec.kind,spec.at))
    req_state,exp_state='preexisting' if pre=='request' else 'absent','preexisting' if pre=='expected' else 'absent'
    derive='stale' if pre=='derivation' else 'absent'
    r,e,t=[],[],[]
    m=None
    rq_open=ex_open=der_open=False
    failure=None
    current=None
    try:
        action('prices.read')
        action('request.open:x')
        if req_state=='preexisting': raise Halt('request_open')
        req_state='current';rq_open=True
        action('expected.open:x')
        if exp_state=='preexisting': raise Halt('expected_open')
        exp_state='current';ex_open=True
        action('cases.read_text_then_splitlines')
        for j,s in enumerate(seq):
            current=j
            action('row.decode_then_duplicate_guard',j)
            if j==pos and fault in ('malformed_json','json_decode'):
                s='{'
            try: obj=decode(s)
            except json.JSONDecodeError: raise Halt('json_decode',j)
            if j==pos and fault=='preceding_id':
                obj['id']=roster[j-1]
            if obj['id'] in t: raise Halt('duplicate_id',j)
            action('row.model',j)
            if j==pos and fault=='invalid_funding': obj['funding']='synthetic-invalid-funding'
            if j==pos and fault=='through_zero': obj['through']=0
            # Step preparation and funds are checked symbolically; full result/token payloads are opaque.
            prep(obj,j)
            action('request.write',j)
            if j==pos and fault=='request_write': raise Halt('request_write',j)
            r.append(obj['id'])
            action('expected.write',j)
            if j==pos and fault=='expected_write': raise Halt('expected_write',j)
            e.append(obj['id'])
            action('trace.insert',j)
            t.append(obj['id'])
        action('expected.close');ex_open=False
        action('request.close');rq_open=False
        action('derivations.open:w')
        if fault=='derivation_open': raise Halt('derivation_open')
        derive='empty_after_open';der_open=True
        action('derivations.write')
        if fault=='derivation_write': raise Halt('derivation_write')
        derive='fresh'
        action('derivations.close');der_open=False
        action('generator.marker')
        m=f'EXPECTED {len(t)}'
        action('generator.return')
    except Halt as x:
        failure=x
        if der_open: action('derivations.close')
        if ex_open: action('expected.close')
        if rq_open: action('request.close')
        action('generator.abort')
    assert r==roster[:len(r)] and e==roster[:len(e)] and t==roster[:len(t)]
    paths=[status_obj(req_state,len(r) if req_state=='current' else None,spec.ordering if req_state=='current' else None),
           status_obj(exp_state,len(e) if exp_state=='current' else None,spec.ordering if exp_state=='current' else None),
           status_obj(derive,len(t) if derive=='fresh' else 0 if derive=='empty_after_open' else None,
                      spec.ordering if derive=='fresh' else None)]
    if failure:
        later=len(seq)-failure.at-1 if failure.at is not None else len(seq) if current is None else 0
        outcome=(failure.phase,failure.at,None,None)
    else:
        later=0
        outcome=(None,None,0 if t else 2,m)
    return classify(spec.ordering,roster,paths,outcome,len(t),len(ev),later),ev

def predicted(spec, seq, roster):
    # Independent prefix-length formulas from successful completed rows, not state steps.
    n=len(roster); o=spec.ordering
    zero = ['absent',None,None]
    blank = ['preexisting',None,None]
    c=lambda k: ['current',k,o]
    stale=['stale',None,None]
    fresh=lambda k: ['fresh',k,o]
    normal=(None,None,0 if n else 2,f'EXPECTED {n}')
    end=lambda cause, i=None:(cause,i,None,None)
    if spec.kind in DESC_PHASE:
        at=spec.at
        stage=DESC_PHASE[spec.kind]
        return classify(o,roster,[c(at),c(at),zero],end(stage,at),at,
                        7+5*at+(1 if spec.kind in ('malformed_json','preceding_id') else 2),n-at-1)
    if spec.kind=='healthy':
        return classify(o,roster,[c(n),c(n),fresh(n)],normal,n,11+5*n,0)
    if spec.kind in ('request_write','expected_write'):
        at=spec.at; extra=int(spec.kind=='expected_write')
        return classify(o,roster,[c(at+extra),c(at),zero],end(spec.kind,at),at,10+5*at+extra,n-at-1)
    if spec.kind=='pre.request':
        return classify(o,roster,[blank,zero,zero],end('request_open'),0,3,n)
    if spec.kind=='pre.expected':
        return classify(o,roster,[c(0),blank,zero],end('expected_open'),0,5,n)
    if spec.kind=='pre.stale.early':
        return classify(o,roster,[c(0),c(0),stale],end('json_decode',0),0,8,n-1)
    if spec.kind=='pre.stale.success':
        return classify(o,roster,[c(n),c(n),fresh(n)],normal,n,11+5*n,0)
    if spec.kind=='pre.stale.open-fault':
        return classify(o,roster,[c(n),c(n),stale],end('derivation_open'),n,8+5*n,0)
    assert spec.kind in ('derivation_write','pre.stale.write-fault')
    return classify(o,roster,[c(n),c(n),['empty_after_open',0,None]],end('derivation_write'),n,10+5*n,0)

def complete_observation(v, plan):
    """Proposed evidence join: trusted-run association is supplied as an explicit premise."""
    if not plan or len(set(plan))!=len(plan):
        return False
    ordered=(v['requests']==v['expected']==v['actual']==list(plan))
    deriv=v['derivation_ids']
    coverage=len(deriv)==len(set(deriv))==len(plan) and set(deriv)==set(plan)
    gate=v['generator']==[0,f'EXPECTED {len(plan)}'] and v['probe']==[0,f'PROCESSED {len(plan)}']
    return ordered and coverage and gate and v['same_run_binding'] and v['answers_match']

def evidence_controls(plan):
    # These deliberately synthetic object shapes test only the proposed completeness predicate.
    def evidence(ids=plan, fresh=True, equal=True):
        return {'requests':list(ids),'expected':list(ids),'actual':list(ids),
                'derivation_ids':list(ids),'same_run_binding':fresh,'answers_match':equal,
                'generator':[0,f'EXPECTED {len(ids)}'],'probe':[0,f'PROCESSED {len(ids)}']}
    broken_order=list(plan); broken_order[0],broken_order[1]=broken_order[1],broken_order[0]
    cases={'complete':evidence(),
           'same_size_reordered':evidence(broken_order),
           'same_size_duplicate':evidence(list(plan[:-1])+[plan[-2]]),
           'matching_short_prefix':evidence(plan[:-1]),
           'correct_ids_stale_derivation':evidence(fresh=False),
           'correct_ids_nonmatching_payload':evidence(equal=False)}
    cases['complete_ids_no_derivation']=evidence()
    cases['complete_ids_no_derivation']['derivation_ids']=[]
    cases['complete_ids_no_generator_marker']=evidence()
    cases['complete_ids_no_generator_marker']['generator']=[None,None]
    cases['complete_ids_no_probe_marker']=evidence()
    cases['complete_ids_no_probe_marker']['probe']=[None,None]
    answers={k:complete_observation(v,plan) for k,v in cases.items()}
    assert sum(answers.values())==1 and answers['complete']
    return {'outcomes':answers,
            'edits':{'same_size_reordered':[0,1],
                     'same_size_duplicate':{'replace':len(plan)-1,'from':len(plan)-2}}}

def build(root, bindings):
    expected=decode(bindings.read_bytes())
    data={p:(root/p).read_bytes() for p in expected}
    assert all(digest(data[p])==h for p,h in expected.items())
    price_table=validate_measures(data['compiler/src/meter.ml'].decode())
    # These excerpts remain inert; source-map assertions guard drift in the modeled boundaries.
    source=data['compiler/meter_oracle.py'].decode()
    probe=data['compiler/src/meter_probe.ml'].decode()
    documentation=data['compiler/METER.md'].decode()
    order_check=['table = price_table(args.prices)','args.requests.open("x"','args.expected.open("x"',
                 'args.cases.read_text(encoding=', 'case = json.loads(line)', 'if case["id"] in traces:',
                 'row, result, trace = model(table, case)','requests.write(', 'expected.write(',
                 'traces[case["id"]] = trace','args.derivations.write_text(', 'print("EXPECTED", len(traces))']
    i=source.index('def main():')
    for cue in order_check: i=source.index(cue,i)+len(cue)
    i=probe.index('let run requests actual')
    for cue in ('In_channel.with_open_bin requests', 'Probe_output.with_open_bin actual',
                'String.ends_with ~suffix:"\\r"', 'match String.split_on_char', 'run_case budget fault_at steps',
                'incr count;', 'Printf.printf "PROCESSED %d', 'if !count = 0 then 2 else 0'):
        i=probe.index(cue,i)+len(cue)
    assert 'Boolean' not in price_table and 'prices are provisional' in documentation
    lines=data['compiler/fixtures/meter/cases.jsonl'].decode().splitlines()
    assert_cap(len(lines)<=CAP_ROWS,'rows')
    cases=[decode(line) for line in lines]
    rosters={'forward':[x['id'] for x in cases], 'reverse':[x['id'] for x in reversed(cases)], 'empty':[]}
    assert len(set(rosters['forward']))==len(lines)==CAP_ROWS
    inventory=[]
    for i,(line,case) in enumerate(zip(lines,cases,strict=True),1):
        through,budget,quotes=prep(case,i-1)
        inventory.append({'line':i,'id':case['id'],'funding':case['funding'],'through':through,
                          'steps':len(quotes),'known_prefix_budget':str(budget),
                          'line_sha256_no_lf':digest(line.encode())})
    sources={'forward':lines,'reverse':lines[::-1],'empty':[]}
    records=[]; samples={}
    for s in scenario_panel():
        assert_cap(len(records)+1<=CAP_CASE,'scenarios')
        sequence,plan=sources[s.ordering],rosters[s.ordering]
        row,ev=transition(s,sequence,plan)
        reference=predicted(s,sequence,plan)
        if row!=reference:
            differing={k:(row[k],reference[k]) for k in row if row[k]!=reference[k]}
            raise AssertionError((s,differing))
        label=s.ordering+'/'+s.kind+('' if s.at is None else '/'+str(s.at+1))
        records.append({'id':label,'kind':s.kind,'order':s.ordering,**row})
        samples.setdefault(s.ordering+'/'+s.kind, {'id':label,'events':ev})
    counts=Counter((x['failure'] if x['failure'] else 'normal_exit_'+str(x['normal_exit'])) for x in records)
    book=evidence_controls(rosters['forward'])
    assert_cap(len(records)+len(book['outcomes'])<=CAP_CASE,'scenarios including controls')
    return {'schema':'loom-meter-prefix-author-desk/v1','pin':PIN,'cap':[CAP_CASE,CAP_ROWS,CAP_ACTIONS],
            'path_tuple':'[file_state, exact prefix count or null, roster name or null]; IDs = named roster prefix',
            'pos_convention':'first_position is zero-based; the suffix on id, when present, is one-based',
            'rosters':rosters,'inventory':inventory,'measures':price_table,
            'scope':'Logical sink calls, not persisted bytes; expected/actual payload fit remains untested.',
            'summary':{'primary':len(records),'evidence_controls':len(book['outcomes']),
                       'steps':sum(x['steps'] for x in inventory),'outcomes':dict(sorted(counts.items())),
                       'class_totals':{k:sum(x['checks'][k] for x in records) for k in records[0]['checks']},
                       'probe_conditional':dict(sorted(Counter(map(str,(x['probe_if_invoked'][3] for x in records))).items())),
                       'max_actions':max(x['actions'] for x in records)},
            'records':records,'smallest_traces':samples,'completeness_controls':book}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('public_root',type=Path)
    parser.add_argument('input_manifest',type=Path)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--out',type=Path)
    mode.add_argument('--check',type=Path)
    a=parser.parse_args()
    try: result=build(a.public_root,a.input_manifest)
    except Cap as e:
        print('CAPPED:',e)
        return 2
    encoded=(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n').encode()
    if a.check: assert a.check.read_bytes()==encoded,'export bytes differ'
    else:
        with a.out.open('xb') as f:f.write(encoded)
    print(json.dumps(result['summary'], sort_keys=True))
    print('SHA-256',digest(encoded))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
