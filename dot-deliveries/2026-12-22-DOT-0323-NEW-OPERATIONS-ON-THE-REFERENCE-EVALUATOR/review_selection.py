from bank import *
a=lines(D,'PATCHED-RUNS-*.jsonl');b={id(r):r for r in lines(D,'PLAN-*.jsonl')}
eligible=sorted([r for r in a if r['outcome']=='return'],key=id)
sample=eligible[::10]
with (D/'REVIEW-SAMPLE.jsonl').open('w') as f:
 for r in sample:
  x=b[id(r)];f.write(json.dumps(dict(card=r['card'],kind=r['kind'],key=r['key'],observer=r['observer'],doc_sha=x['sha256'],actual=r['actual'],paid=r['paid'],events=r['events'],linked=r['linked'],stdout_sha=r['stdout_sha']),ensure_ascii=False,separators=(',',':'))+'\n')
print('eligible',len(eligible),'excluded complete ledger rows',len(a)-len(eligible),'sample count',len(sample),'SHA',sha((D/'REVIEW-SAMPLE.jsonl').read_bytes()))
