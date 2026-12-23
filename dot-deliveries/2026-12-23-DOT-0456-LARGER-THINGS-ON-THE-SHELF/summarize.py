import json,pathlib,collections,math
D=pathlib.Path(__file__).resolve().parent
def read(name):
 p=D/name
 return [json.loads(s)for s in p.read_text().splitlines()]if p.exists()else []
a=read('MODEL.jsonl');n=read('NATIVE.jsonl')+read('NATIVE-R1.jsonl')
p=collections.defaultdict(dict)
for x in n:p[x['family'],x['size']][x['tag']]=x
s=dict(model_rows=len(a),model_original_rows=sum(x['k']<12 for x in a),model_drawn_rows=sum(x['k']>=12 for x in a),distinct_draw_inputs=len({json.dumps([x['family'],x['input']],sort_keys=True)for x in a if x['k']>=12}),model_return_equal=sum(x['same']for x in a),model_expected_match=sum(x['expected']==x['old']['result']==x['new']['result'] and x['same'] for x in a if x['expected']is not None),model_statuses=dict(collections.Counter(x['old']['status']+'/'+x['new']['status']for x in a)),model_C_same=sum(x['old']['C']==x['new']['C']for x in a if x['same']),model_W_E_delta_same=sum(x['new']['W']-x['old']['W']==x['new']['E']-x['old']['E']for x in a if x['same']),native_rows=len(n),native_statuses=dict(collections.Counter(x['status']for x in n)),native_pairs=sum(set(v)=={'old','new'}for v in p.values()),native_return_equal=sum(set(v)=={'old','new'}and v['old']['status']==v['new']['status']=='RETURN'and v['old']['result']==v['new']['result']for v in p.values()))
(D/'SUMMARY.json').write_text(json.dumps(s,indent=2)+'\n')
with (D/'TABLE.md').open('w')as f:
 f.write('# Observed 64MB-bound Linux record accounting\n')
 f.write('Exact formula per complete stream B = P + R, where P is sum of compact serialized pending argument, primitive, construction and loop members (no key bytes), R=B−P. This is a grouping identity, not a predictive asymptotic formula. B/E is measured bytes per paid event, not a constant tariff. CAP rows retain partial bytes and do not establish the largest completing size.\n\n')
 f.write('| family/size | arm | status | return | bytes | pending bytes | W/C/E | B/E |\n|---|---|---|---|---:|---:|---|---:|\n')
 for x in n:
  v=x['record_bytes'];e=x['E'];pend=sum(x['pending'].values())
  f.write(f"|{x['family']}/{x['size']}|{x['tag']}|{x['status']}|{x['result']}|{v}|{pend}|{x['W']}/{x['C']}/{e}|{round(v/e,1)if e else '-'}|\n")
 f.write('\n## Largest observed complete size (not frontier)\n')
 for i in range(8,14):
  vals={arm:sorted(x['size']for x in n if x['family']==i and type(x['size'])is int and x['tag']==arm and x['status']=='RETURN') for arm in ['old','new']}
  f.write(f'- Family {i}: {vals}\n')
 f.write('\n## Per-family five-size status\n')
 for i in range(8,14):
  rows=[x for x in n if x['family']==i and type(x['size'])is int]
  f.write(f'- {i}: attempted {len(rows)} of 10; complete {sum(x["status"]=="RETURN" for x in rows)}.\n')
print(s)
