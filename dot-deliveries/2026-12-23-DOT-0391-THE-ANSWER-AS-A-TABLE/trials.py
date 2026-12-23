"""Frozen deterministic trials of A1, not an evaluator."""
import json,sys,random,time,resource,hashlib
from pathlib import Path
from answer import *
D=Path(sys.argv[1]);D.mkdir(exist_ok=True)
def trace(nodes,roots,path):
    j=roots[0]
    for p in path:
        r=nodes[j];j=(r[1] if r[0]=='t' else [r[3]])[p]
    return nodes[j][0]
examples=[
 ('zero',[['n','0']],[0],[]),
 ('seven',[['n','7']],[0],[]),
 ('empty',[['t',[]]],[0],[]),
 ('ordered-pair',[['n','1'],['n','2'],['t',[0,1]]],[2],[1]),
 ('shared-pair',[['n','1'],['n','2'],['t',[0,1]],['t',[2,2]]],[3],[1,0]),
 ('none',[['t',[]],['c','option','0',0]],[1],[0]),
 ('unicode-case',[['n','20'],['c','雪','2',0],['c','雪','1',1]],[2],[0,0]),
 ('mixed',[['n','3'],['t',[]],['c','c','1',0],['t',[2,0,1,2]]],[3],[3,0]),
 ('failure-arguments',[['n','1'],['n','2'],['t',[0,1]],['c','c','0',2]],[3,2,0],[0,1]),
 ('depth4',[['n','1']]+[['t',[i,i]] for i in range(4)],[4],[1,0,1,1])]
def cases():
    rows=[]
    for label,nodes,roots,path in examples:
        a=canonical(nodes,roots);b=wire(a);assert byte_bound(a)==len(b) and check(b)==a
        texts=[expand(a,i).decode() for i in range(len(roots))]
        j=part(a,0,path);assert a[2][j][0]==trace(nodes,roots,path)
        rows.append({'name':label,'memory_nodes':nodes,'roots':roots,'wire':b.decode(),'long':texts,'part_path':path,'part_row':j,'part':a[2][j],'bytes':len(b),'long_bytes':sum(len(x.encode()) for x in texts)})
    return rows
def random_tree(rng,depth):
    if depth==0 or rng.random()<.4:return ('n',str(rng.randrange(20)))
    if rng.randrange(2):return ('t',tuple(random_tree(rng,depth-1)for _ in range(rng.randrange(4))))
    return ('c',rng.choice(['a','雪','option']),str(rng.randrange(2)),random_tree(rng,depth-1))
def memory(t,share,rng):
    nodes=[];memo={}
    def visit(x):
        if share and x in memo:return memo[x]
        if x[0]=='n':v=list(x)
        elif x[0]=='t':v=['t',[visit(y) for y in x[1]]]
        else:v=['c',x[1],x[2],visit(x[3])]
        j=len(nodes);nodes.append(v);memo[x]=j;return j
    r=visit(t);perm=list(range(len(nodes)));rng.shuffle(perm);inv={j:i for i,j in enumerate(perm)}
    return [[x[0],x[1]] if x[0]=='n' else ['t',[inv[j]for j in x[1]]] if x[0]=='t' else ['c',x[1],x[2],inv[x[3]]] for x in (nodes[j]for j in perm)],[inv[r]]
def random_trials():
    rng=random.Random(39120261223);tot=0
    for i in range(1000):
        t=random_tree(rng,5);a=wire(canonical(*memory(t,True,rng)));b=wire(canonical(*memory(t,False,rng)))
        assert a==b;A=check(a);assert byte_bound(A)==len(a);tot+=len(a)
        # one separating mutation: wrap visible value in singleton tuple, changes kind/arity.
        b=wire(canonical(*memory(('t',(t,)),True,rng)));assert a!=b
    return {'equal_sharing_copy_permuted':1000,'different_singleton_wrapped':1000,'encoded_bytes':tot}
def rejects():
    a=canonical([['n','1'],['n','2'],['t',[0,1]]],[2]);b=wire(a)
    tests=[
 ('nonminimal topological order',wire(['A1',[],[['n','2'],['n','1'],['t',[1,0]]],[2]])),
 ('duplicate equal row',wire(['A1',[],[['n','1'],['n','1'],['t',[0,1]]],[2]])),
 ('orphan row',wire(['A1',[],[['n','1'],['n','2']],[0]])),
 ('self',wire(['A1',[],[['t',[0]]],[0]])),
 ('forward',wire(['A1',[],[['t',[1]],['n','1']],[0]])),
 ('dangling',wire(['A1',[],[['t',[99]]],[0]])),
 ('bool id',b.replace(b'[0,1]',b'[true,1]')),
 ('root out of range',wire(['A1',[],[['n','1']],[9]])),
 ('negative id',wire(['A1',[],[['n','1']],[-1]])),
 ('natural leading zero',wire(['A1',[],[['n','01']],[0]])),
 ('numeric not string',wire(['A1',[],[['n',1]],[0]])),
 ('unknown tag',wire(['A1',[],[['x','1']],[0]])),
 ('missing field',wire(['A1',[],[['n']],[0]])),
 ('extra field',wire(['A1',[],[['n','1','2']],[0]])),
 ('unused tag',wire(['A1',[['c','0']],[['n','1']],[0]])),
 ('duplicate tag',wire(['A1',[['c','0'],['c','0']],[['n','1'],['c',0,0],['c',1,0],['t',[1,2]]],[3]])),
 ('noncanonical tag order',wire(['A1',[['b','0'],['a','0']],[['n','1'],['c',1,0],['c',0,0],['t',[1,2]]],[3]])),
 ('invalid choice punctuation',wire(['A1',[['c.a','0']],[['n','1'],['c',0,0]],[1]])),
 ('noncanonical whitespace',b.replace(b',',b', ',1)),
 ('missing LF',b[:-1]),('extra LF',b+b'\n'),('BOM',b'\xef\xbb\xbf'+b),('bad UTF8',b'\xff'+b),
 ('escaped equivalent digits',b.replace(b'"1"',b'"\\u0031"')),
 ('wrong version',b.replace(b'A1',b'A2')),
 ]
    out=[]
    for label,buf in tests:
        try:check(buf);out.append({'name':label,'status':'ACCEPT'})
        except ValueError as exc:out.append({'name':label,'status':'REFUSE','reason':str(exc),'wire_hex':buf.hex()})
    assert all(x['status']=='REFUSE' for x in out)
    return out
def stress(label,nodes,roots):
    t=time.perf_counter();a=canonical(nodes,roots);b=wire(a);t1=time.perf_counter();assert check(b)==a and byte_bound(a)==len(b);t2=time.perf_counter();lens=sizes(a);t3=time.perf_counter()
    lengths=[lens[j] for j in a[3]];d=lengths[0]
    # Avoid rendering huge length decimal: report bits and exact length when <= 1e8.
    try:expand(a,0);cap=False
    except ValueError:cap=True
    return {'family':label,'physical_nodes':len(nodes),'edges':sum(len(child(x,len(nodes))) for x in nodes),'rows':len(a[2]),'tags':len(a[1]),'wire_bytes':len(b),'expanded_length':d if d<=100000000 else None,'expanded_length_bits':d.bit_length(),'expansion_cap':cap,'encode_s':t1-t,'check_s':t2-t1,'size_compute_s':t3-t2,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
if __name__=='__main__':
    mode=sys.argv[2]
    if mode=='examples':
        out=cases();(D/'EXAMPLES.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
        (D/'EXAMPLES.md').write_text('\n'.join(f"## {i+1}. {x['name']}\nLong ordered roots: {x['long']}\nA1 (LF implied): {x['wire'].strip()}\nFind root 0 at path {x['part_path']} (zero-based).\n" for i,x in enumerate(out))+'\n')
    elif mode=='basic':
        (D/'RANDOM.json').write_text(json.dumps(random_trials(),indent=1)+'\n');(D/'REFUSALS.json').write_text(json.dumps(rejects(),indent=1)+'\n')
    elif mode=='stress':
        n=10000
        funcs={'equal-copies':lambda:([['n','1'] for _ in range(n)]+[['t',list(range(n))]],[n]),
               'equal-shared':lambda:([['n','1'],['t',[0]*n]],[1]),
               'distinct':lambda:([['n',str(i)] for i in range(n)]+[['t',list(range(n))]],[n]),
               'depth':lambda:([['n','1']]+[['t',[i,i]] for i in range(n)],[n]),
               'wide-chain':lambda:([['n','1']]+[['t',[i]*100] for i in range(1000)],[1000])}
        label=sys.argv[3];x=stress(label,*funcs[label]());(D/(label+'.json')).write_text(json.dumps(x,indent=1)+'\n');print(x)
