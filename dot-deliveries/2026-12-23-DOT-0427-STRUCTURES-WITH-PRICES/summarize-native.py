import json, collections,pathlib
p=pathlib.Path('native.jsonl')
rows=[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
scheduled=[]
for n in (1,2,4,8,16,32,64,128,256,512,1000):
 ops=['queue_push','queue_pop','heap_push','heap_pop','heap_min','map_insert','map_get','set_add','set_has']
 if n<=32:ops+=['queue_ok','heap_ok','map_ok','set_ok','count_list','chain_shortest']
 scheduled += [f'n{n}-{op}' for op in ops]
completed={x['id'] for x in rows}
out={'scheduled':len(scheduled),'completed':len(rows),'passed':sum(x['passed'] for x in rows),'not_run':[x for x in scheduled if x not in completed],'failed':[dict(id=x['id'],exit=x['exit'],bytes=x['bytes'],stderr=x['stderr'],actual=x['actual'],expected=x['expected']) for x in rows if not x['passed']],'bytes_total':sum(x['bytes'] for x in rows),'by_size':dict(collections.Counter(x['id'].split('-')[0] for x in rows))}
print(json.dumps(out,indent=2))
