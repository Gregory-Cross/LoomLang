"""Safe measured-frame admission, exact program drift check, independent B."""
from pathlib import Path as P
import sys,json,hashlib,functools,collections
def digest(b):return hashlib.sha256(b).hexdigest()
def append(p,r):
    with p.open('a') as f:f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n')
source,work,version=map(str,sys.argv[1:]);source=P(source).resolve();work=P(work).resolve()
sys.path.insert(0,str(source/'compiler/m2/machine'))
import a1_bundle
ed=work/('emitted-'+version);prows={r['design']:r for r in map(json.loads,(ed/'EMIT.jsonl').read_text().splitlines())}
def raw_doc(p):
    # Original docs and separately frozen naming repair.
    path=work/'panel'/p
    if not path.exists():path=work/'panel-r1'/p
    return path
outpath=work/('FINISH-'+version+'.jsonl')
finished={r['design'] for r in map(json.loads,outpath.read_text().splitlines())} if outpath.exists() else set()
for m in map(json.loads,(work/'MEASURE.jsonl').read_text().splitlines()):
    if m['version']!=version or m['design'] in finished:continue
    r=prows[m['design']];d=ed/r['design']
    row=dict(version=version,design=r['design'],family=r['family'],size=r['size'],accepted=False)
    if not m.get('measured'):
        row.update(reason=m.get('reason','not measured'),phase='measurement')
    else:
        try:
            frame={k:v['bytes'] for k,v in m['frames'].items()}
            doc=r['offers'][0]['doc'];raw=raw_doc(doc).read_bytes()
            units,meta=a1_bundle.finish(raw,'production',None,frame,0)
            assert all(digest(b)==r['units'][n] for n,b in units.items()) and set(units)==set(r['units'])
            # Independent call graph from the written source: E3 prints entry
            # root then definitions by sorted name. Our frozen corpus has
            # no self calls; each written call contributes an ordinary edge.
            prog=json.loads(raw)['program'];names=[prog['entry'],*sorted(set(prog['definitions'])-{prog['entry']})]
            ids={name:'root' if i==0 else 'definition_'+str(i) for i,name in enumerate(names)}
            graph={ids[name]:[ids[x[1]] for x in prog['definitions'][name]['sites'].values() if x[0]=='call'] for name in names}
            assert all(ids[name] not in graph[ids[name]] for name in names),'corpus unexpectedly contains self call'
            graph_match=set(graph)==set(r['calls']) and all(collections.Counter(graph[f])==collections.Counter(r['calls'][f]) for f in graph)
            if not graph_match:raise ValueError('written call graph differs from emitted measured graph')
            @functools.lru_cache(None)
            def own(f,k):return frame[f]+(max([0,*[own(g,k-1) for g in graph[f]]]) if k>1 else 0)
            independent=own('root',64)
            asm={k:v['prologue_bytes'] for k,v in m['assembly_prologue'].items() if 'prologue_bytes'in v}
            @functools.lru_cache(None)
            def asm_bound(f,k):return asm.get(f,0)+(max([0,*[asm_bound(g,k-1) for g in graph[f]]]) if k>1 else 0)
            row.update(accepted=True,phase='finish',B=meta['B'],independent_B=independent,assembly_path_lower_bound=asm_bound('root',64),B_match=meta['B']==independent,graph_match=graph_match,frame_bytes=frame,stack=meta['stack'],S_fill=meta['S_fill'],program_sha256=digest(units['program.c']))
            (d/'finish.json').write_text(json.dumps(meta,separators=(',',':'))+'\n')
            if meta['B']!=independent or asm_bound('root',64)>meta['B'] or any(asm.get(f,0)>frame[f] for f in frame):
                # Never run an image whose independent static lower bound exceeds accepted measured stack.
                row.update(accepted=False,reason='measured/assembly stack estimate mismatch; no native execution',phase='independent stack check')
        except Exception as e:row.update(accepted=False,reason=str(e)[:2000],phase='finish')
    append(outpath,row)
