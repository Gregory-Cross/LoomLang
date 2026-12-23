import pathlib,copy,json,random,hashlib
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';work=q/'work';work.mkdir(exist_ok=True)
seed=next((q/'inputs').glob('cloud-deliveries/*set-for-seven/set/starts.jsonl'))
orig=[json.loads(l) for l in seed.read_bytes().splitlines()]
rng=random.Random(486)
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
base={"batch":"D486","start":"baseline","context":{"admission":"A","admission_map":"AM","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"two":2,"three":3},"admissions":{"h":"two"},"offered":["h"],"grant":{"W":1000,"C":100},"declarations":{},"builtin_pool":[],"program":{"entry":"d","definitions":{"d":{"parameters":["x"],"sites":{"l":["local","d.x"],"r":["literal","three"],"m":["prim","mul",["l","r"]]},"root":"m"}}},"selection":["d","m",1]}
def gen():
 for x in orig:
  for o in ('ordinary','linked-exact'):yield 'original-'+x['start'],o,dump(x)
 for i in range(3000):
  x=copy.deepcopy(rng.choice(orig));x['batch']='D486';x['start']=f'M{i:04}';k=i%30
  if k==0:x.pop('grant',None)
  if k==1:x['bogus']=None
  if k==2:x['context']['bogus']=0
  if k==3:x['grant'].pop('C',None)
  if k==4:x['grant']={}
  if k==5:x['grant']['C']=-1
  if k==6:x['selection'][2]=0
  if k==7:x['selection'][0]='unknown'
  if k==8:x['selection'][2]='1'
  if k==9:x['admissions']={}
  if k==10:x['admissions']['dangling']='__not_a_pool_label__'
  if k==11:x['pool']['bad']=['tuple',['__not_a_pool_label__']]
  if k==12:x['pool']['bad']=['natural',2,'10']
  if k==13:x['declarations']=[['option',2]]
  if k==14:x['declarations']=[['choiceZ',2],['choiceZ',2]]
  if k==15:x['context']['descriptors']['hash']='H9'
  if k==16:x['offered']=[]
  if k==17:x['builtin_pool']=['__not_a_pool_label__']
  if k==18:x['program']['entry']='__unknown__'
  if k==19:x['program']['definitions'][x['program']['entry']]['parameters']=[]
  if k==20:x['pool']['unusual']=10**200
  if k==21:x['context']['schedule']={'selection':['d','missing',1],'cause':'x','after':'hold'}
  if k==22:x['program']['bogus']=None
  if k==23:next(iter(x['program']['definitions'].values()))['bogus']=None
  if k==24:x['pool']['cycle']=['tuple',['cycle']]
  if k==25:x['pool']['dupe']=next(iter(x['pool'].values()))
  b=dump(x)
  if k==26:b=b[:-1]+b',"start":"duplicate"}'
  if k==27:b=b.replace(b'"batch":"D486"',b'"batch":"\xff"',1)
  if k==28:b=b.replace(b'"batch":"D486"',b'"batch":"D\\u0034"',1)
  if k==29:b=b+b'X'
  yield f'mutation-{i:04}-k{k}','ordinary' if (i//30)%2==0 else 'linked-exact',b
 for i in range(21):
  x=copy.deepcopy(base);x['start']=f'IR{i:02}'
  if i==1:x['divmod']=None
  if i==2:x['program']['definitions']['d']['sites']['m'][2]=['l'];x['program']['definitions']['d']['sites'].pop('r')
  if i==3:x['program']['definitions']['d']['sites']['m'][1]='nand'
  if i==4:x['context']['descriptors']['profile']='a3b-pair'
  if i==5:x['pool']['three']=['natural',3,'101']
  if i==6:x['pool']['three']=['natural',3,'100']
  if i==7:x['pool']['three']=['natural',2,'111']
  if i==8:x['grant'].pop('C')
  if i==9:x['grant']['W']=0
  if i==10:x['selection']=['d','m',0]
  if i==11:x['selection']=['d','absent',0]
  if i==12:x['selection']=['d','m',10**24-1]
  if i in (13,14,15,19):x['context']['schedule']={'selection':['d','m',0 if i==13 else 2 if i==14 else 1],'after':'stage' if i==15 else 'hold','cause':'test'}
  if i in (16,17):
   s=x['program']['definitions']['d']['sites'];s.pop('r');s['m']=['prim','mul',['l','l']] if i==16 else ['tuple',['l','l']]
  if i in (18,19):x['program']['definitions']['d']['sites']['m'][1]='divmod';x['pool']['three']=0 if i==18 else 1
  if i==20:x['pool']['t']=['tuple',['two']];x['admissions']['h']='t'
  for o in ('ordinary','linked-exact'):yield x['start'],o,dump(x)
 for tag in ('visits','labels','grounds'):
  for n in (100000,100001):
   x=copy.deepcopy(base);x['start']=f'{tag}-{n}';x['grant']={'W':0,'C':0}
   # local-only entry, no literals
   x['program']['definitions']['d']['sites']={'l':['local','d.x']};x['program']['definitions']['d']['root']='l';x['selection']=['d','l',1]
   if tag=='visits':x['pool']['t']=['tuple',['two']*(n-1)];x['admissions']['h']='t'
   if tag=='labels':
    x['pool']={f'v{i}':i for i in range(n)};x['builtin_pool']=[f'v{i}' for i in range(n)];x['admissions']['h']='v0'
   if tag=='grounds':x['pool']['bad']=['case','unbound',1,0,'two'];x['builtin_pool']=['bad']*n
   yield x['start'],'ordinary',dump(x)
if __name__=='__main__':
 import reader
 with (d/'PREDICTIONS.jsonl').open('w') as f:
  for id,o,b in gen():
   z=reader.classify(b,o);f.write(json.dumps([id,o,hashlib.sha256(b).hexdigest(),len(b),z])+'\n')
