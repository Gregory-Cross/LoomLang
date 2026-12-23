import json,base64,lzma,glob,sys,os
S=sys.argv[1]; P=S+'/p/'
c=lambda o: json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'))
G=lambda p: sorted(glob.glob(P+p))
src=[]; prev={}
k=json.loads(lzma.decompress(base64.b64decode(open(G('0429/dot-deliveries/*/PACKED.json.xz.b64')[0]).read())))
src+=[('0429',c(d)) for d in k['starts']]
rec={}
for r in k['records']:
    if r['policy']=='R+1': rec['0429',r['start'],r['observer']]=(r['exit'],r['sha256'],''.join(c(x)+'\n' for x in r['records']))
for tag,p in (('S7','seven-in-todays-evaluator/cloud-deliveries/*/starts/starts.jsonl'),('WIDE','review-of-seven/cloud-deliveries/*/wide/starts.jsonl'),('HAND','review-of-seven/cloud-deliveries/*/hand/starts.jsonl'),('TWELVE','cloud-deliveries/*/page/twelve/starts.jsonl')):
    src+=[(tag,l.rstrip('\n')) for l in open(G(p)[0],encoding='utf-8')]
for e in json.load(open(S+'/tree/compiler/m2/development/a4_compared.json')): src.append(('KEPT',c(e['start'])))
for p in G('0443/dot-deliveries/*/minimum-set/documents/*.json'): src.append(('MIN14',open(p,encoding='utf-8').read().rstrip('\n')))
for p in G('0443/dot-deliveries/*/set/documents/*.json'): src.append(('SET15',open(p,encoding='utf-8').read().rstrip('\n')))
for p in sorted(glob.glob(S+'/pg/dot-deliveries/*/READER-STARTS/*.json')): src.append(('0430',open(p,encoding='utf-8').read().rstrip('\n')))
with open(S+'/w/pool.jsonl','w') as f:
    for t,l in src: f.write(json.dumps([t,l],ensure_ascii=False)+'\n')
json.dump({'\t'.join(k):v for k,v in rec.items()},open(S+'/w/rec0429.json','w'))
from collections import Counter; print(Counter(t for t,_ in src))
