from starts import *
def gallery_arg(k,d):
 q,e=d['question'],d['evidence'];cl=q['claim']
 def tup(a):return a if type(a)==int else tuple(map(tup,a))
 def proof(x):
  return Case('pcert',0,()) if x=={'leaf':True} else Case('pcert',1,(x['g'],tuple((r['q'],r['k'],r['t'],proof(r['proof'])) for r in x['factors'])))
 if k=='prime':return q['n'],Case('claim',0,proof(e['proof'])) if cl=='prime' else Case('claim',1,tup(e['factors']))
 if k=='pell':return (q['d'],q.get('x',0),q.get('y',0),('plus','minus','no-minus').index(cl),e['a0'],tup(e['period']))
 sign=lambda w:(max(0,w),max(0,-w))
 if cl=='distance': c=(0,tup(e['S']),tup(e['T']),tuple(map(sign,e['P'])),tup(e['path']))
 elif cl=='no-path':c=(1,tup(e['S']))
 else:c=(2,e['v'],tup(e['prefix']),tup(e['cycle']),tup(e['suffix']))
 return q['n'],q['s'],q['t'],tuple((u,v,sign(w)) for u,v,w in q['edges']),c
def bound_pairs():
 D=folder('0371')
 for f in sorted((D/'examples').glob('*.json')):
  k={'01':'prime','02':'shortest','03':'pell'}.get(f.name[:2])
  if k is None:continue
  d=load(D/'templates'/f'{k}.json')
  a=gallery_arg(k,load(f));yield 'gallery-'+f.stem,start(d,a,f.stem),start(checker_new(d),a,f.stem),False
 D=folder('0361')
 for f in sorted(D.glob('*START.json')):
  a=load(f);b=copy.deepcopy(a);defs=b['program']['definitions']
  for n in names:
   if n in defs:defs[n]=dispatch(defs[n],n,n,True,b['pool'])
  yield 'library-'+f.stem,a,b,True
if __name__=='__main__':
 with open(P/'EXTRA-COMPARE.jsonl','w') as f:
  for key,a,b,lib in bound_pairs():
   m=Meter(a);n=Meter(b)
   def run(m,s):
    try:return show(m.result(s['program']['entry'],[m.val(s['admissions']['input'])]))
    except (Cap,RecursionError,Unmatched) as e:return type(e).__name__
   o,p=run(m,a),run(n,b)
   print(json.dumps({'key':key,'old':o,'new':p,'price_old':m.price(),'price_new':n.price(),'match_count':n.rules,'same':o==p,'delta':n.w==m.w-n.rules and n.c==m.c if lib else n.w==m.w+2+n.fallback and n.c==m.c},ensure_ascii=False),file=f,flush=True)
