"""Own deterministic valid plain E4 programs with shared and nested primitives."""
import sys,json,random,copy
OPS=['mul','divmod','shl','shr','and','or','xor']
def doc(i,blind=False):
 r=random.Random(564000+i);op=OPS[i%7];seed=[(3,2),(13,3),(1,4),(40,3),(13,6),(9,5),(12,5),(0,1000),(7,0),(2,9)]
 x,y=seed[i%len(seed)] if i<10 else (r.randrange(0,256),r.randrange(0,20))
 if op=='shl' and y>20:y=3
 if i<10:op=['mul','divmod','shl','shr','and','or','xor','shl','divmod','divmod'][i]
 if i==7:x,y=0,1000
 if i==8:x,y=7,0
 if i==9:x,y=2,9
 pool={}
 def val(n):
  for k,v in pool.items():
   if v==n:return k
  k='v'+str(len(pool));pool[k]=n;return k
 kx=val(x);ky=val(y)
 sites={'x':['local','d.p'],'y':['literal',ky],'p0':['prim',op,['x','y']]}
 if blind:
  sites.update(l1=['literal',val(2)],l2=['literal',val(1)],p1=['prim','mul',['l1','l2']],l3=['literal',val(3)],p2=['prim','or',['p1','l3']],root=['tuple',['p0','p2']]);root='root'
 elif i%5==0:
  sites.update(z=['literal',val(0)],root=['get','p0','z']);root='root'
 elif i%5==1:
  sites['p0']=['prim',op,['x','x']];sites.pop('y');root='p0'
  # Avoid construction size from huge shift for repeating x.
  if op=='shl' and x>10:pool[kx]=3
 elif i%5==2:
  sites['root']=['tuple',['p0']];root='root'
 elif i%5==3:
  sites['root']=['let','p0','z'];sites['z']=['local','d.root'];root='root'
 else:root='p0'
 if i%13==0 and not blind and i>=10:
  pool[ky]=['tuple',[]] if ky!=kx else pool[ky]
 W,C=100000,10000;schedule='no-external-interruption'
 if i>=10 and not blind:
  if i%9==0:W=3
  elif i%9==1:C=0
  elif i%9==2:schedule={'selection':['d','p0',1],'after':'before-quote','cause':'cut'}
  elif i%9==3:schedule={'selection':['d','p0',1],'after':'hold','cause':'cut'}
  elif i%9==4:schedule={'selection':['d','p0',1],'after':'commit','cause':'cut'}
 return {'batch':'Dot564','start':f'p{i}','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':schedule,'scope':'serial-root'},'pool':pool,'admissions':{'h':kx},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':root,'sites':sites}}},'selection':['d','p0',1],'builtin_pool':[]}
def encode(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
if __name__=='__main__':
 from pathlib import Path
 q=Path(sys.argv[1]).resolve()
 sys.path.insert(0,str(q/'tree/compiler/m2/machine'));import a1_emit
 dest=q/'panel';dest.mkdir(exist_ok=True)
 for i in range(10):
  d=doc(i,True);raw=encode(d);c,m=a1_emit.emit(raw,'production');(dest/f'p{i}.json').write_bytes(raw);(dest/f'p{i}.c').write_bytes(c)
  d2=dict(d);d2.pop('program');(dest/f'p{i}.offer.json').write_bytes(encode(d2))
 print('10 emitted')
