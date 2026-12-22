"""Compare two logical records; hand-specified desk schedules and prices, not native captures."""
import pathlib,json,csv,itertools,collections,hashlib
import evaluator
import evaluator_corrected
here=pathlib.Path(__file__).resolve().parent
inputs=here.parent/'inputs/compiler/m2/editions/E3'
NONE=['c','option',0,['t',[]]]
def name(s):
    k,x=s.split(':')
    return [k,int(x) if k=='formed' else x]
def pool_name(d,k):
    return ['canonical','natural-zero'] if d['pool'][k]==0 else ['pool',k]
def expectation(d,row):
    """Assemble the chronological record from the handwritten ledger's schedule.
    No evaluation of child trees, no price calculation, no invocation of evaluator."""
    k=[d['grant']['W'],d['grant']['C']];initial=k[:]
    steps=['entry']+([] if row['path']=='-' else row['path'].split(','))
    req=[int(row['root_w']),int(row['root_c'])]
    result=row['result'];ref=None if row['result_name']=='-' else name(row['result_name'])
    result_value=int(result) if result.isdecimal() else NONE if result=='option.0(⟨⟩)' else ['t',[0]] if result=='⟨0⟩' else ['t',[['t',[]]]] if result=='⟨⟨⟩⟩' else None
    trace=[];visits=collections.Counter();earlier=[];sample=None;spent=[0,0];paid=0
    param=pool_name(d,d['admissions']['h0'])
    def finish(record):
        nonlocal paid,spent,k,sample
        short=record['deficits'][0]>0 or record['deficits'][1]>0
        if short:
            record['stop']={'kind':'cut','locus':record['locus'],'prefix':paid,'committed_pair':spent[:],'outstanding_at_stop':[0,0],'axis':'work' if record['deficits'][0] else 'construction'}
        else:
            paid+=1;q=record['requested']
            k=[k[0]-q[0],k[1]-q[1]];spent=[initial[0]-k[0],initial[1]-k[1]]
            record.update(ordinal=paid,debit=q,post=k[:],cumulative=spent[:])
            if tuple(record['locus'][:3])==tuple(d['selection']):sample=[q,k[:]]
        trace.append(record)
    for step in steps:
        dest='f' if step=='f.y' else 'd';o='y' if dest=='f' else step
        act=2 if dest=='f' else 1
        visits[(dest,o)]+=1
        site=[dest,o,visits[(dest,o)],act]
        n=['entry'] if step=='entry' else d['program']['definitions'][dest]['sites'][o]
        op=n[0];source=None;operands=[];pending=[];q=req[:] if step=='n0' else [1,0]
        if step=='entry':
            operands=[[param,None]];effect=[['d.p',param]]
        elif step in ('n1','n2'):
            source=n[1];effect=pool_name(d,source)
            # Written child positions of every frozen admitted multi-child root.
            pending=[{'definition':'d','occurrence':'n0','activation':1,'completed':earlier[:],'position':len(earlier)}]
        elif step=='f.y':
            source='f.p';effect=earlier[0][0]
            pending=[{'definition':'d','occurrence':'n0','activation':1,'call_origin':paid,'callee':2}]
        elif op=='local':
            source=n[1];effect=param
        elif op=='literal':
            source=n[1];effect=pool_name(d,source)
        else:
            operands=earlier[:]
            effect=ref
            if op=='prim':
                op=n[1] if row['formation']!='-' else n[1]+'.wrong-kind'
            elif op=='length' and row['formation']=='-':op='length.wrong-kind'
            elif op=='call':
                source='f';effect=[['f.'+p,x[0]] for p,x in zip(d['program']['definitions']['f']['parameters'],earlier)]
        pair=op in ('length','tuple');sizing=op in ('add','sub')
        deficits=[max(0,q[0]-k[0]),max(0,q[1]-k[1])]
        cut=any(deficits);fragments=['Quote','PairCheck' if pair else 'WorkCheck'];holds=[]
        accesses=['headers'] if op=='get' else []
        if sizing:
            assert not cut # supplied frozen gap starts only; no unfunded natural op in this table.
            fragments+=['WorkHold','Size','ConstructionCheck'];holds.append([q[0],0]);accesses=['ordered operand headers','ordered read-only size','ordered emission']
        if not cut:
            fragments+=['FullHold','Stage','Commit'];holds.append(q)
            if op=='get' and row['get_access']!='-':accesses.extend(row['get_access'].split(','))
        rec={'kind':'event','operation':op,'locus':site,'operands':operands,'source':source,
             'pre':k[:],'post':k[:],'requested':q,'deficits':deficits,'fragments':fragments,
             'holds':holds,'releases':[],'debit':[0,0],'cumulative':spent[:],'pending':pending,
             'access_obligations':accesses}
        if op=='call':rec['assignments']=list(map(int,row['assigned_origins'].split(',')))
        if sizing:rec['measured_width']=q[1]
        if not cut:
            if step=='n0' and row['formation']!='-':rec.update(interned=row['formation']=='hit',result_name=ref,result=result_value)
            else:rec['effect']=effect
        finish(rec)
        if cut:break
        if step in ('n1','n2'):earlier.append([effect,paid])
    if result=='WORK-CUT':
        end=trace[-1]['stop'];ordinary={'stop':{'axis':'work'}}
    else:
        origin=next(x['ordinal'] for x in trace if x['locus'][1]=='n0')
        end={'kind':'returned','value':result_value,'name':ref,'origin':origin}
        ordinary={'result':int(result) if result.isdecimal() else result}
    ordinary.update(public_actions=[],later_readable_state={})
    sample=sample or [[0,0],k[:]]
    return {'trace':trace,'end':end,'paid':spent,'remaining':k,'ordinary':ordinary,'linked-exact':{**ordinary,'selected_debit':sample[0],'available':sample[1]}}
def differences(a,b,path=''):
    if type(a)!=type(b):yield path,a,b
    elif isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:yield path+'/'+k,a.get(k,'<missing>'),b.get(k,'<missing>')
            else:yield from differences(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        if len(a)!=len(b):yield path+'/length',len(a),len(b)
        for i,(x,y) in enumerate(zip(a,b)):yield from differences(x,y,path+'/'+str(i))
    elif a!=b:yield path,a,b
def run(corrected=False):
    desk={r['start']:r for r in csv.DictReader((here/'DESK-LEDGER.tsv').open(),delimiter='\t')}
    inventory=[];results=[];diffs=[];events=0
    for p in sorted(inputs.glob('*/*.json')):
        d=json.loads(p.read_text());forms=sorted({n[0]+(':'+n[1] if n[0]=='prim' else '') for f in d['program']['definitions'].values() for n in f['sites'].values()})
        if any('rules'in f for f in d['program']['definitions'].values()):forms.append('ruled')
        extra=sorted(set(forms)&{'case','case_of','prim:compare','ruled'})
        if extra:
            assert p.stem not in desk
            inventory.append({'file':str(p.relative_to(inputs)),'forms':forms,'status':'OUTSIDE','reason':extra})
            continue
        want=expectation(d,desk[p.stem]);got=(evaluator_corrected if corrected else evaluator).evaluate(d);events+=len(got['trace'])
        delta=list(differences(want,got));status='AGREE' if not delta else 'DIFFER'
        inventory.append({'file':str(p.relative_to(inputs)),'forms':forms,'status':status})
        results.append({'file':p.name,'desk':want,'copy':got,'differences':delta})
        diffs.extend([p.name,*z] for z in delta)
    counts=collections.Counter(x['status'] for x in inventory)
    print('inventory',len(inventory),'desk',len(desk),'status',dict(counts),'events',events,'logical_field_differences',len(diffs))
    for d in diffs:print('DIFFER',d)
    (here/('inventory.json' if corrected else 'inventory-frozen.json')).write_text(json.dumps(inventory,indent=2,ensure_ascii=False)+'\n')
    def digest(r):return hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    rows=[{'file':x['file'],'copy':x['copy'],'desk_sha256':digest(x['desk']),'copy_sha256':digest(x['copy']),'differences':x['differences']} for x in results]
    suffix='' if corrected else '-frozen'
    (here/('logical-comparison'+suffix+'.json')).write_text('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in rows)+'\n]\n')
    return counts,diffs
if __name__=='__main__':
    import sys
    run('--corrected' in sys.argv)
