"""Read exact pinned sources, emit initial C and observer offers without native build."""
from pathlib import Path as P
import sys,json,hashlib,re,time
def digest(b):return hashlib.sha256(b).hexdigest()
def append(p,r):
    with p.open('a') as f:f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n')
source,panel,out,version=map(str,sys.argv[1:]);source,panel,out=map(P,(source,panel,out));source=source.resolve();panel=panel.resolve();out=out.resolve()
out.mkdir(exist_ok=True)
sys.path.insert(0,str(source/'compiler/m2/machine'))
import a1_bundle,a1_emit
designs=json.loads((panel/'PREDICTIONS.json').read_text())
for i,r in enumerate(designs):
    name=r['design'];d=out/name;d.mkdir(exist_ok=True)
    raw=(panel/r['docs'][0]['path']).read_bytes()
    row=dict(version=version,design=name,family=r['family'],size=r['size'],source=digest(raw),model=r['models'][version])
    t=time.monotonic()
    try:
        units,m=a1_bundle.bundle(raw,'production',None,0)
        for n,b in units.items():(d/n).write_bytes(b)
        (d/'meta.json').write_text(json.dumps(m,separators=(',',':'))+'\n')
        called=a1_bundle.generated(raw);(d/'calls.json').write_text(json.dumps(called,separators=(',',':'))+'\n')
        row.update(emitted=True,units={n:digest(b) for n,b in units.items()},bounds=m.get('bounds'),entry_cells=m.get('entry_cells'),subject_bound=m.get('subject_bound'),calls=called,subject=m.get('subject'),program_bytes=len(units['program.c']),offers=[])
        observed={n:b['cells'] for n,b in m.get('bounds',{}).items()}
        row['actual_layout_cells']=observed
        row['layout_model_match']=observed=={n:b['cells'] for n,b in r['models'][version].items()}
        for spec in r['docs']:
            rd=(panel/spec['path']).read_bytes()
            assert digest(rd)==spec['sha256']
            for o in ('ordinary','linked-exact'):
                try:
                    _,wire,b=a1_emit.prepare(rd,o)
                    if b['subject']!=m['subject']:
                        row['offers'].append(dict(doc=spec['path'],observer=o,refusal='variant subject differs from design image; no reuse'));continue
                    stem=P(spec['path']).stem
                    namewire=stem+'-'+o+'.offer';(d/namewire).write_bytes(wire)
                    row['offers'].append(dict(doc=spec['path'],observer=o,offer=namewire,sha256=digest(wire),subject=b['subject']))
                except Exception as e:row['offers'].append(dict(doc=spec['path'],observer=o,refusal=str(e)[:1000]))
    except Exception as e:row.update(emitted=False,error=str(e)[:2000])
    row['emit_seconds']=time.monotonic()-t
    append(out/'EMIT.jsonl',row)
    if i%10==0:print(version,i+1,'/',len(designs),name,row.get('emitted'),flush=True)
