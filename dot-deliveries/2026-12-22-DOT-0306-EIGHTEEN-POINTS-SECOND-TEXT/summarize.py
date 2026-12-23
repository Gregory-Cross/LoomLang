"""Compare the native paid totals of every observed control with paper AST ledger."""
import json,pathlib,collections
p=pathlib.Path(__file__).resolve().parent
model={}
for f in sorted(p.glob('model-controls-*.jsonl')):
    for line in f.read_text().splitlines():
        r=json.loads(line);assert r[0] not in model;model[r[0]]=r
seen={};groups=collections.defaultdict(collections.Counter);fail=[]
for f in sorted((p/'native-logs').glob('*.jsonl')):
    for line in f.read_text().splitlines():
        v=json.loads(line);key=(v['id'],v['observer']);assert key not in seen,key;seen[key]=v
        if v['id']=='baseline':
            group='baseline-'+v['observer'];g=groups[group];g['attempted']+=1
            match=v.get('result')==1 and v.get('status')=='RETURN' and v.get('model_equal') is True
        else:
            m=model[v['id']];group=v['id'].split('-')[0];g=groups[group];g['attempted']+=1
            match=v.get('result')==m[1] and v.get('status')=='RETURN'
            meters=match and v.get('paid')==m[2] and v.get('paid_pair')==[m[3],m[4]]
            g['meters_equal']+=meters
            g['reached_clique_model']+=bool(m[5])
        g['answers_equal']+=match;g[v['status']]+=1
        if not match:fail.append([key,v['status'],v.get('result'),v.get('stderr')])
        elif v['id']!='baseline' and not meters:fail.append([key,'METER_MISMATCH'])
remaining=sorted(set(model)-{a for a,b in seen})
pred=collections.Counter(k.split('-')[0] for k in model)
miss=collections.Counter(k.split('-')[0] for k in remaining)
print('MODEL_CONTROLS',len(model),'NATIVE_ATTEMPTED',len(seen),'UNRUN_CONTROLS',len(remaining),'ANOMALIES',len(fail))
for k in sorted(set(pred)|set(groups)):
    print(k,'expected_controls',pred[k],'unrun',miss[k],json.dumps(dict(groups[k]),sort_keys=True))
if fail:print('anomalies',json.dumps(fail,ensure_ascii=False))
print('total streamed bytes',sum(r['bytes'] for r in seen.values() if 'bytes' in r),'native seconds sum',round(sum(r.get('seconds',0) for r in seen.values()),3))
