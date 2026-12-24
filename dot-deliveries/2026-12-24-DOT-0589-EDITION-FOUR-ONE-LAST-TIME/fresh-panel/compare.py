import json,collections,hashlib
from pathlib import Path
b=Path(__file__).resolve().parent
def read(glob):
 ans={}
 for p in b.glob(glob):
  for line in p.read_text().splitlines():
   r=json.loads(line);k=(r['i'],r['observer']);assert k not in ans;ans[k]=r
 return ans
def main():
 a=read('ref-*.jsonl');m=read('fresh-model-*.jsonl');counts=collections.Counter();bykind=collections.Counter();bad=[]
 for k,r in a.items():
  t=m.get(k)
  if not t:cl='NOT RUN'
  elif t['start_sha256']!=r['start_sha256']:cl='START MISMATCH'
  elif r['status']=='complete' and t['status']=='complete' and all(r[x]==t[x] for x in ('exit','sha256','bytes','lines')):cl='EXACT'
  elif r['status']=='refused' and t['status']=='refused' and r['exit']==t['exit']==2 and r['refusal']==t['refusal'] and r['bytes']==t['bytes']==0:cl='REFUSAL PREFIX EXACT'
  elif r['status'] not in ('complete','refused') or t['status'] not in ('complete','refused'):cl='INCOMPLETE'
  else:cl='DIFFERENCE'
  counts[cl]+=1;bykind[(r['kind'],cl)]+=1
  if cl not in ('EXACT','REFUSAL PREFIX EXACT'):bad.append({'i':k[0],'observer':k[1],'kind':r['kind'],'class':cl,'actual':{x:r[x] for x in ('exit','status','sha256','bytes','lines','refusal')},'model':{x:t[x] for x in ('exit','status','sha256','bytes','lines','refusal')} if t else None})
 print('reference',len(a),'model',len(m),'class',counts,'unique diff docs',len(set(x['i'] for x in bad)))
 (b/'FRESH-SUMMARY.json').write_text(json.dumps({'reference_offers':len(a),'model_offers':len(m),'counts':dict(counts),'by_kind':{k+'|'+c:n for (k,c),n in bykind.items()},'bad_docs':len(set(x['i'] for x in bad))},sort_keys=True,indent=2)+'\n')
 (b/'FRESH-DIFFERENCES.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in bad))
if __name__=='__main__':main()
