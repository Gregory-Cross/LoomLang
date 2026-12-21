"""Bounded desk replay. Does not import or execute the Loom repository."""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

MAX_BITS = 65536
MAX_STEPS = 32
PIN = '554bea9417426cbcedfb2d0117e2b274058d5a66'
STRUCT = ('entry', 'literal', 'variable', 'call', 'return')
OPS = ('add', 'sub', 'mul')
ROWS = STRUCT + OPS + ('wrong_kind', 'tuple')
COMPONENTS = ('A', 'R', 'T', 'W')
FIELDS = ('requested_quote', 'status', 'effective_bill', 'location',
          'failed_debit', 'balance_after', 'callback_calls', 'callback_balance',
          'callback_insertions')
PEAK = 0

class Capped(Exception):
    pass

class FundingError(Exception):
    pass

class ProbeGuard(Exception):
    pass

@dataclass(frozen=True)
class DPower:
    exponent: int

@dataclass(frozen=True)
class Quote:
    event: str
    amounts: tuple | None
    reason: str = ''

    @property
    def total(self):
        return None if self.amounts is None else integer(sum(self.amounts))

    def wire(self):
        fields = '?' + self.reason if self.amounts is None else ','.join(
            map(str, self.amounts + (self.total,)))
        return f'{self.event}({fields})'

@dataclass(frozen=True)
class Trace:
    budget: int
    steps: tuple
    prep: tuple

    def wire(self):
        return ';'.join([f'budget={self.budget}', *(
            '|'.join(map(str, row)) for row in self.steps)])


def integer(n):
    global PEAK
    width = n.bit_length()
    if n < 0 or width > MAX_BITS:
        raise Capped('natural above integer cap')
    PEAK = max(PEAK, width)
    return n


def decimal(s):
    if len(s) > 20000:
        raise Capped('decimal input above budgeted lexical bound')
    return integer(int(s))


# DOCUMENTARY SIDE. Transcribed independently from METER.md:7–26,30–42.
# Does not use/refer to the production selector table.
def width_doc(value):
    if type(value) is int:
        return max(1, value.bit_length())
    if isinstance(value, DPower):
        return integer(value.exponent + 1)
    return 1


def documented_values(s):
    if s == 'none':
        return None
    if s == 'empty':
        return ()
    if s == 'nested':
        return ((), ())
    if s.startswith('2^'):
        n = decimal(s[2:])
        if n >= MAX_BITS:
            if n != 65536:
                raise Capped('unplanned symbolic power')
            return DPower(n)
        return integer(1 << n)
    if not re.fullmatch(r'0|[1-9][0-9]*', s):
        raise ValueError('documentary operand syntax')
    return decimal(s)


def documented_invoices(row, a=0, b=0, *, width=0, field_sum=0):
    if row in ('entry', 'literal', 'variable', 'call'):
        return (0, 0, 0, 1)
    if row == 'return':
        return (0, 0, 0, 0)
    if row == 'add':
        return (integer(a + b), integer(max(a,b) + 1), 0, max(a,b))
    if row == 'sub':
        return (integer(a + b), a, 0, max(a,b))
    if row == 'mul':
        return (integer(a + b), integer(a + b), 0, integer(a * b))
    if row == 'wrong_kind':
        return (integer(a + b), 0, 0, 1)
    if row == 'tuple':
        return (field_sum, integer(width + 1), 0, 0)
    raise ValueError(row)


def documented_natural(v):
    return type(v) is int or isinstance(v, DPower)


def documented_result(kind, operands):
    if kind == 'tuple':
        return operands
    if not all(map(documented_natural, operands)):
        return None
    a,b = operands
    if isinstance(a, DPower) or isinstance(b, DPower):
        if kind == 'mul' and isinstance(a, DPower) and isinstance(b, DPower):
            return DPower(integer(a.exponent+b.exponent))
        raise Capped('unsupported symbolic arithmetic')
    if kind == 'add':
        return integer(a+b)
    if kind == 'sub':
        return integer(max(0,a-b))
    if kind == 'mul':
        return integer(a*b)
    raise ValueError(kind)


def doc_quote(step):
    kind,*args = step
    if kind in STRUCT:
        assert not args
        return Quote(kind, documented_invoices(kind)), (), False
    if kind == 'bits':
        op, left, right = args
        a,b = decimal(left),decimal(right)
        assert op in OPS and a>0 and b>0
        return Quote(op,documented_invoices(op,a,b)), (), False
    if kind == 'unavailable':
        op, reason = args
        assert op in OPS and reason.strip()
        return Quote(op,None,reason), (), False
    v = tuple(map(documented_values,args))
    if kind == 'tuple':
        return Quote(kind,documented_invoices(kind,width=len(v),
            field_sum=integer(sum(width_doc(x) for x in v)))), v, True
    assert kind in OPS and len(v)==2
    a,b = map(width_doc,v)
    if all(map(documented_natural,v)):
        return Quote(kind,documented_invoices(kind,a,b)),v,True
    return Quote('wrong-kind/'+kind,documented_invoices('wrong_kind',a,b)),v,True


def doc_budget(case, quotes):
    prefix_length=case.get('through',len(quotes))
    if not 1 <= prefix_length <= len(quotes):
        raise FundingError('bad funding prefix')
    demand=integer(sum(sum(q.amounts) for q in quotes[:prefix_length] if q.amounts is not None))
    funding=case['funding']
    if funding=='zero':
        return 0
    if funding=='exact':
        return demand
    if funding=='one-less':
        if demand==0: raise FundingError('one-less at zero threshold')
        return demand-1
    if funding.startswith('spare:'):
        return integer(demand+decimal(funding.partition(':')[2]))
    raise FundingError('unknown funding')


def doc_graph(value):
    nodes={value}
    if isinstance(value,tuple):
        for field in value:
            nodes |= doc_graph(field)
    return nodes


def make_balance(used,remaining):
    return f'{used},{remaining}'


def prefix_trace(case, plans, budget):
    """One prefix ledger: decide earliest failure by cumulative offers first."""
    cumulative=[]; subtotal=0; cutoff=None
    for i,(q,_,_) in enumerate(plans):
        if q.amounts is None:
            if cutoff is None: cutoff=(i,'fuel.bound_unavailable',q)
        else:
            subtotal=integer(subtotal+sum(q.amounts))
            if cutoff is None and subtotal>budget: cutoff=(i,'fuel.insufficient',q)
        cumulative.append(subtotal)
    used=0; visible=[]; preparation=[]
    values={None}
    for i,(q,args,build) in enumerate(plans):
        prior=len(values)
        for argument in args:
            values |= doc_graph(argument)
        preparation.append(len(values)-prior)
        inventory=len(values)
        if cutoff is not None and i>=cutoff[0]:
            loc,status,effective=cutoff
            balance=make_balance(used,budget-used)
            visible.append((q.wire(),status,effective.wire(),loc,'0',balance,0,'-',0))
            continue
        used=cumulative[i]
        account=make_balance(used,budget-used)
        fault=case.get('fault_at')==i
        if build and not fault:
            values |= doc_graph(documented_result(case['steps'][i][0],args))
        visible.append((q.wire(),'callback-fault' if fault else 'paid',
                        q.wire(),i,'-',account,1,account,len(values)-inventory))
    return Trace(budget,tuple(visible),tuple(preparation))


def documented(case,budget=None):
    steps=case['steps']
    if len(steps)>MAX_STEPS:
        raise Capped('too many steps')
    plans=[doc_quote(s) for s in steps]
    if budget is None:
        budget=doc_budget(case,[q for q,_,_ in plans])
    return prefix_trace(case,plans,budget)

# Test-side visible selector reader. Neither documented_invoices nor the
# subject's reserve-style payment/interner is used to infer these quotes.
def parse_reader(meter):
    marker='let provisional_prices = [\n'
    assert meter.count(marker)==1
    table={}
    for raw in meter.split(marker,1)[1].split('\n]',1)[0].splitlines():
        match=re.fullmatch(r'\s*([a-zA-Z_]+)_row,\s*\(([a-zA-Z_]+),\s*([a-zA-Z_]+),\s*([a-zA-Z_]+),\s*([a-zA-Z_]+)\);',raw)
        assert match is not None
        key=match.group(1).lower()
        assert key not in table
        table[key]=match.groups()[1:]
    assert tuple(table)==ROWS
    return table


def from_reader(table,step):
    kind,*args=step
    left=right=width=fields=0
    operands=(); build=False; row=event=kind
    if kind in STRUCT:
        assert not args
    elif kind=='bits':
        row=event=args[0]
        left,right=map(decimal,args[1:])
        assert left>0 and right>0 and row in OPS
    elif kind=='unavailable':
        assert args[0] in OPS and args[1].strip()
        return Quote(args[0],None,args[1]),(),False
    else:
        operands=tuple(map(documented_values,args)); build=True
        if kind=='tuple':
            width=len(operands)
            fields=sum(map(width_doc,operands))
        else:
            assert kind in OPS and len(operands)==2
            left,right=map(width_doc,operands)
            if not all(map(documented_natural,operands)):
                row='wrong_kind'; event='wrong-kind/'+kind
    sizes={'Zero':0,'One':1,'Left_part':left,'Sum_parts':left+right,
           'Max_part':max(left,right),'Max_plus_one':max(left,right)+1,
           'Product_parts':left*right,'Field_sum':fields,
           'Width_plus_one':width+1}
    # Match the eager dictionary in the visible Python reader.
    for value in sizes.values():
        integer(value)
    return Quote(event,tuple(sizes[s] for s in table[row])),operands,build


def reader(case,table):
    plans=[from_reader(table,step) for step in case['steps']]
    count=case.get('through',len(plans))
    if count<1 or count>len(plans):
        raise FundingError('bad funding prefix')
    total=0
    for quote,_,_ in plans[:count]:
        price=quote.total
        if price is not None:
            total=integer(total+price)
    mode=case['funding']
    if mode=='exact': budget=total
    elif mode=='zero': budget=0
    elif mode=='one-less' and total: budget=total-1
    elif mode.startswith('spare:'): budget=integer(total+decimal(mode[6:]))
    else: raise FundingError('one-less at zero threshold' if mode=='one-less' else 'unknown funding')
    return prefix_trace(case,plans,budget)


# Subject-side second interpretation, guided by meter.ml, meter_probe.ml,
# meter.mli and value.ml. Whole steps reserve against live balance, not prefix
# sums; the store uses ordered child IDs and per-kind keys, not doc_graph sets.
def parse_subject(meter):
    lines=meter.splitlines()
    start=lines.index('let provisional_prices = [')
    stop=lines.index(']',start+1)
    table={}
    for line in lines[start+1:stop]:
        row,rhs=line.strip().split(',',1)
        assert row.endswith('_row')
        assert rhs.strip()[0]=='(' and rhs.endswith(');')
        key=row[:-4].lower()
        selectors=tuple(x.strip() for x in rhs.strip()[1:-2].split(','))
        assert key not in table and len(selectors)==4
        table[key]=selectors
    assert tuple(table)==ROWS
    return table


class Store:
    def __init__(self):
        self.nodes=[('O',)]
        self.by_shape={('O',):0}

    def put(self,shape):
        if shape in self.by_shape:
            return self.by_shape[shape]
        i=len(self.nodes)
        self.by_shape[shape]=i
        self.nodes.append(shape)
        return i

    def arg(self,s):
        match s:
            case 'none':
                return 0
            case 'empty':
                return self.put(('T',()))
            case 'nested':
                e=self.put(('T',()))
                return self.put(('T',(e,e)))
        t=s.partition('^')
        if t[:2]==('2','^'):
            n=decimal(t[2])
            if n==65536:
                return self.put(('P',n))
            if n>=MAX_BITS:
                raise Capped('unplanned symbolic power')
            return self.put(('N',integer(1<<n)))
        return self.put(('N',decimal(s)))

    def part(self,i):
        kind,*fields=self.nodes[i]
        if kind=='P': return integer(fields[0]+1)
        if kind=='N': return 1 if fields[0]==0 else fields[0].bit_length()
        return 1

    def is_nat(self,i):
        return self.nodes[i][0] in ('N','P')

    def finish(self,kind,ids):
        if kind=='tuple':
            self.put(('T',ids))
            return
        if kind not in OPS or not all(self.is_nat(i) for i in ids):
            return  # wrong kind returns preexisting None.
        (k,a),(l,b)=(self.nodes[i] for i in ids)
        if (k,l)==('P','P') and kind=='mul':
            self.put(('P',integer(a+b)))
            return
        if (k,l)!=('N','N'):
            raise Capped('unsupported symbolic construction')
        if kind=='add':
            c=a+b
        elif kind=='sub':
            c=a-b if a>=b else 0
        else:
            c=a*b
        self.put(('N',integer(c)))


def subject_price(s,l,r,w,f):
    match s:
        case 'Zero': return 0
        case 'One': return 1
        case 'Left_part': return l
        case 'Sum_parts': return integer(l+r)
        case 'Max_part': return l if l>=r else r
        case 'Max_plus_one': return integer((l if l>=r else r)+1)
        case 'Product_parts': return integer(l*r)
        case 'Field_sum': return f
        case 'Width_plus_one': return integer(w+1)
    raise ValueError('bad component selector')


def subject_quote(table,step,store):
    label=step[0]; row=label; ids=(); construction='none'
    a=b=w=f=0
    if label in STRUCT:
        assert len(step)==1
    elif label=='bits':
        _,row,left,right=step
        label=row
        a=decimal(left); b=decimal(right)
        assert a and b and row in OPS
    elif label=='unavailable':
        _,op,reason=step
        assert op in OPS and reason.strip()
        return Quote(op,None,reason),ids,construction
    elif label=='tuple':
        ids=tuple(store.arg(x) for x in step[1:])
        w=len(ids); f=integer(sum(store.part(i) for i in ids))
        construction='tuple'
    else:
        assert label in OPS and len(step)==3
        i,j=(store.arg(x) for x in step[1:])
        ids=i,j
        a=store.part(i); b=store.part(j)
        if store.is_nat(i) and store.is_nat(j):
            construction=label
        else:
            row='wrong_kind'
            label='wrong-kind/'+label
    return Quote(label,tuple(subject_price(s,a,b,w,f) for s in table[row])),ids,construction


def subject(case,table,budget,*,unpaid_at=None,guard=True):
    balance_used=0; balance_remaining=budget
    latched=None; history=[]; prep=[]
    store=Store()
    for index,step in enumerate(case['steps']):
        before_prep=len(store.nodes)
        q,args,construction=subject_quote(table,step,store)
        inventory=len(store.nodes)
        prep.append(inventory-before_prep)
        c=q.total
        if latched is None:
            if c is None:
                latched=('fuel.bound_unavailable',q,index)
            elif balance_remaining<c:
                latched=('fuel.insufficient',q,index)
        if latched is not None:
            status,effective,location=latched
            failed_debit='0'
            calls=0; during='-'
            if unpaid_at==index:
                calls=1; during=make_balance(balance_used,balance_remaining)
                store.finish(construction,args)
            if guard and (calls or len(store.nodes)!=inventory):
                raise ProbeGuard(f'unpaid construction at {index}')
        else:
            effective=q; location=index; failed_debit='-'
            balance_used=integer(balance_used+c)
            balance_remaining=integer(balance_remaining-c)
            calls=1; during=make_balance(balance_used,balance_remaining)
            if case.get('fault_at')==index:
                status='callback-fault'
            else:
                status='paid'
                store.finish(construction,args)
        if balance_used+balance_remaining!=budget:
            raise ProbeGuard('fuel conservation')
        history.append((q.wire(),status,effective.wire(),location,failed_debit,
                        make_balance(balance_used,balance_remaining),calls,during,
                        len(store.nodes)-inventory))
    return Trace(budget,tuple(history),tuple(prep))

def changed(table,row,col):
    old=table[row][col]
    new='One' if old=='Zero' else 'Zero'
    values=list(table[row]); values[col]=new
    return {**table,row:tuple(values)},old,new


def requested_row(step,q):
    if q.amounts is None:
        return None
    if q.event.startswith('wrong-kind/'):
        return 'wrong_kind'
    return q.event


def first_diff(a,b,cols=None):
    assert len(a.steps)==len(b.steps)
    if cols is None: cols=range(len(FIELDS))
    for i,(left,right) in enumerate(zip(a.steps,b.steps)):
        for j in cols:
            if left[j]!=right[j]:
                return i,FIELDS[j]
    return None


def affected(diff):
    return '' if diff is None else str(diff[0])


def request(case,budget):
    effective=case.get('fault_at','-')
    return '\t'.join((case['id'],'trace',str(budget),str(effective),
        ';'.join(','.join(s) for s in case['steps'])))


HAND={
64: (27,[(1,26),(2,25),(2,25),(2,25),(2,25)],'PPIII',[0,1,2,2,2],[0,0,2,0,0]),
66: (25,[(0,25),(0,25),(0,25)],'III',[0,0,0],[2,0,0]),
67: (10,[(1,9),(9,1),(9,1),(10,0)],'PFPP',[0,1,2,3],[0,2,0,0]),
68: (2,[(1,1),(1,1),(2,0)],'PFP',[0,1,2],[0,0,0]),
69: (2,[(1,1),(2,0),(2,0),(2,0)],'PPUU',[0,1,2,2],[0,0,0,0]),
}
def check_hand(cases,baselines):
    name={'P':'paid','I':'fuel.insufficient','U':'fuel.bound_unavailable','F':'callback-fault'}
    assert {j for j,c in enumerate(cases,1)
            if 'through' in c or 'fault_at' in c}==set(HAND)
    for line,(cost,balances,code,locs,prep) in HAND.items():
        trace=baselines[line-1]
        assert trace.budget==cost and list(trace.prep)==prep
        for observed,(u,r),tag,loc in zip(trace.steps,balances,code,locs,strict=True):
            call=int(tag in 'PF')
            effective=trace.steps[loc][0]
            during=f'{u},{r}' if call else '-'
            fail='-' if call else '0'
            assert observed[1:]==(name[tag],effective,loc,fail,f'{u},{r}',call,during,0)
    return sorted(HAND)


def control_check(cases,docs,rt,st):
    byid={c['id']:(c,d) for c,d in zip(cases,docs,strict=True)}
    c,d=byid['control.planted-wrong-price']
    mreader,orig,new=changed(rt,'add',3)
    msubject,*_=changed(st,'add',3)
    fixed=subject(c,msubject,d.budget)
    assert d.budget==18 and d.steps[3][1]=='fuel.insufficient' and fixed.steps[3][1]=='paid'
    first_fixed=first_diff(d,fixed)
    assert first_fixed==(3,'requested_quote')
    p=reader(c,mreader); same=subject(c,msubject,p.budget)
    reference=documented(c,p.budget)
    first_doc=first_diff(reference,same)
    assert p.budget==14 and first_diff(p,same) is None and first_doc==(3,'requested_quote')
    op=subject(c,st,p.budget)
    assert first_diff(reference,op) is None and first_diff(p,op)==(3,'requested_quote')
    results={
        'fixed_price':{'selector':f'add.W:{orig}->{new}','request_changed':False,
          'budget':d.budget,'expected_final':d.steps[3],
          'altered_final':fixed.steps[3],'first':first_fixed,'grade':'DETECTABLE'},
        'shared_price':{'selector':f'add.W:{orig}->{new}','original_budget':d.budget,
          'recomputed_budget':p.budget,'expected_final':p.steps[3],
          'altered_final':same.steps[3],'documented_same_request_final':reference.steps[3],
          'first_documented':first_doc,'grade':'FALSE_AGREEMENT'},
        'reader_only':{'same_request':True,'budget':p.budget,'first':first_diff(p,op),
          'grade':'DETECTABLE'},
    }
    for n in ('arithmetic.add-zero.one-less','arithmetic.add.one-less'):
        c,d=byid[n]
        try: subject(c,st,d.budget,unpaid_at=0)
        except ProbeGuard as e: guarded=str(e)
        else: raise AssertionError('unpaid guard not effective')
        weakened=subject(c,st,d.budget,unpaid_at=0,guard=False)
        detectable=first_diff(d,weakened)
        hidden=first_diff(d,weakened,cols=range(6))
        assert detectable==(0,'callback_calls') and hidden is None
        assert weakened.steps[0][6]==1
        assert weakened.steps[0][8]==(0 if n=='arithmetic.add-zero.one-less' else 1)
        results['unpaid_guard:'+n]={'with_probe_guard':guarded,'without_guard':weakened.steps[0],
          'documented':d.steps[0],'full_comparison':detectable,
          'omitting_all_callback_fields':hidden}
    return results


def make_summary(baselines,case_schema,modes,by_mut,stats,results):
    before=Counter(row[1] for trace in baselines for row in trace.steps)
    return {
        'classification':'INFERENCE: finite author desk model, not native behavior',
        'baseline':{'descriptors':len(case_schema),'requested_steps':sum(len(t.steps) for t in baselines),
                    'exclusive_status_counts':dict(before),
                    'prep_insertions':sum(sum(t.prep) for t in baselines),
                    'callback_insertions':sum(row[8] for t in baselines for row in t.steps),
                    'max_steps':max(len(t.steps) for t in baselines),
                    'symbolic_fixture_lines':[z['case'] for z in case_schema if z['lane']=='P'],
                    'materialized_integer_bit_cap':MAX_BITS,'peak_integer_width_observed':PEAK},
        'arms':{arm:dict(stats[arm]) for arm in modes},
        'mutations':by_mut,'controls':sorted(results),
    }


def evidence(cases,reader_table,subject_table):
    assert len(cases)==84 and sum(len(x['steps']) for x in cases)==154
    assert len({case['id'] for case in cases})==84
    docs=[]; inventory=[]; requests=[]; response=[]
    for i,c in enumerate(cases,1):
        d=documented(c); r=reader(c,reader_table); s=subject(c,subject_table,d.budget)
        assert request(c,d.budget)==request(c,r.budget)
        assert d==r==s,(i,d,r,s)
        docs.append(d); requests.append(request(c,d.budget))
        response.append(c['id']+'\t'+d.wire())
        symbolic=any('2^65536' in step for step in c['steps'])
        inventory.append({'case':i,'id':c['id'],'lane':'P' if symbolic else 'I',
                          'descriptor':c,'original_budget':d.budget,
                          'prep_insertions_by_step':d.prep,
                          'requested_rows':[
                              requested_row(step,doc_quote(step)[0]) for step in c['steps']]})
    assert [z['case'] for z in inventory if z['lane']=='P']==[71,72]
    hand=check_hand(cases,docs)
    controls=control_check(cases,docs,reader_table,subject_table)
    modes=('fixed','shared','reader_only')
    stats={m:Counter() for m in modes}
    by_mut=[]; matrix=[]
    for row in ROWS:
        for col,field in enumerate(COMPONENTS):
            mr,old,new=changed(reader_table,row,col)
            ms,oldt,newt=changed(subject_table,row,col)
            assert (old,new)==(oldt,newt)
            m=f'{len(by_mut)+1:02}'
            counts={arm:Counter() for arm in modes}; masked=Counter()
            for i,(c,d,meta) in enumerate(zip(cases,docs,inventory,strict=True),1):
                is_affected=[n for n,x in enumerate(meta['requested_rows']) if x==row]
                raw_changed=[n for n,s in enumerate(c['steps'])
                    if from_reader(mr,s)[0].wire()!=d.steps[n][0]]
                assert set(raw_changed)<=set(is_affected)
                exposure='V' if raw_changed else 'M' if is_affected else 'U'
                masked[exposure]+=1
                affected_prefix=(str(is_affected[0]) if is_affected else '',
                                 str(raw_changed[0]) if raw_changed else '')
                afixed=subject(c,ms,d.budget)
                assert [q[0] for q in afixed.steps]==[
                    from_reader(mr,s)[0].wire() for s in c['steps']]
                try:
                    mutated_expected=reader(c,mr)
                except FundingError as e:
                    assert str(e)=='one-less at zero threshold'
                    mutated_expected=None
                for arm in modes:
                    prefix=(m,str(i),arm,meta['lane'],exposure,*affected_prefix)
                    for tally in (counts[arm],stats[arm]):
                        tally['attempted']+=1
                        tally['symbolic' if meta['lane']=='P' else 'materialized']+=1
                        tally['quote_exposure_'+exposure]+=1
                    if arm!='fixed' and mutated_expected is None:
                        for tally in (counts[arm],stats[arm]):
                            tally['invalid_request']+=1
                        matrix.append((*prefix,'G',*(['']*11)))
                        continue
                    p=d if arm=='fixed' else mutated_expected
                    b=p.budget
                    actual=afixed if arm=='fixed' else subject(c,ms if arm=='shared' else subject_table,b)
                    cf=documented(c,b)
                    req_changed=request(c,b)!=request(c,d.budget)
                    p_diff=first_diff(d,p)
                    a_diff=first_diff(d,actual)
                    detected=first_diff(p,actual)
                    cf_diff=first_diff(cf,actual)
                    action_cols=(1,3,4,5,6,7,8)
                    transaction_diff=first_diff(cf,actual,cols=action_cols)
                    assert p.prep==actual.prep or transaction_diff is not None
                    false_agreement=detected is None and cf_diff is not None
                    grade='D' if detected else 'F' if false_agreement else 'A'
                    if arm=='fixed': assert bool(detected)==bool(raw_changed)
                    if arm=='reader_only': assert cf_diff is None and bool(detected)==bool(raw_changed)
                    if arm=='shared': assert detected is None and false_agreement==bool(raw_changed)
                    p_changed=d.wire()!=p.wire()
                    a_changed=d.wire()!=actual.wire()
                    for tally in (counts[arm],stats[arm]):
                        tally['grade_'+grade]+=1
                        if req_changed: tally['request_changed']+=1
                        if p_changed: tally['prediction_changed_vs_original']+=1
                        if a_changed: tally['actual_changed_vs_original']+=1
                        if cf_diff: tally['actual_differs_from_documented_same_request']+=1
                        if transaction_diff: tally['transaction_differs_from_documented_same_request']+=1
                        elif cf_diff: tally['only_invoices_differ_from_documented_same_request']+=1
                    matrix.append((*prefix,grade,str(b),str(int(req_changed)),str(int(p_changed)),str(int(a_changed)),
                                   affected(p_diff),affected(a_diff),affected(detected),
                                   detected[1] if detected else '',affected(cf_diff),
                                   affected(transaction_diff),cf_diff[1] if cf_diff else ''))
            by_mut.append({'id':m,'row':row,'component':field,'selector_before':old,
                           'selector_after':new,'exposure':dict(masked),
                           'arms':{arm:dict(counts[arm]) for arm in modes}})
    header=('mutation','case','arm','lane','exposure','first_selected_step','first_changed_quote_step',
            'grade','budget','request_changed','prediction_changed','actual_changed',
            'first_prediction_change','first_actual_change','first_disagreement','disagreement_field',
            'first_same_request_doc_divergence','first_same_request_tx_divergence','doc_divergence_field')
    assert len(matrix)==10080 and all(len(row)==len(header) for row in matrix)
    summary=make_summary(docs,inventory,modes,by_mut,stats,controls)
    summary['manual_fixture_lines_verified']=hand
    summary['materialized_comparisons']=sum(z[3]=='I' for z in matrix)
    summary['symbolic_comparisons']=sum(z[3]=='P' for z in matrix)
    summary['matrix_rows']=len(matrix)
    def lines(items):
        return ''.join(x+'\n' for x in items)
    return {
        'INVENTORY.json': dumps(inventory),
        'MATRIX.tsv': lines('\t'.join(row) for row in (header,*matrix)),
        'SUMMARY.json': dumps(summary),
        'REQUESTS.tsv':lines(requests),
        'BASELINE.tsv':lines(response),
        'CONTROLS.json':dumps(controls),
        'DEPENDENCIES.json':dumps(dependencies(reader_table)),
    }


def dependencies(selectors):
    return {
      'classification':'SOURCE paths and bounded INFERENCE; prices provisional',
      'sources':{
       'documented_tariff':'compiler/METER.md:7–26',
       'documented_state':'compiler/METER.md:28–42',
       'subject_price':'compiler/src/meter.ml:24–104',
       'subject_state':'compiler/src/meter.ml:106–148; compiler/src/meter.mli:10–44',
       'reader_selector_and_quote':'compiler/meter_oracle.py:14–28,31–100',
       'reader_budget':'compiler/meter_oracle.py:110–129',
       'reader_expected':'compiler/meter_oracle.py:123–166',
       'reader_generation':'compiler/meter_oracle.py:169–189',
       'fixture_roster':'compiler/fixtures/meter/cases.jsonl:1–84',
       'probe':'compiler/src/meter_probe.ml:45–127,129–155',
       'canonical_inventory':'compiler/src/value.ml:15–16,51,58–86,88–114',
      },
      'production_selectors_A_R_T_W': selectors,
      'fields':[
        {'item':'quote event and A/R/T/W/total',
         'expected':'source selector names in subject table; fixture operand values and independent integer measures; oracle uses part/width/field formulas',
         'actual':'row_of plus measurements and List.assoc selector values; unavailable supplied by protocol, not tariff',
         'shared':'all four price selectors for all ten rows; numeric formula interpretation implemented separately',
         'anchor':'fixed documented per-component bill and total per row; no native dependency in this audit'},
        {'item':'request starting budget',
         'expected':'sum of known quotes in descriptor prefix; funding exact, one-less, zero or spare',
         'actual':'uses decimal budget carried by request; does not calculate funding from steps',
         'shared':'price table changes input through reader even though probe just consumes input',
         'anchor':'freeze exact/one-less budgets independent of subject tariff plus zero-threshold validity'},
        {'item':'ordered requests and fault location',
         'expected':'descriptor order; through limits funding, not transmitted steps; fault_at separate',
         'actual':'tab request parsing then comma/semicolon parsing and indexed steps, including after a stop',
         'shared':'same fixture schedule, not independent evidence selection',
         'anchor':'explicit list and position checks; retain requested and effective quotations'},
        {'item':'effective stop and failed debit',
         'expected':'first unavailable or insufficient, no debit, latch through all later requests',
         'actual':'reserve checks state first, nonblank unavailable reason, otherwise balance; reports saved effective quote',
         'shared':'expected charge data, not state machine implementation',
         'anchor':'intentional unavailable, one-less and later cheaper/free requested controls'},
        {'item':'callback count and balance',
         'expected':'paid including zero; full debit first; injected fault after observing balance; stop calls zero',
         'actual':'build wrapper increments count, observes state, then faults/constructs; unpaid guard checks count',
         'shared':'price changes debit but callback observer uses actual state, not reader arithmetic',
         'anchor':'full balance and callback fields, including suppressed-guard countermodel'},
        {'item':'callback insertion delta',
         'expected':'prepare and intern operands before baseline; fresh canonical result yields a node; wrong-kind none existing',
         'actual':'snapshot after prepare; quotation purity check; observe interned_count after pay',
         'shared':'canonical semantics are assumed in paired models, no execution',
         'anchor':'fresh/reused and unpaid/paid delta checks; distinguish prep, canonical insertion and physical allocation'},
      ],
      'blind_spot_limits':[
         'The oracle generates expected rows; no native comparator is executed or assumed.',
         'The meter probe reports no constructed result value; zero insertions by itself does not establish no work.',
         'A changed recomputed budget alone is not a detected mismatch.',
         'The case matrix tests each descriptor separately; invalid funding in one row can abort batch generation in source.',
         'Trace observations are transaction evidence only under the tested tariff and scheduled fixture envelope.',
      ]
    }


def dumps(o):
    return json.dumps(o,indent=2,ensure_ascii=False)+'\n'


def loads_public(root):
    names=['compiler/METER.md','compiler/meter_oracle.py',
           'compiler/fixtures/meter/cases.jsonl','compiler/src/meter.ml',
           'compiler/src/meter.mli','compiler/src/meter_probe.ml','compiler/src/value.ml']
    binding=json.loads(Path(__file__).with_name('INPUT_BINDINGS.json').read_bytes())
    assert binding['base_commit']==PIN
    pins={r['path']:r['sha256'] for r in binding['files']}
    assert set(pins)==set(names) and len(binding['files'])==len(names)
    sources={}
    for n in names:
        raw=(root/n).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=pins[n]:
            raise ValueError('public source digest changed: '+n)
        sources[n]=raw.decode('utf-8')
    return sources


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--public',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--replay',action='store_true')
    args=p.parse_args()
    source=loads_public(args.public)
    cases=[json.loads(line) for line in source['compiler/fixtures/meter/cases.jsonl'].splitlines()]
    text=source['compiler/src/meter.ml']
    rt=parse_reader(text); st=parse_subject(text)
    assert rt==st
    results=evidence(cases,rt,st)
    for name,content in results.items():
        path=args.output/name
        payload=content.encode('utf-8')
        if args.replay:
            assert path.read_bytes()==payload,name
        else:
            with path.open('xb') as fp:
                fp.write(payload)
    s=json.loads(results['SUMMARY.json'])
    print('seven public bindings checked; Python source not imported')
    print(f"{s['baseline']['descriptors']} descriptors; {s['baseline']['requested_steps']} scheduled steps")
    print(f"{s['matrix_rows']} total comparisons: {s['materialized_comparisons']} integer-model, "
          f"{s['symbolic_comparisons']} exact symbolic model")
    print(f"integer peak {s['baseline']['peak_integer_width_observed']} bits; "
          f"max request {s['baseline']['max_steps']} steps")
    print(json.dumps(s['arms'],sort_keys=True))
    print('replay byte comparisons PASS' if args.replay else 'wrote deterministic evidence')


if __name__=='__main__':
    main()
