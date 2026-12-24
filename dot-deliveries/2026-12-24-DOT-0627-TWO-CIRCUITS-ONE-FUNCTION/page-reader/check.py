"""Independent scalar truth-table control; no author code."""
import json, pathlib, hashlib
D=pathlib.Path(__file__).parent
p=D/'FORECAST.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()==(D/'FORECAST.sha256').read_text().split()[0]
def circuit(n,gates):
    rows=[]
    for assignment in range(1<<n):
        values=[bool((assignment//(2**i))%2) for i in range(n)]
        for op,a,b in gates:
            assert 0<=a<len(values) and 0<=b<len(values)
            x,y=values[a],values[b]
            if op==0: result=x and y
            elif op==1: result=x or y
            elif op==2: result=x!=y
            elif op==3:
                assert a==b
                result=not x
            else: raise AssertionError(op)
            values.append(result)
        rows.append(values)
    masks=[sum(int(bit)*2**j for j,bit in enumerate(column)) for column in zip(*rows)]
    width=lambda x:max(1,x.bit_length())
    full=2**(2**n)-1
    W=C=0
    invoice=[]
    for i,(op,a,b) in enumerate(gates,n):
        aw=width(masks[a]); bw=width(full if op==3 else masks[b]); pw=width(2*(aw+bw+2))
        w=aw+bw+2*(min(aw,bw) if op==0 else max(aw,bw))+4*pw+1
        c=width(masks[i])
        W+=w; C+=c
        invoice.append([w,c])
    return [int(r[-1]) for r in rows], masks[-1], [W,C],invoice
result={}
for label,forecast in json.loads(p.read_text()).items():
    n,A,B=forecast['question']
    ta,ma,pa,ia=circuit(n,A); tb,mb,pb,ib=circuit(n,B)
    diff=[i for i,(a,b) in enumerate(zip(ta,tb)) if a!=b]
    ans=f'circuit.1({diff[0]})' if diff else 'circuit.0(empty)'
    assert diff==([forecast['witness']] if forecast['witness'] is not None else [])
    assert [ma,mb]==forecast['masks']
    assert [pa,pb]==forecast['bit_ops_only']
    assert ans==forecast['answer']
    result[label]=dict(truth_tables=[ta,tb],masks=[ma,mb],witnesses=diff,answer=ans,gate_quotes=[ia,ib],bit_ops_only=[pa,pb])
(D/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
