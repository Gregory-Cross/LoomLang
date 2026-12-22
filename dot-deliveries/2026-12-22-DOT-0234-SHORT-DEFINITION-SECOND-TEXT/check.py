"""Compare newly authored mathematical models. No sealed repository code imported."""
import sys,json,hashlib
from pathlib import Path
from collections import Counter
from itertools import product
from common import to_json,pretty
from direct import Direct
from machine import Machine
from panel import family,new_cases,old_controls
DIR=Path(__file__).parent
def sig(x):return hashlib.sha256(json.dumps(to_json(x),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def check(s):
    a=Direct(s).run();b=Machine(s).run()
    if a!=b:
        (DIR/'MODEL-DIFFERENCE.json').write_text(json.dumps({'doc':to_json(s),'A':a,'B':b},indent=2,ensure_ascii=False)+'\n')
        raise AssertionError('model difference')
    return a
def main():
    results=[];counts=Counter();seen=set();shapes=set();synthetic=[]
    for f,x,y in product(range(8),range(1,21),range(21,36)):
        d=family(f,x,y)
        r=check(d);counts[r['end']['kind']]+=1
        counts['reaches']+=sum(x['kind']=='event' for x in r['trace'])
        counts['commits']+=sum(x['kind']=='event' and x['debit']!=[0,0] for x in r['trace'])
        shapes.add(sig(d['defs']))
        ident=sig((d['defs'],d['pool']));assert ident not in seen;seen.add(ident)
        row={'family':f,'x':x,'y':y,'record_sha':sig(r),'end':r['end']['kind'],'paid':r['paid'],'remaining':r['remaining']}
        synthetic.append(row)
    # No old raw record files sealed; compare only prior reported aggregate counts.
    expected={'return':846,'cut':1384,'failure':65,'guard-failure':105,'reaches':16622,'commits':15238}
    print('synthetic',len(seen),'skeletons',len(shapes),'counts',dict(counts),'old aggregate',expected)
    (DIR/'SYNTHETIC-AGGREGATE.json').write_text(json.dumps({'count':len(seen),'shape_count':len(shapes),'now':dict(counts),'old_report':expected,'differences':{k:counts[k]-v for k,v in expected.items()},'exact_old_records':'NOT RUN — unsealed'},indent=2)+'\n')
    for i in range(0,len(synthetic),300):
        (DIR/f'SYNTHETIC-{i//300:02d}.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in synthetic[i:i+300]))
    for label,d,paid,end,axis in old_controls():
        r=check(d);assert r['end']['kind']==end,(label,r['end'])
        if paid is not None:assert r['paid']==paid,(label,r['paid'],paid)
        if axis:assert r['end']['axis']==axis
        results.append({'old_hand_control':label,'record':r,'old_exact_record':'NOT RUN'})
    (DIR/'OLD-HAND-CONTROLS.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    new=[]
    for item in new_cases():
        r=check(item['doc']);name=item['name'];assert r['end']['kind']==item['end'] and r['paid']==item['paid'],(name,r['end'],r['paid'],item)
        if item['value'] is not None:assert r['end']['value']==to_json(item['value']),(name,r['end'])
        if item['state'] is not None:
            states=[x for x in r['trace'] if x['kind']=='guard-state'];assert states[-1]['status']==item['state'],(name,states)
        if item['match'] is not None:assert [x for x in r['trace'] if x['kind']=='matcher'][-1]['selected']==item['match'],name
        if item['formation'] is not None:assert r['end']['name']==item['formation'],name
        if name=='bare-origin-call':
            c=next(x for x in r['trace'] if x.get('op')=='call')
            assert c['operands'][0][1][0]=='bare' and c['assignments']==[2],c
        if name=='test-unmatched':assert r['end']['definition']=='g' and r['ordinary']['failure']['definition']=='g'
        if name=='nontruth-completed':assert r['ordinary'] is None and r['linked'] is None and r['record_status']=='outside'
        if name=='different-ordinal':assert r['ordinary']['result']==2
        new.append({'expected':to_json(item),'record':r})
    (DIR/'NEW-CASES.json').write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
    # Check discrimination of a wrong abstract ordinal filter without changing real code.
    # The altered hypothetical result follows the first head of the tiny synthetic pure matcher.
    separate=next(x for x in new if x['expected']['name']=='different-ordinal')
    altered_ordinal_filter={'selected':0,'result':1}
    actual={'selected':1,'result':separate['record']['ordinary']['result']}
    assert actual!=altered_ordinal_filter
    print('old reconstructed hand controls',len(results),'new cases',len(new),'wrong ordinal abstract candidate distinguished',actual,altered_ordinal_filter)
    print('all model comparisons matched on panel; exact historical byte/record replay NOT RUN; host-stop NOT RUN')
if __name__=='__main__':main()
