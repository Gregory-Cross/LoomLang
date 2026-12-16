"""Translate typed candidate locations through both profile projections.
Run with Python -B under the Loom cap. Use a fresh output directory."""
import hashlib, json, sys, re, importlib.util, collections
from pathlib import Path

def sha(data):
    return hashlib.sha256(data).hexdigest()

def save(dst,data):
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('xb') as f:
        f.write(data if isinstance(data,bytes) else data.encode())

def encode(x):
    return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()

def rows(tsv):
    with tsv.open() as f:
        for n,line in enumerate(f):
            if n>=250000:
                raise ValueError('CAPPED tree inventory')
            record,*v=line.rstrip('\n').split('\t')
            if record!='P':
                continue
            name,a,b,l,c,k,g,*args=v
            xs=[tuple(map(int,x.split(',')[:3])) for x in args]
            w=any(x[2]&4 for x in xs)
            es=[x for x in xs if x[2]&(31 if w else 15)]
            masks=0
            for _,_,m in es:
                masks|=m
            cat=None
            if len(es)>1:
                cat=('probe-stream write' if masks&8 else 'emit with raise' if masks&2 else
                     'state write' if masks&4 else 'raise only')
            elif sum(bool(x[2]&(95 if w else 79)) for x in xs)>1:
                cat='stdlib-only false positive'
            yield dict(file=name,start=int(a),end=int(b),line=int(l),column=int(c),kind=k,
                       ghost=g=='true',operands=xs,effects=es,category=cat,unknown=bool(masks&32))

def report(tsv):
    return [r for r in rows(tsv) if r['category']]

def flagged(r):
    return r['category'] and not r['category'].startswith('stdlib')

def insert(data,origin,events):
    pieces=[]; mapping=[]; last=0
    for pos in sorted(events):
        pieces.append(data[last:pos]); mapping.extend(origin[last:pos])
        for s,tag in events[pos]:
            pieces.append(s)
            mapping.extend([None]*len(s) if tag is None else [(tag,i) for i in range(len(s))])
        last=pos
    pieces.append(data[last:]); mapping.extend(origin[last:])
    return b''.join(pieces),mapping

def reads(m,data,spec):
    events=collections.defaultdict(list)
    for r in sorted(spec['sites'],key=lambda r:(r['start'],-r['end'])):
        i=r['id']
        s=(f'(let () = site_arm {i} in (' if r['form']=='arm'
           else f'(site_value {i} {r["printer"]} (').encode()
        events[r['start']].append((s,i))
        events[r['end']].insert(0,(b'))',-i))
    ends={r['id']:r['end'] for r in spec['sites']}
    for ev in events.values():
        ev.sort(key=lambda t:(0,0,b'') if t[1]<0 else (-1,ends[t[1]],t[0]),reverse=True)
    x,y=insert(data,range(len(data)),events)
    assert m.instrument_sites(data,spec,'admission')==x
    return x,y

def project(m,data,spec,guards,probe):
    raw=data
    origin=list(range(len(data)))
    if probe:
        data,origin=reads(m,data,spec)
        events=collections.defaultdict(list)
        for r in sorted(guards['sites'],key=lambda r:(r['range'][0],-r['range'][-1])):
            a,b,c,d=r['range']
            events[a].append((f'((* guard {r["sort"]} {r["site"]} *)'.encode(),None))
            events[b].append((b'(* compare *)',None))
            events[c].append((b'(* with *)',None))
            events[d].insert(0,(b'(* end guard *))',None))
        check=m.instrument_guard_sites(data,guards)
        data,origin=insert(data,origin,events)
        assert check==data
    else:
        pat=rb'\(\* probe only \*\).*?\(\* end probe only \*\)'
        for match in reversed(list(re.finditer(pat,data,re.S))):
            a,b=match.span()
            del origin[a:b]
            data=data[:a]+data[b:]
        assert m.program_profile(raw,False,dict(bytes=len(raw),sha256=sha(raw)),'admission.ml')==data
    # Guard expansion preserves the two stripped operands. Keep their original
    # coordinates, and leave all generated punctuation unaddressable.
    chunks=[]; stack=[]; last=0
    for mark in m.guard_markers(data):
        chunks.append((data[last:mark.start()],origin[last:mark.start()]))
        if mark[2] is not None:
            stack.append((chunks,mark.start(),[]))
        else:
            x=b''.join(p for p,_ in chunks)
            y=[i for _,o in chunks for i in o]
            stack[-1][2].append((x.strip(),y[len(x)-len(x.lstrip()):len(x.rstrip())]))
            if mark[1]==b'end guard':
                chunks,a,fields=stack.pop()
                (l,lo),(op,_),(r,ro)=fields
                v=m.guard_profile(data[a:mark.end()],probe)
                needle=b'('+l+b')'+(b' ' if probe or b'Nat.compare (' in v[:16] else b' '+op+b' ')+b'('+r+b')'
                offset=v.index(needle)+1
                right=offset+len(needle)-len(r)-2
                z=[None]*len(v)
                z[offset:offset+len(l)]=lo
                z[right:right+len(r)]=ro
                chunks.append((v,z)); last=mark.end()
                continue
        chunks=[]; last=mark.end()
    chunks.append((data[last:],origin[last:]))
    x=b''.join(p for p,_ in chunks)
    y=[i for _,o in chunks for i in o]
    assert not stack and len(x)==len(y) and m.guard_profile(data,probe)==x
    assert all(raw[i]==x[j] for j,i in enumerate(y) if type(i)==int)
    return x,y

def load(root):
    spec=importlib.util.spec_from_file_location('ref_runner',root/'run.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw,sites,guards=[(root/'src'/f).read_bytes() for f in ('admission.ml','admission-sites.json','guard-sites.json')]
    return m,raw,json.loads(sites),json.loads(guards)


def candidates(root,typed,tsvs):
    m,raw,sites,guards=load(root)
    plan={}
    for pr,tsv in tsvs.items():
        x,y=project(m,raw,sites,guards['modules']['admission.ml'],pr=='probe')
        assert x==(typed/pr/'admission.ml').read_bytes()
        def span(a,b):
            ii=[i for i in y[a:b] if type(i)==int]
            if not ii:
                raise ValueError(('generated operand',a,b))
            return ii[0],ii[-1]+1
        inventory=[r for r in rows(tsv) if r['file']=='admission.ml']
        lists={(r['start'],r['end']):r for r in inventory if r['kind']=='cons'}
        groups={}
        for key,rootrow in lists.items():
            if rootrow['ghost']:
                continue
            cells=[];cell=rootrow
            while cell:
                if len(cells)>=2000: raise ValueError('CAPPED cons chain')
                cells.append(cell)
                cell=lists.get(cell['operands'][-1][:2])
                if cell and not cell['ghost']:break
            for cell in cells:
                groups[cell['start']]=cells
        for r in inventory:
            if r['file']!='admission.ml' or not flagged(r):
                continue
            a,b=span(r['start'],r['end'])
            args=[span(u,v) for u,v,_ in r['effects']]
            k=r['kind']
            if k=='cons':
                cells=groups[r['start']]
                a,b=span(cells[0]['start'],cells[0]['end'])
                assert raw[a:b].lstrip(b' (').startswith(b'[')
                mask=31 if any(t[2]&4 for t in cells[0]['operands']) else 15
                args=[span(u,v) for cell in cells for u,v,h in cell['operands'][:1] if h&mask]
                assert len(args)>=2
            item=plan.setdefault((a,b,k),dict(start=a,end=b,kind=k,profiles={},args=[]))
            item['profiles'].setdefault(pr,[]).append([r['start'],r['line'],r['column']])
            item['args']=sorted(set(item['args']+args))
    # Two competing exceptions under [target]. Refuse the entire site,
    # even when a particular input can show a pure permutation.
    keep=[]
    for p in plan.values():
        expression=raw[p['start']:p['end']]
        if p['kind']=='apply' and (expression.startswith(b'family (* probe only *)') and
             b'(List.map (expression earlier) (elements args))' in expression or
             expression==b'literal (slot_value v) (resolve earlier sort)'):
            continue
        keep.append(p)
    return sorted(keep,key=lambda r:(r['start'],-r['end']))


def render(raw,plans,trace=False,reverse=False):
    if not plans:
        return raw,list(range(len(raw))),[]
    assert b'_loom_order_' not in raw and len(plans)<10000
    buf=bytearray(); offsets=[None]*len(raw); ranges=[]
    def emit(a,b):
        assert 0<=a<=b<=len(raw)
        assert all(i is None for i in offsets[a:b])
        offsets[a:b]=range(len(buf),len(buf)+b-a)
        buf.extend(raw[a:b])
    def visit(a,b,skip=None):
        cursor=a
        for p in plans:
            u,v=p['start'],p['end']
            if p is skip or not (cursor<=u<v<=b):
                continue
            emit(cursor,u)
            change(p)
            cursor=v
        emit(cursor,b)
    def change(p):
        a,b=p['start'],p['end']
        assert p['kind'] in ('apply','cons','tuple','match-tuple','record','let-and')
        start=len(buf)
        indent=b' '*min(60,a-raw.rfind(b'\n',0,a)-1)
        buf.extend(b'(')
        args=list(enumerate(p['args']))
        names=[f'_loom_order_{a}_{i}'.encode() for i,_ in args]
        assert all(a<=u<v<=b for i,(u,v) in args)
        assert all(p['args'][i-1][1]<=u for i,(u,v) in args if i)
        assert all(raw[u:v].count(b'(* probe only *)')==raw[u:v].count(b'(* end probe only *)') for _,(u,v) in args)
        def boundary(i,side):
            if trace:
                buf.extend(f'let () = prerr_endline "ORDER {a} {i} {side}" in '.encode())
        for i,(u,v) in (reversed(args) if reverse and p['kind'] not in ('match-tuple','let-and') else args):
            boundary(i,'open')
            buf.extend(b'let '+names[i]+b' = (')
            visit(u,v,p)
            buf.extend(b') in\n'+indent+b' ')
            boundary(i,'close')
        core=len(buf)
        cursor=a
        for i,(u,v) in args:
            visit(cursor,u,p)
            buf.extend(b'('+names[i]+b')')
            cursor=v
        visit(cursor,b,p)
        buf.extend(b')')
        ranges.append(dict(start=a,end=b,new_start=start,new_end=len(buf),body=core))
    visit(0,len(raw))
    assert len(ranges)==len(plans) and len(set(offsets))==len(raw) and None not in offsets
    assert bytes(buf[k] for k in offsets)==raw
    return bytes(buf),offsets,ranges

def translate(a,b,offsets,changes):
    l=min(offsets[a:b]);h=max(offsets[a:b])+1
    for r in changes:
        u,v=r['start'],r['end']
        if a<=u<v<=b:
            l=min(l,r['new_start']);h=max(h,r['new_end'])
        elif a<u<b<v or u<a<v<b:
            raise ValueError(('crossing',a,b,u,v))
    assert not any(l<=k<h for k in offsets[:a]+offsets[b:]),(a,b,l,h)
    return l,h

def compress(xs):
    runs=[];a=0
    for b in range(1,len(xs)+1):
        if b==len(xs) or xs[b]!=xs[b-1]+1:
            runs.append([a,b,xs[a]])
            a=b
    return runs

def pin(data):
    return len(data),sha(data)

def rep(data,old,new):
    old=str(old).encode();new=str(new).encode()
    assert data.count(old)==1,old
    return data.replace(old,new)

def transform(root,plans,trace=False,reverse=False):
    import copy
    m,raw,sites,guards=load(root)
    text=(root/'run.py').read_bytes()
    new,offs,ranges=render(raw,plans,trace,reverse)
    before,origin=reads(m,raw,sites)
    new_sites=copy.deepcopy(sites)
    new_sites['source_sha256']=sha(new)
    for r in new_sites['sites']:
        r['start'],r['end']=translate(r['start'],r['end'],offs,ranges)
    after,dest=reads(m,new,new_sites)
    where={v:i for i,v in enumerate(dest)}
    assert len(where)==len(dest)
    route=[where[offs[k] if type(k)==int else k] for k in origin]
    assert bytes(after[k] for k in route)==before
    ng=copy.deepcopy(guards)
    g=ng['modules']['admission.ml']
    g['source_sha256']=sha(after)
    for row in g['sites']:
        a,b,c,d=row['range']
        lo,hi=translate(a,d,route,[])
        assert route[b:c]==list(range(route[b],route[b]+c-b))
        row['range']=[lo,route[b],route[c-1]+1,hi]
    staged=[project(m,new,new_sites,g,probe)[0] for probe in (False,True)]
    files={'src/admission.ml':new,'src/admission-sites.json':encode(new_sites),'src/guard-sites.json':encode(ng)}
    text=rep(text,f'{sha(raw)} {len(raw)} admission.ml',f'{sha(new)} {len(new)} admission.ml')
    for old,data in [(m.SITE_TABLES['admission'],encode(new_sites)),(m.GUARD_SITES,encode(ng)),
                     (m.REGULAR_SOURCES['admission.ml'],staged[0]),(m.PROBE_SOURCES['admission.ml'],staged[1])]:
        text=rep(text,old,pin(data))
    files['run.py']=text
    return files,dict(plans=plans,changes=ranges,old_to_new=compress(offs),instrumented_old_to_new=compress(route))


def main():
    import argparse
    if not __debug__:
        raise SystemExit('Assertions required')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path,help='exact reference/ocaml input')
    ap.add_argument('typed',type=Path,help='parent of regular and probe directories')
    ap.add_argument('scans',type=Path,help='contains regular.tsv and probe.tsv')
    ap.add_argument('output',type=Path,help='fresh outside directory')
    args=ap.parse_args()
    contract=json.loads(Path(__file__).with_name('edition.json').read_bytes())
    version=sha((args.root/'run.py').read_bytes())
    edition=contract[version]
    for name,digest in edition['sources'].items():
        assert sha((args.root/name).read_bytes())==digest,name
    scans={}
    for pr in ('regular','probe'):
        for name,digest in edition['staged'][pr].items():
            assert sha((args.typed/pr/name).read_bytes())==digest,name
        scans[pr]=args.scans/(pr+'.tsv')
        assert sha(scans[pr].read_bytes())==edition['tsv'][pr]
    plan=candidates(args.root,args.typed,scans)
    files,report=transform(args.root,plan)
    for old,new in edition['pins']:
        files['run.py']=rep(files['run.py'],old,new)
    assert {k:sha(v) for k,v in files.items()}==edition['result']
    args.output.mkdir()
    for name,data in files.items():
        save(args.output/name,data)
    save(args.output/'offsets.json',encode(report))

if __name__=='__main__':
    main()
