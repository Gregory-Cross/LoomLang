import json,collections, pathlib,hashlib
p=pathlib.Path(__file__).resolve().parent
def load(n):
 if (p/n).exists():return [json.loads(s) for s in (p/n).read_text().splitlines()]
 index=json.loads((p/'JSONL-SHARDS.json').read_text())[n]
 import hashlib
 raw=b''.join((p/s['path']).read_bytes() for s in index['shards'])
 assert len(raw)==index['bytes'] and hashlib.sha256(raw).hexdigest()==index['sha256']
 return [json.loads(s) for s in raw.splitlines()]
out={}
for f in ['runs','corrected','controls']:
 rs=load(f+'.jsonl')
 c=collections.Counter((r['tag'],str(r.get('equal')),str(r.get('reference',{}).get('exit')),str(r.get('native',{}).get('exit'))) for r in rs)
 frames=collections.Counter((r['tag'],r['frame']['status'],r['frame'].get('reason','')) for r in rs)
 out[f]={'rows':len(rs),'summary':[dict(tag=k[0],equal=k[1],ref_exit=k[2],native_exit=k[3],count=v) for k,v in sorted(c.items())],'frames':[dict(tag=k[0],status=k[1],reason=k[2],count=v) for k,v in sorted(frames.items())],'frame_max_plus_8':max((r['frame'].get('max',0) for r in rs),default=0),'draws':len({r['key'] for r in rs if r['tag']=='draw'})}
(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
