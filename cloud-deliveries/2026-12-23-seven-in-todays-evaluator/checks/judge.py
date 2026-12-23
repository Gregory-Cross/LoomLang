"""judge.py EVALUATOR MODEL_DIR STARTS [PART PARTS] : runs each start (one document in a line) for both observers. Every event of the ten
binary operations goes to the blind model (price, S, D, ranges, holds, balances, Python's result). Names are followed through the run:
the k-th value formed must be ["formed",k], in the record, at a stop and in the operands of later events. Counts endings and events by kind."""
import json,subprocess,sys,collections
ev,md,starts=sys.argv[1:4]; part,parts=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>4 else (0,1)
sys.path.insert(0,md); sys.dont_write_bytecode=True; sys.set_int_max_str_digits(0); import model
OPS={'add','sub','compare','mul','divmod','shl','shr','and','or','xor'}
FORMING=OPS|{'length','tuple','case'}   # a get, a read and a call hand on a value that has its name already
T=lambda r:json.dumps(r,separators=(',',':'),ensure_ascii=False)
def pool_value(p):
    if isinstance(p,int): return p
    if p[0]=='natural': return int(p[2][::-1],2)
    return 'tuple' if p[0]=='tuple' else 'case'
def formed(pub):
    """the references that a Stage publication forms, in the order of the counter"""
    out=[]
    for s in pub.get('natural_stages',[]): out.append((s['reference'],int(s['binary_digits'],2)))
    r=pub.get('reference')
    if r and r[0]=='formed':
        if 'binary_digits' in pub: v=int(pub['binary_digits'],2)
        elif 'arity' in pub: v=pub['arity']
        else: v=pub.get('header',{}).get('kind','tuple')
        out.append((r,v))
    return out
events=collections.Counter(); ends=collections.Counter(); bad=0; shown=0; n=0; names=0; divs=0
for ln,line in enumerate(open(starts,encoding='utf-8')):
    if ln%parts!=part or not line.strip(): continue
    line=line.rstrip('\n'); s=json.loads(line); raw=line.encode()
    sch=s['context']['schedule']; sel=tuple(sch['selection']) if isinstance(sch,dict) else None
    recs=[]
    for o in('ordinary','linked-exact'):
        try: p=subprocess.run([ev,s['batch']+'/'+s['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
        except subprocess.TimeoutExpired: ends['timeout']+=1; continue
        n+=1
        if p.returncode: ends['exit %d %s'%(p.returncode,p.stderr.decode()[:60] if p.returncode!=2 else '')]+=1; continue
        recs.append((o,p.stdout))
    for o,out in recs:
        val={T(k):pool_value(v) for k,v in s['pool'].items()}; val[T(['canonical','natural-zero'])]=0
        val[T(['builtin','none'])]='case'; val[T(['builtin','empty-tuple'])]='tuple'; count=0; problems=[]
        for l in out.decode().split('\n'):
            if not l: continue
            d=json.loads(l)
            if 'interned' in l or 'alias_of_staged_child' in l or 'digit_reads' in l: problems.append('abolished member')
            if d.get('kind')!='private-event':
                pr=d.get('projection')
                if pr is not None: ends[o+' '+(T(pr['stop']) if 'stop' in pr else 'result')]+=1
                continue
            stage=next((f for f in d['fragments'] if f['phase']=='Stage'),None); committed='commit' in d['terminal']; first=count+1
            if stage is not None:
                got=formed(stage) if d['event'] in FORMING else []
                if d['event'] not in FORMING and T(stage.get('reference')) not in val and stage.get('reference'): problems.append('a new name from '+d['event'])
                if d['event']=='divmod' and len(got)==3:
                    divs+=1
                    if [x['role'] for x in stage['natural_stages']]!=['quotient','remainder'] or stage['slots']!=[got[0][0],got[1][0]]: problems.append('order of parts')
                for r,v in got:
                    count+=1; names+=1; val[T(r)]=v
                    if r!=['formed',count]: problems.append(f'name {r}, not {count}')
                if not committed: problems.append('Stage without Commit')
            if d['event'] not in OPS: continue
            here=sel==(d['definition'],d['occurrence'],d['visit'])
            after=sch['after'] if here else None
            q=next((f for f in d['fragments'] if f['phase']=='Quote'),None)
            if q is None:
                ops=[val.get(T(x['reference'])) for x in d['source']['operands']]
                events[d['event']+' before-quote']+=1
            else:
                ops=[val.get(T(h['reference'])) if h['kind']=='natural' else h['kind'] for h in q['operand_headers']]
                events[d['event']+' '+d['phase']+(' stop' if 'stop' in d['terminal'] else '')]+=1
            if None in ops: problems.append('operand without a known value'); continue
            W,C=d['balances_before']
            try: problems+=[f"{d['event']} {ops if max(len(str(x)) for x in ops)<40 else 'long'} W={W} C={C} {after}: {x}" for x in model.check_event(d,ops,W,C,after,first_formed=first)[:3]]
            except Exception as e: problems.append(f"{d['event']} model error {type(e).__name__} {e}"[:200])
        if problems:
            bad+=1
            if shown<8: shown+=1; print('DIFF',s['start'],o,*[str(x)[:400] for x in problems[:3]],sep='\n   ')
print(json.dumps({'file':starts.split('/')[-1],'part':part,'runs':n,'runs with a difference':bad,'names followed':names,'divisions that form three':divs,'ends':ends,'events':events},ensure_ascii=False))
