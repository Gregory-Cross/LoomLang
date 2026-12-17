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

def rows(tsv,data=None):
    import io
    raw=tsv.read_bytes() if data is None else data
    with io.TextIOWrapper(io.BytesIO(raw),encoding='utf8') as f:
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
            if a<raw.index(b'(* ---- the run '):continue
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
    assert b'_loom_ord5_' not in raw and len(plans)<10000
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
        names=[f'_loom_ord5_{a}_{i}'.encode() for i,_ in args]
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
    assert len(positions)==142
    for p in positions:
        a=p['start'];n=p['line']=raw[:a].count(b'\n')+1
        p['scalar']=False
        p['handler']='main.Malformed'
        if 3329<=n<=4685:p['handler']='run'
        if 4686<=n<=4736:p['handler']='run.result'
        if 4443<=n<=4469:p['handler']='invoke.Stopped'
        p['key']='none'
    retained=[p for p in positions if p['line']==3915]
    assert len(retained)==1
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


# The authenticated checker pins a content-addressed copy of both snapshots.
# A placeholder in its own source breaks the digest cycle. The edition template
# binds the expanded checker. No expected row is learned from a candidate.
BASELINE = '8d56fb3bcf6ab341174ebd25112ac36a3d63199f4c20cf9d739b4034db19331f'
ROWS = ['021fb596db81e6d02bf3d2586ee3981fe519f275c0ac9ca76bbcf2ebb4097d96', '17ab65da03273ed6a8064a3c07274b777d10cefaa27cd38c2b3517f3761b911f', '34d940072ccf91bac88e225022c76974340e0990b35183f7f8cbc09511d23a4b', '0334c223d708a7e411aff682c256d171cc2aee3e0e80372c5dc22ff77ce7913b', '78162813b1e47197c2f744a556d97443fb2585b35b4e3ebbdf89c5f26b2cff27', '0532b92bf10e30462c0ed9f06b57b738a1aa474a3e339a9b3dcd8a1c94e0ae13', '54ab84b6bc951e2a16d5d5a7fca02ed3927b7547c53286c46851f22ae09728ce', '102a256956b8752f6285cfbe8deaa63390fbfd00c815146ce3889b46ea7c6e6d', '51f90fabf1f638e6ca9ccd584d77df9c98cd02961b0b0ca68602809d9a3d9b28', '35f5acb37e8c57d169264fc0bf5776a456347e4376568d158aa0534b0d721f70', '0aa1eb230667d91ada2ba90a0278b46c23e51e87f6924c7bfb3f5bbd5adb65a5', '58fabff2810fa639189a02c651c745afd38683e2b86d10d5da20c387eccc9f6a', '2bc3896942f0fa80ebe36390706cee39d3f76462f8a253eab6f1d3351bac955b', 'baaa90f53f01d93ecb41c223f37926f6649a7a8fb61d58c5387d499c3d7fb7ee', '1a234aabb69c19cf4d69a8cd60f75eb4009b7128a463adbc4bd93e1756836275', '5bd07928c9e3ca00a0b2c7a4cd9669ca6bf0ba00bbfe0ebf5689b0884e8ac3d0', '3651872a409ce9adb04995adfa8ee541f4fdfe089e5e3d00c9ca5ec975cf6467', '81f5dcce05d515fe499abe2e33594f22f7442acb4109e742f60509297367385a', '91921a745a29cc2921a10c729f4bfb4af734c5307bc58e25461ccfda6e4fd3c7', 'cb00c2f952902c35b0bd237ab1b23f2e1fff419bde6e23f5bb226636ec84ca6e', '6f8f2341824edd21367e1f6e625934dc21403a3ad107002e7dca0bea190dca2a', 'e363b440673c19e6d6fd5f2ba42410907e712b12ed00b21512025a6983f6896f', 'bc9191e239d4b0225182dcf28d8e71cf7e4dff9157e766a87cbe3c85d3c9e402', '0ebe26b0d3e2a81987ef5216e0838bfbe698dcf2662928c8bbcfae52a1ea6c2d', '49416fdb0454dfab0af2c0907e846494d6fa699303b1471ef1336c3fd99fd475', '1ec8ce7e02236c1fcaec3fbea0dfb2cd42826f5872489c0b64bdce6d1a299b9b', 'f8d908b2b80e906ef97a11334a467c9b3c2699a09b8f9140ebeef410f7b74470', '3dcbd5ac64b5ec317c118ec7f89f7c7d20e044248dc62c11bb7d4d8515c2edb0', '54397b33dd0ceb073d6f603939d6779190f0a9f913fa564b3c9fa8f170173794', '61fe2a05aa928186a3219ca8bd608d0e21046a9af680431fc552a15ea91bddf0', '3bae9dfdc2934100e889c55424adaf29cd1479b033efd27e7deb3bcd640fccd9', 'b924c3a5e23bde483a000694743654d19482458950b76facacdb6ae3760758ff', '7263d19f316eee06461bcb9470176f8a97eb85bf06c2c8740ef23211f6661612', 'b1feb541a6ffe2ec1fa6ff0640a2d02915786212514385a61594fdb6c7c96f3d', 'c12880fed1c8266ed2f5b8a2ab19159fad3e3062bd008f73f51e5d93b5ba6c5b', '0fcd5eed04ef11196b21a70376c01b7ee4d09df4def9422e7777da82838af826', 'd945ce21a5cd50b2204fc3f3166db75acb86776c77385826a15bfca652f628e0', '043a89f63e87e2de7c94a61fb40ae41881b60c5f807b1604bb7be6d0a42efc3f', '4990d9377854b7df71fabb060fe02bca24b42e5889fbcf935f186a27a5dc9057', 'eb9fb5c4633374b60bb9e35fba35b851f9bbf642a46cebea8ae456f71a8a7b34', '2e12c6fb0c1474d4829793277e2ba26af8239e37460dab3a6e65c326905f8b13', '934d2020d12a2894da275abfbfb30a8ffc644a5e130056ab6596fec67893d159', '1b8eb9bbc9441213785f6a7bd734e89c896be42db6a8bdfd392acbaa33af48d5', '77a1ff6d944073ec87bd1617c6f47100ba0750bdd4df937aa9f3cd2ee4b5273a', '024d0b33a5f3ff6e2a9a9d11659ce203c411f3dff4a86d2b9509bc976a1f9ea7', '3598d5236d9cfd0744e263df6ba09d9364a8fa9bd2825f56d087239cb0e65d30', '7ffe125e3961fc01f2f53feab720678e1a27bb4d43ac3ac479bfdc4cb10a16fd', 'af4c6c51412876ac97b5d6749240548a5da2746246fa364323684e5bc8348f26', 'bdec975adb69c3588e8df8009d44437bb069fc1225bb04e87e8f88cbdc39eb61', '731ac6276b81a6a9ed5fe8bd71e5ca74df0c38c9eae8b69853ba04e2861834ce', 'c77dba71103a403cd77efd6d9ba7284848f5ae38ebd4b8e72ee9b1b5a5d46adc', '2f7130e02bcf73572462d7bce0635aa409995122e6cb45834525ffeea918cf51', 'd11e978348ad17b6572b645db3a943ffbcd34e1f3b773b10c65c4761937f7dfc', '0fbb419f6f1ed35716253c92a57b20658b354f4f501c8a6fd546095e5a1dee53', '053c4e6fd0bae969d46a211aa68a0e7d7b6c00553c282b450f19a1fd97ae2da5', 'a23786a4cd424d9670564d26f402c2f4ecacaaabd0b1b287a30f337bf0c09b98', 'b78273e9ccf683d78eabd9f918fcb292c2ef60e2a7c1af36450aa6696aaeff24', '86ba2586129333bb723e18c9250468197cab7506346c5b36207f1dd53ae6a218', 'd2df186684be42448a4de94abdd5c102ba6395ad458ed50959b47b40de8c621f', 'e880fea8314fc4c1e1472180c83744dc8ad6083ce20a0862c7713d8a06011c75', '8001b621f4f3350a29e165bc82c969b8a677ecf10c6f77403355054429d81b2d', '588b5b27ea4efce995383779fc7d3ad42870c5c3ce66b3716d22366e5b771eda', 'bb2bbb0b43f51726b6470f1e9cd8c69984cc85232a517a1ef0562c2950753d11', 'a7f1c05adfcc585225ee4b57c8d52e71e6957a51bcfbaf09084de656394505ff', 'c87c2c539c1a378593381f002dc59f597021a01d2cadff3818140bd056d4282d', '93132fdb6adda807fa306ff800c24026f08ba8e2ce8dc9247ecd08db68d22822', '500bfb8e3ee69e0668e94411b16bd9b8b213c4f5c7035b4876363e91ee89a3a5', '8fe28d58175b81172520615e757c22294808417961dd2870a2cd7431c3c9aec8', '19fc0bf47f27bd244d69e4c450a585e9a3c772af2dede115373466aa55634ba0', 'd10b36aa74a59bcf4a88185837f658afaf3646eff2bb16c3928d0e9335e945d2', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855']
PROFILES = ('regular','probe')


class Refusal(ValueError):
    pass


def refuse(profile,file,line,column,expected,found,reason):
    raise Refusal(json.dumps(dict(profile=profile,file=file,line=line,column=column,
                                 expected=expected,found=found,reason=reason),
                             ensure_ascii=True,allow_nan=False))


def byte_site(profile,file,expected,found,reason):
    i=next((i for i,(a,b) in enumerate(zip(expected,found)) if a!=b),
           min(len(expected),len(found)))
    start=expected.rfind(b'\n',0,i)+1
    def row(data):
        if start==len(data):
            return None
        end=data.find(b'\n',i)
        raw=data[start:end+1 if end>=0 else len(data)]
        try:
            return raw.decode('utf8')
        except UnicodeDecodeError:
            return {'hex':raw.hex()}
    refuse(profile,file,expected.count(b'\n',0,i)+1,i-start+1,row(expected),row(found),reason)


def same(a,b):
    # Containers are ordered sequences or maps. Numeric equality alone
    # conflates booleans, integers and real numbers in Python.
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
    if type(a) is list:
        return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b


class BlankFilename(ValueError):
    pass


def compare_flags(pr,expected,found):
    for i in range(max(len(expected),len(found))):
        a=expected[i] if i<len(expected) else None
        b=found[i] if i<len(found) else None
        if i<len(expected) and i<len(found) and same(a,b):
            continue
        # A single insertion belongs to the new position, even mid-list.
        # A deletion belongs to the missing reviewed position.
        insertion=i==len(expected) or (len(found)>len(expected) and i+1<len(found)
                                       and same(a,found[i+1]))
        deletion=i==len(found) or (len(expected)>len(found) and i+1<len(expected)
                                    and same(expected[i+1],b))
        # Never emit a blank path, including for a malformed replacement.
        if isinstance(b,dict) and type(b.get('file')) is str and not b['file'].strip():
            raise BlankFilename('blank flag filename')
        site=b if insertion else a
        if not (isinstance(site,dict) and type(site.get('file')) is str and
                all(type(site.get(k)) is int and site[k]>0 for k in ('line','column'))):
            raise ValueError('invalid inserted site')
        refuse(pr,site['file'],site['line'],site['column'],
               None if insertion else a,None if deletion else b,'unreviewed position')


def read(path,profile,file):
    try:
        return path.read_bytes()
    except OSError as err:
        refuse(profile,file,1,1,'readable file',type(err).__name__,'unavailable input')


def check_bytes(profile,file,expected,found,reason):
    if found!=expected:
        byte_site(profile,file,expected,found,reason)


def trusted(home):
    import base64,zlib
    raw=read(home/'baseline5.txt','edition','baseline5.txt')
    if sha(raw)!=BASELINE:
        # Each LF row is one independently authenticated compressed object.
        # Name the first bad record even if the table is no longer JSON.
        lines=raw.split(b'\n')
        for i in range(max(len(ROWS),len(lines))):
            a=ROWS[i] if i<len(ROWS) else None
            b=sha(lines[i]) if i<len(lines) else None
            if a!=b:
                refuse('edition','baseline5.txt',i+1,1,a,b,'baseline row SHA-256')
        refuse('edition','baseline5.txt',1,1,BASELINE,sha(raw),'baseline SHA-256')
    table=json.loads(raw)
    def unpack(key):
        return zlib.decompress(base64.b64decode(table[key],validate=True))
    checker=unpack('checker').replace(b"BASELINE = '@BASELINE@'",
                                      ("BASELINE = '"+BASELINE+"'").encode(),1)
    checker=checker.replace(b'ROWS = None',('ROWS = '+repr(ROWS)).encode(),1)
    reference=json.loads(unpack('edition'))
    reference['tools']['stage5.py']=sha(checker)
    blobs={k:unpack(k) for k in table if k not in ('checker','edition')}
    for key,data in blobs.items():
        if sha(data)!=key:
            refuse('edition','baseline5.txt',1,1,key,sha(data),'invalid reviewed blob')
    for name,h in reference['tools'].items():
        expected=checker if name=='stage5.py' else blobs[h]
        check_bytes('tools',name,expected,read(home/name,'tools',name),'tool drift')
    return reference,blobs


def edition_bytes(reference,data):
    expected=encode(reference)
    if expected==data:
        return
    # A changed edition is never accepted. Decode it only for a better site.
    try:
        supplied=json.loads(data,parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
        for stage in ('rewrite','check','historical_check'):
            for pr in PROFILES:
                rows_found=supplied[stage]['flags'][pr]
                if type(rows_found) is list:
                    compare_flags(pr,reference[stage]['flags'][pr],rows_found)
        reason='edition encoding drift' if same(reference,supplied) else 'edition drift'
    except Refusal:
        raise
    except BlankFilename as err:
        reason=str(err)
    except (ValueError,KeyError,TypeError,RecursionError,OverflowError):
        reason='malformed edition'
    byte_site('edition','edition5.json',expected,data,reason)


def roster(directory,expected,profile,source=False):
    found=set()
    try:
        if directory.is_dir():
            for i,p in enumerate(directory.iterdir()):
                if i>=250000:
                    refuse(profile,p.name,1,1,'bounded directory','CAPPED','directory enumeration')
                if source and p.is_file():
                    found.add('src/'+p.name)
                elif not source and p.suffix in ('.ml','.mli'):
                    found.add(p.name)
    except OSError as err:
        refuse(profile,directory.name,1,1,'readable directory',type(err).__name__,'roster')
    if found!=expected:
        name=min(found^expected)
        refuse(profile,name,1,1,name if name in expected else None,
               name if name in found else None,'file roster drift')


def verify(contract,root,typed,tsvs,stage):
    if not __debug__:
        refuse('tools','stage5.py',1,1,'assertions enabled','optimized','assertions required')
    home=Path(__file__).resolve().parent
    reference,blobs=trusted(home)
    edition_bytes(reference,read(home/'edition5.json','edition','edition5.json'))
    if contract is not None and not same(contract,reference):
        edition_bytes(reference,encode(contract))
        refuse('edition','edition5.json',1,1,'JSON data','non-JSON object','contract drift')
    edition=reference[stage]
    roster(root/'src',{k for k in edition['sources'] if k.startswith('src/')},'source',True)
    for path,h in edition['sources'].items():
        pr='runner' if path=='run.py' else 'source'
        check_bytes(pr,path,blobs[h],read(root/path,pr,path),'unreviewed source')
    for pr in PROFILES:
        roster(typed/pr,set(edition['staged'][pr]),pr)
        for name,h in edition['staged'][pr].items():
            check_bytes(pr,name,blobs[h],read(typed/pr/name,pr,name),'staged mismatch')
        path=tsvs[pr]
        expected=blobs[edition['tsv'][pr]]
        data=read(path,pr,path.name)
        try:
            actual=[r for r in rows(path,data) if flagged(r)]
            compare_flags(pr,edition['flags'][pr],json.loads(encode(actual)))
        except Refusal:
            raise
        except BlankFilename as err:
            byte_site(pr,path.name,expected,data,str(err))
        except (ValueError,IndexError,OSError,OverflowError) as err:
            byte_site(pr,path.name,expected,data,'invalid inventory: '+str(err)[:160])
        check_bytes(pr,path.name,expected,data,'inventory drift')
    # Both modes bind the original rewrite to its historical result before FC and AG.
    for path,h in reference['result'].items():
        check_bytes('result',path,blobs[h],blobs[reference['historical_check']['sources'][path]],'result pin')
    return reference,blobs


def main():
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['rewrite','check'])
    ap.add_argument('root',type=Path)
    ap.add_argument('typed',type=Path)
    ap.add_argument('scans',type=Path)
    ap.add_argument('output',nargs='?',type=Path)
    a=ap.parse_args()
    scans={p:a.scans/(p+'.tsv') for p in ('regular','probe')}
    contract,blobs=verify(None,a.root,a.typed,scans,a.mode)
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
    if files.keys()!=contract['result'].keys():
        name=min(files.keys() ^ contract['result'].keys())
        refuse('result',name,1,1,name if name in contract['result'] else None,
               name if name in files else None,'result roster drift')
    for name,h in contract['result'].items():
        check_bytes('result',name,blobs[h],files[name],'result drift')
    a.output.mkdir()
    for k,v in files.items():
        save(a.output/k,v)
    save(a.output/'offsets.json',encode(ledger))

if __name__=='__main__':
    try:
        main()
    except Refusal as exc:
        print(exc,file=sys.stderr)
        sys.exit(1)
