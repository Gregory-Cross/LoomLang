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

def reads(m,data,table):
    events=collections.defaultdict(list)
    for t in sorted(table['sites'],key=lambda r:(r['start'],-r['end'])):
        i=t['id']
        events[t['start']].append((m.program_site_call(data,t),i))
        end=(f") in Intake_site.value {i} None; _loom_x)".encode() if t['form']=='condition' else b'))')
        events[t['end']].insert(0,(end,-i))
    ends={t['id']:t['end'] for t in table['sites']}
    for ev in events.values():
        ev.sort(key=lambda t:(0,0,b'') if t[1]<0 else (-1,ends[t[1]],t[0]),reverse=True)
    x,y=insert(data,range(len(data)),events)
    assert m.instrument_sites(data,table,'program')==x
    return x,y

def project(m,data,name,guards,probe,table):
    raw=data
    origin=list(range(len(data)))
    if probe:
        data,origin=reads(m,data,table)
    if probe and guards:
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
    elif not probe and name in m.READ_REGIONS:
        pat=rb'\(\* probe only \*\).*?\(\* end probe only \*\)'
        for match in reversed(list(re.finditer(pat,data,re.S))):
            a,b=match.span()
            del origin[a:b]
            data=data[:a]+data[b:]
        x=m.program_profile(raw,False,dict(bytes=len(raw),sha256=sha(raw)),name)
        assert len(x)==len(data)
        for found in re.finditer(rb'\(\* B15 probe \*\).*?\(\* end probe \*\)',data,re.S):
            u,v=found.span()
            origin[u:v]=[None]*(v-u)
            data=data[:u]+x[u:v]+data[v:]
        assert x==data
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
    return m,json.loads((root/'src/guard-sites.json').read_bytes())

def candidates(root,typed,tsvs,name):
    m,guards=load(root)
    assert name=='program.ml'
    raw=(root/'src'/name).read_bytes()
    plan={}
    for pr,tsv in tsvs.items():
        x,y=project(m,raw,name,guards['modules'].get(name),pr=='probe',json.loads((root/'src/program-sites.json').read_bytes()))
        assert x==(typed/pr/name).read_bytes()
        def span(a,b):
            ii=[i for i in y[a:b] if type(i)==int]
            if not ii:
                raise ValueError(('generated operand',a,b))
            return ii[0],ii[-1]+1
        inventory=[r for r in rows(tsv) if r['file']==name]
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
            if r['file']!=name or not flagged(r):
                continue
            a,b=span(r['start'],r['end'])
            if not 975<=raw[:a].count(b'\n')<2455:continue
            args=[span(u,v) for u,v,_ in r['effects']]
            k=r['kind']
            if k=='cons' and (r['ghost'] or raw[a:b].lstrip(b' (').startswith(b'[')):
                cells=groups[r['start']]
                a,b=span(cells[0]['start'],cells[0]['end'])
                assert raw[a:b].lstrip(b' (').startswith(b'[')
                mask=31 if any(t[2]&4 for t in cells[0]['operands']) else 15
                args=[span(u,v) for cell in cells for u,v,h in cell['operands'][:1] if h&mask]
                assert len(args)>=2
            item=plan.setdefault((a,b,k),dict(start=a,end=b,kind=k,profiles={},args=[]))
            item['profiles'].setdefault(pr,[]).append([r['start'],r['line'],r['column']])
            item['args']=sorted(set(item['args']+args))
    return sorted(plan.values(),key=lambda r:(r['start'],-r['end']))

def render(raw,plans,trace=False,reverse=False):
    if not plans:
        return raw,list(range(len(raw))),[]
    assert b'_loom_ord4_' not in raw and len(plans)<10000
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
        assert p['kind'] in ('apply','constructor','cons','tuple','match-tuple','record','let-and')
        start=len(buf)
        indent=b' '*min(60,a-raw.rfind(b'\n',0,a)-1)
        buf.extend(b'(')
        args=list(enumerate(p['args']))
        names=[f'_loom_ord4_{a}_{i}'.encode() for i,_ in args]
        assert all(a<=u<v<=b for i,(u,v) in args)
        assert all(p['args'][i-1][1]<=u for i,(u,v) in args if i)
        assert all(raw[u:v].count(b'(* probe only *)')==raw[u:v].count(b'(* end probe only *)') for _,(u,v) in args)
        def boundary(i,side):
            if trace and p.get('observe',True):
                label=f"ORDER {a} {i} {side} {p['handler']} {p['key']}"
                key={'definition':'String.escaped d.name',
                     'site':'String.escaped d.name ^ "/" ^ String.escaped occurrence',
                     'ref':'String.escaped r',
                     'child':'String.escaped payload',
                     'callee':'String.escaped target ^ "/" ^ String.escaped body',
                     'test':'String.escaped site ^ "/" ^ string_of_int n',
                     'declaration':'String.escaped choice ^ "/" ^ string_of_int position',
                     'walk':'String.escaped r ^ "/" ^ string_of_int !steps',
                     'pattern':'String.escaped x',
                     'selection':'(let def,occ,v = s.selection in String.escaped def ^ "/" ^ String.escaped occ ^ "/" ^ Nat.to_decimal v)',
                     'operand':'String.escaped d.name ^ "/" ^ String.escaped member'}.get(p['key'],'"-"')
                # String.escaped renders newlines but leaves spaces. Only the final field is variable.
                buf.extend(f'let () = prerr_endline ("{label} " ^ ({key})) in '.encode())
        for i,(u,v) in (reversed(args) if reverse and p['kind'] not in ('match-tuple','let-and') else args):
            boundary(i,'open')
            buf.extend(b'let '+names[i]+b' = (')
            visit(u,v,p)
            buf.extend(b') in\n'+indent+b' ')
            boundary(i,'close')
        core=len(buf)
        cursor=a; uses=[]
        for i,(u,v) in args:
            visit(cursor,u,p)
            uses.append((len(buf),len(buf)+len(names[i])+2))
            buf.extend(b'('+names[i]+b')')
            cursor=v
        visit(cursor,b,p)
        buf.extend(b')')
        ranges.append(dict(start=a,end=b,new_start=start,new_end=len(buf),body=core,uses=uses))
    visit(0,len(raw))
    assert len(ranges)==len(plans) and len(set(offsets))==len(raw) and None not in offsets
    assert bytes(buf[k] for k in offsets)==raw
    return bytes(buf),offsets,ranges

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

def select(root,typed,tsvs):
    raw=(root/'src/program.ml').read_bytes()
    positions=candidates(root,typed,tsvs,'program.ml')
    assert len(positions)==112
    for p in positions:
        a=p['start'];n=raw[:a].count(b'\n')+1
        p['line']=n
        if n in (1504,2444):
            a=p['start']=raw.rindex(b'(* probe only *)',0,a)
        assert raw[a:p['end']].count(b'(* probe only *)')==raw[a:p['end']].count(b'(* end probe only *)')
        if n in (1286,1290,2425) and p['kind']=='apply':
            op,cl=b'(* probe only *)',b'(* end probe only *)'
            u,v=p['args'][0]
            assert raw[u-len(op):u]==op and raw[v:v+len(cl)]==cl
            if n==2425:
                x,y=p['args'].pop(1)
                assert u<x<y<v
            p['args'][0]=u-len(op),v+len(cl)
        p['handler']='main.Malformed'
        if n==986:p['handler']='lookup.rethrow-or-remap'
        if n==1325:p['handler']='entry.remap-or-selection.none'
        if n in (1014,1016,1030,1031):p['handler']='shared.nonthrowing-inputs'
        p['key']='none'
        for key,lines in {
            'definition':(986,1090,1091,1211,1212,1214,1217,1240,1250,1252,1254,1261,1274,1283,1286,1290,1295,1304,1325,1428,1453,1615,1621,1854,1856,1984,1999,2024,2086,2144,2145,2322,2326,2333,2337,2415,2424,2425),
            'site':(1014,1016,2348),
            'ref':(1175,1178,1194,1517,1894,1952,1957,2270,2291),
            'child':(1180,1525,2300),
            'callee':(1599,),
            'test':(1106,1107),
            'declaration':(1932,1935,1936),
            'walk':(1950,),
            'pattern':(2101,),
            'selection':(2161,),
            'operand':(2361,)
        }.items():
            if n in lines:p['key']=key
        p['scalar']=n in (986,1090,1107,1245,1325,1496,1503,1522,1776,1777,1935,1950,2040,2299,2322,2424) and raw[a:p['end']].find(b'Nat.equal')<0 and p['kind']=='apply' and not raw[a:p['end']].startswith(b'fail')
    assert sum(p['scalar'] for p in positions)==16
    retained=[p for p in positions if p['line'] in (1180,2361)]
    assert len(retained)==2
    return [p for p in positions if p not in retained],retained

def translate_all(requests,offsets,changes):
    # A request owns every emitted binding nested in it. No outside byte can intrude.
    inv=[False]*(max(offsets)+1)
    for k in offsets: inv[k]=True
    prefix=[0]
    for v in inv:prefix.append(prefix[-1]+int(v))
    out=[]
    for a,b in requests:
        l=min(offsets[a:b]);h=max(offsets[a:b])+1
        for r in changes:
            u,v=r['start'],r['end']
            if a<=u<v<=b:
                l=min(l,r['new_start']);h=max(h,r['new_end'])
            elif a<u<b<v or u<a<v<b:raise ValueError(('crossing',a,b,u,v))
        assert prefix[min(len(inv),h)]-prefix[l]==b-a,(a,b,l,h)
        out.append((l,h))
    return out

def transform(root,plans,trace=False):
    import copy
    m,g=load(root)
    raw=(root/'src/program.ml').read_bytes()
    t=json.loads((root/'src/program-sites.json').read_bytes())
    data,offs,changes=render(raw,plans,trace)
    old,y=reads(m,raw,t)
    nt=copy.deepcopy(t);nt['source_sha256']=sha(data)
    spans=translate_all([(r['start'],r['end']) for r in t['sites']],offs,changes)
    for r,(l,h) in zip(nt['sites'],spans,strict=True):r.update(start=l,end=h)
    new,z=reads(m,data,nt)
    where={v:i for i,v in enumerate(z)}
    assert len(where)==len(z)
    route=[where[offs[i] if type(i)==int else i] for i in y]
    assert bytes(new[i] for i in route)==old
    guard=g['modules']['program.ml']
    assert sha(old)==guard['source_sha256']
    guard['source_sha256']=sha(new)
    # When the two scalar observations were bound first, guard the residual
    # comparison on the fresh locals. The observation sites follow their RHSs.
    inverse={v:i for i,v in enumerate(z) if type(v)==int}
    scalar={r['start']:r for r in changes if any(p['start']==r['start'] and p['scalar'] for p in plans)}
    spans=[]
    for r in guard['sites']:
        a,b,c,d=r['range']
        first=next(i for i in y[a:d] if type(i)==int)
        if first in scalar:
            ch=scalar.pop(first)
            u,v=ch['uses']
            spans.append((inverse[u[0]],inverse[v[1]-1]+1))
        else:
            lo=min(route[a:d]);hi=max(route[a:d])+1
            assert hi-lo==d-a
            spans.append((lo,hi))
    assert not scalar
    for r,(l,h) in zip(guard['sites'],spans,strict=True):
        a,b,c,d=r['range']
        assert route[b:c]==list(range(route[b],route[b]+c-b))
        r['range']=[l,route[b],route[c-1]+1,h]
    files={'src/program.ml':data,'src/program-sites.json':encode(nt),'src/guard-sites.json':encode(g)}
    txt=rep((root/'run.py').read_bytes(),f'{sha(raw)} {len(raw)} program.ml',f'{sha(data)} {len(data)} program.ml')
    for old,new in [(m.SITE_TABLES['program'],encode(nt)),(m.GUARD_SITES,encode(g))]:
        txt=rep(txt,old,pin(new))
    for probe,locks in [(False,m.REGULAR_SOURCES),(True,m.PROBE_SOURCES)]:
        staged=project(m,data,'program.ml',guard,probe,nt)[0]
        txt=rep(txt,locks['program.ml'],pin(staged))
    files['run.py']=txt
    return files,dict(plans=plans,ranges=changes,origin=compress(offs),instrumented=compress(route))


def verify(contract,root,typed,tsvs,stage):
    if not __debug__:
        raise ValueError('Assertions required')
    edition=contract[stage]
    paths={str(p.relative_to(root).as_posix()) for p in (root/'src').iterdir() if p.is_file()}
    if paths!={k for k in edition['sources'] if k.startswith('src/')}:
        raise ValueError('source set drift')
    for path,digest in edition['sources'].items():
        if sha((root/path).read_bytes())!=digest:
            raise ValueError(('unreviewed source',path))
    for pr in ('regular','probe'):
        if {p.name for p in (typed/pr).iterdir() if p.suffix in ('.ml','.mli')}!=set(edition['staged'][pr]):
            raise ValueError('staged set drift')
        for name,digest in edition['staged'][pr].items():
            if sha((typed/pr/name).read_bytes())!=digest:
                raise ValueError(('staged mismatch',pr,name))
        actual=[r for r in rows(tsvs[pr]) if flagged(r)]
        expected=edition['flags'][pr]
        if json.loads(encode(actual))!=expected:
            raise ValueError(('unreviewed positions',pr,len(actual),len(expected)))
        if sha(tsvs[pr].read_bytes())!=edition['tsv'][pr]:
            raise ValueError(('inventory drift',pr))

def main():
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['rewrite','check'])
    ap.add_argument('root',type=Path)
    ap.add_argument('typed',type=Path)
    ap.add_argument('scans',type=Path)
    ap.add_argument('output',nargs='?',type=Path)
    a=ap.parse_args()
    home=Path(__file__).parent
    contract=json.loads((home/'edition4.json').read_bytes())
    for k,v in contract['tools'].items():
        if sha((home/k).read_bytes())!=v:
            raise ValueError(('tool drift',k))
    scans={p:a.scans/(p+'.tsv') for p in ('regular','probe')}
    verify(contract,a.root,a.typed,scans,a.mode)
    if a.mode=='check':
        print('Exact edition inventory, no additional flagged positions')
        return
    if a.output is None:
        ap.error('rewrite requires a fresh output directory')
    plans,retained=select(a.root,a.typed,scans)
    files,ledger=transform(a.root,plans)
    ledger["retained"]=retained
    for old,new in contract['pins']:
        files['run.py']=rep(files['run.py'],old,new)
    if {k:sha(v) for k,v in files.items()}!=contract['result']:
        raise ValueError('result drift')
    a.output.mkdir()
    for k,v in files.items():
        save(a.output/k,v)
    save(a.output/'offsets.json',encode(ledger))

if __name__=='__main__':
    main()
