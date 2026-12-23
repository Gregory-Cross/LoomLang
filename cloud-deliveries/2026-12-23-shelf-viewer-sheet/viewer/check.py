# usage: python3 -I check.py SHOWN.json DIR...   truth is recomputed from the raw bytes; prints one row per record; exit 1 on a FALSE row
import json,sys,pathlib,re
shown=json.load(open(sys.argv[1]));files={p.name:p for d in sys.argv[2:] for p in pathlib.Path(d).glob('*.jsonl')}
class Bad(Exception):pass
def pairs(p):
    if len({k for k,_ in p})<len(p):raise Bad('dup')
    return dict(p)
def depth(v):
    n=0;q=[v]
    while q:
        q=[y for x in q for y in(x.values() if isinstance(x,dict) else x) if isinstance(y,(dict,list))];n+=1
    return n
def truth(b):
    """records the page may show: longest prefix of good lines; None = file must be refused"""
    if len(b)>64*1024*1024:return None
    try:t=b.decode('utf-8')
    except UnicodeDecodeError:return None
    t=t[1:] if t[:1]=='\ufeff' else t;rs=[]
    for l in t.split('\n')[:100001] if t else []:
        if len(rs)==100000 or (l=='' and t.endswith('\n') and len(rs)==t.count('\n')):break
        try:
            r=json.loads(l,object_pairs_hook=pairs)
            json.dumps(r,ensure_ascii=False).encode('utf-8')
            if not isinstance(r,dict) or depth(r)>256:raise Bad
        except(ValueError,Bad,RecursionError):break
        rs.append(r)
    return rs
def J(s):
    if s=='not recorded':return None
    try:return json.loads(s)
    except ValueError:return ('unparsed',s[:60])
def d(x):return dict(map(tuple,x)) if x else {}
def named(rs):
    o={}
    for r in rs:
        fs=r.get('fragments')
        for f in fs if isinstance(fs,list) else []:
            if not isinstance(f,dict) or f.get('phase')!='Commit':continue
            p=f.get('publication')
            if not isinstance(p,dict):continue
            if 'reference' in p and {'slots','natural','header'}&set(p):o[json.dumps(p['reference'],sort_keys=True)]=p
            for b in p.get('bindings') if isinstance(p.get('bindings'),list) else []:
                if isinstance(b,dict):o['binding '+json.dumps(b.get('binder'))+' @ '+json.dumps(p.get('activation'))]=b.get('reference')
    return o
bad=0;stat={}
for n in sorted(shown):
    s=shown[n];T=truth(files[n].read_bytes());F=[];M=[]
    act=[e for e in s['events'] if not e.startswith('harness')];F+=['EVENT '+e[:90] for e in s['events']]
    if 'end' not in s:F.append('no state read')
    else:
        a,e,k=s['first'],s['end'],s['back']
        if e['pwn']:F.append('code ran')
        if a['els']!=2 or e['els']!=2:F.append('markup made')
        if a['marker']or e['marker']:F.append('OLD RECORD STILL SHOWN')
        if a['controls'] or e['controls']:F.append('raw invisible/bidi character shown')
        W=' | '.join(w for w in a['warnings'] if not w.startswith('No framing'))
        if T is not None and T:
            if a['position']!=f'Record 1 of {len(T)}' or e['position']!=f'Record {len(T)} of {len(T)}':F.append(f"count {e['position']!r} truth {len(T)}")
            o=d(e['outcome']);pe=[r for r in T if r.get('kind')=='private-event'];pp=[r for r in T if r.get('kind')=='public-projection']
            for key,t in ([('Last private event — cumulative debit [W,C]',pe[-1].get('committed_pair')),('Last recorded settled [W,C]',pe[-1].get('settled'))] if pe else [])+([('Recorded public projection',pp[-1].get('projection'))] if pp else []):
                got=[J(v) for q,v in o.items() if q.startswith(key)]
                if got!=[t]:F.append(f'{key[:28]}: shown {str(got)[:60]} truth {str(t)[:60]}')
            if 'Last private event — cumulative debit [W,C]' in o and not pe:F.append('debit of nothing')
            rep=[r for r in T if r.get('kind')=='pre-entry']
            if rep and json.dumps(rep[0]['report'].get('detail')) not in e['outcomeText']:M.append('refusal not under Outcome: '+e['outcomeText'][:60])
            tb=e['table'];want=[]
            for i in range(max(0,len(T)-7),len(T)):
                x=T[i].get('settled');x=x if isinstance(x,list) else T[i].get('available');x=x if isinstance(x,list) else []
                want.append([str(i+1)]+[json.dumps(x[j]) if len(x)>j else 'not recorded' for j in(0,1)])
            if [r[:3] for r in tb]!=want:
                diff=next((q for q in zip(tb,want) if q[0][:3]!=q[1]),None);M.append(f'table shown {diff[0]} recorded {diff[1]}' if diff else 'table length')
            nv=named(T);sv={}
            for key,v in e['values']:
                h,_,tag=key.rpartition(' · ')
                if tag=='Binding':h=re.sub(r' @ activation ',' @ ',h);sv[h]=J(v)
                else:sv[json.dumps(J(h),sort_keys=True)]=J(v)
            if len(nv)<=200 and sv!=nv:F.append(f'named values shown {len(sv)} truth {len(nv)}')
            if any(len(json.dumps(t))<200000 and J(x['raw'])!=t for x,t in((a,T[0]),(e,T[-1]))):F.append('raw record differs')
            if {q:v for q,v in k.items()}!={q:v for q,v in a.items()}:F.append('back to record 1 differs from first view')
        elif T==[]:
            if a['position']!='No readable records' or a['outcomeText'] or a['steps']:F.append('something shown for no records')
        elif a['steps'] and not a['marker']:F.append('refused file shown')
        fin=''
        if T:
            fin=f"{len(T)}; debit {pe[-1].get('committed_pair') if pe else '-'}; left {pe[-1].get('settled') if pe else '-'}"
    v='FALSE' if F else 'NIT' if M else 'ok';stat[v]=stat.get(v,0)+1;bad+=bool(F)
    print(f"{n[:46]:46}|{v:5}|{(str(fin) if 'end' in s else '')[:60]}|{'; '.join(F+M)[:170]}|{(W if 'end' in s else '')[:110] or 'NO WARNING'}")
print(stat);sys.exit(bool(bad))
