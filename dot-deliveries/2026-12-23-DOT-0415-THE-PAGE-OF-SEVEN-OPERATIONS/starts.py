import model,json,pathlib,hashlib
P=pathlib.Path('.');(P/'starts').mkdir(exist_ok=True);(P/'records').mkdir(exist_ok=True)
def canon(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def make(op,x,y,label,mode):
 rx=model.ref('x',x);ry=rx if y==x else model.ref('y',y);iv=model.invoice(op,x,y,rx,ry);w,c=iv['w'],iv['c'];pool={'x':x} if y==x else {'x':x,'y':y}
 d=dict(batch='E4-0415',start=label,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),admissions={'h':'x'},pool=pool,builtin_pool=[],declarations=[],offered=['h'],grant={'W':w+3,'C':c},program={'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal','x' if y==x else 'y']}}}},selection=['d','r',1])
 if mode=='work':d['grant']['W']-=1
 elif mode=='construction':d['grant']['C']=c-1
 elif mode=='certificate':d['grant']['W']=4;d['grant']['C']=0
 elif mode in ('before-quote','hold','commit'):d['context']['schedule']=dict(selection=['d','r',1],after=mode,cause='test')
 return d
rows=[]
for op,x,y,hook in [('mul',3,5,'hold'),('divmod',12,5,'commit'),('shl',3,2,'before-quote'),('shr',7,2,'hold'),('and',7,3,'commit'),('or',2,5,'before-quote'),('xor',7,3,'hold')]:
 for m in ('funded','work','construction',hook):
  rows.append(make(op,x,y,op+'-'+m,m))
 rows.append(make(op,x,['tuple',['x']],op+'-wrong-kind','funded'))
rows.extend([make('divmod',7,0,'divmod-zero','funded'),make('divmod',1,4,'divmod-short','funded'),make('shr',7,16,'shr-far','funded'),make('shl',1,4,'shl-certificate','certificate'),make('mul',0,9,'mul-zero','funded')])
assert len(rows)==40
index=[]
for d in rows:
 name=d['start'];raw=canon(d);(P/'starts'/f'{name}.json').write_bytes(raw)
 result=dict(name=name,document=hashlib.sha256(raw).hexdigest(),answers={})
 for o in ('ordinary','linked-exact'):
  rs=model.render(d,o);b=b''.join(canon(r) for r in rs);(P/'records'/f'{name}-{o}.jsonl').write_bytes(b);result['answers'][o]=dict(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),projection=rs[-1]['projection'])
 index.append(result)
(P/'STARTS.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
