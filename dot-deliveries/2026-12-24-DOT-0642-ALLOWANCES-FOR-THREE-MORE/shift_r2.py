from formulas import Formula,plus,times,bits
def r2(p,data):
 q,e=data['question'],data['evidence'];a=q['coefficients'];L=len(a)
 assert e['shift']==1 and q['claim']=='eisenstein' and e['prime'] in (2,3,5,7) and L>=2 and a[-1]==1
 f=Formula(p);B=bits(max(6,*(abs(v)for v in a)))
 def tiny(D):
  z={}
  for n in ('f_bridge','q_order_eq','size','cmp','mixed'):
   z[n]=f.cost(n,D)
  z['q_nat_eq']=f.cost('q_nat_eq',D,q_order_eq=z['q_order_eq'])
  z['q_isnat']=f.cost('q_isnat',D,q_nat_eq=z['q_nat_eq'])
  z['q_isint']=f.cost('q_isint',D,q_isnat=z['q_isnat'])
  z['f_cons']=f.cost('f_cons',D,**z)
  return z
 # Bound entire shift through separately counted Horner stages.
 shifted=(0,0)
 for j in range(L+1):
  D=B+j+4;z=tiny(D)
  def c(n,**extra):return f.cost(n,D,**{**z,**extra})
  z['nmul']=c('nmul',ladder=times(D+1,c('ladder')))
  z['mulmix']=c('mulmix');z['mul']=c('mul');z['add']=c('add')
  scale=times(j+2,c('f_scale'))
  add=times(j+3,c('f_add'))
  # Nonempty x+1 product uses two scale/add/cons bodies and three own bodies.
  # Charging j=0 as nonempty is conservative and covers the terminal.
  mult=plus(times(3,c('f_mul')),times(2,plus(scale,add,z['f_cons'])))
  shifted=plus(shifted,c('f_shift'),z['f_cons'],mult,add)
 D=B+L+4;z=tiny(D)
 def c(n,**extra):return f.cost(n,D,**{**z,**extra})
 z['f_valid']=times(L+1,c('f_valid'));z['f_top']=times(L,c('f_top'))
 z['f_monic']=c('f_monic');z['f_prime']=c('f_prime')
 z['q_rem']=times(D+1,c('q_rem'));z['f_remint']=c('f_remint')
 z['f_eisenlower']=times(L,c('f_eisenlower'));z['nmul']=c('nmul',ladder=times(D+1,c('ladder')))
 z['f_eisen']=c('f_eisen',f_shift=shifted);z['f_claim']=c('f_claim')
 return plus((1,0),c('main'))
if __name__=='__main__':
 import sys,json,pathlib
 D=pathlib.Path(__file__).parent;Q=pathlib.Path(sys.argv[1]);p=json.loads(next((Q/'inputs/examples').glob('12-*/program.json')).read_text())
 model={r['id']:r for r in json.loads((D/'MODEL.json').read_text())}
 for r in json.loads((D/'PANEL.json').read_text()):
  if r['number']=='12'and r['data']['evidence']['shift']==1:
   a=r2(p,r['data']);b=model[r['id']]['paid'];print(json.dumps(dict(id=r['id'],grant=a,paid=b,ratios=[x/y for x,y in zip(a,b)])))
