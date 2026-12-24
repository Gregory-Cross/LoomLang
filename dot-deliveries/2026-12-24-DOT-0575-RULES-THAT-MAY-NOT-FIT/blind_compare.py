import panel,hashlib,json
from panel import q,tree,au,em,folder,shim,ref,driver,stored,compare
names=['a-failure-after-two-rejected-heads-names-three-arguments','a-failure-ends-everything-without-a-cut','a-failure-names-one-value-twice','a-failure-passes-every-kind-of-place','rules-count-down-until-none-fits']
docs=dict(stored('a3b-pair'))
for i,n in enumerate(names,1):
 d=docs[n];raw=(json.dumps(d,separators=(',',':'))+'\n').encode();exe,_=driver.build_bundle(au,raw,folder,shim,'a3b-pair');_,offer,_=em.prepare(raw,'ordinary');rc,b,err,ready,l=driver.native(exe,offer);rr,r,re=driver.reference(ref,raw,d,'ordinary')
 suffix=lambda b:b''.join(b.splitlines(keepends=True)[-3:])
 expected=(q/'reader-scratch'/f'{i}-last3.jsonl').read_bytes();x=suffix(b);y=suffix(r);h=driver.sha
 print(i,'reader/native/ref',len(expected),len(x),len(y),h(expected),h(x),h(y),'exact',expected==x==y,'native/ref',rc==rr==0,compare(expected,x),flush=True)
