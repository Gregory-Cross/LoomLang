import pathlib,sys,json,fcntl
p=pathlib.Path(__file__).with_name('panel.py').resolve();s=p.read_text();ns={'__file__':str(p)};exec(s[:s.index("check=load('peer468'")],ns)
globals().update(ns); peercheck=load('peer468',peer);t,n,b,c,g,o,r=panel[0];basegood=g; ns['basegood']=g; units,_=bundle(b,'production',None,0);_,offer,_=prepare(b,o);orig=units['m1_records.c']
a,bline,c1= b'N(ordinal);',b'P(",\\"kind\\":\\"public-projection\\",\\"observer\\":"); S(o->observer);',b'amount(l,r->sample_cost,false);'
# observer string is inside larger literal; replace exact suffix only in public projection
bline=b'P(",\\"kind\\":\\"public-projection\\",\\"observer\\":"); S(o->observer);'
changes=[('ordinal',a,b'N(ordinal+1);'),('observer',bline,bline.replace(b'S(o->observer);',b'S("ordinary");')),('debit',c1,b'P("null");')]
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 if not (W/'ref/evaluator').exists():build()
 ca,img=comp(g,units);assert ca['exit']==0
 ga,gr=command([str(img)],img.parent,8,offer,True)
 d=json.loads(b);ra,rr=command([str(W/'ref/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],W,8,b)
 assert rr==gr and complete(ra,rr) and complete(ga,gr)
 f=img.parent/'m1_records.c';obj=img.parent/'m1_records.o'
 for name,old,new in changes:
  row=dict(name=name,original_count=orig.count(old),checker=peercheck.check(d,g))
  try:
   assert orig.count(old)==1
   f.write_bytes(orig.replace(old,new,1))
   row['compile_record'],_=command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','-c',f.name,'-o',obj.name],img.parent,45)
   assert row['compile_record']['exit']==0
   row['link'],_=command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','program.c',*[x.name for x in sorted(img.parent.glob('*.o'))],'-o','image'],img.parent,10)
   assert row['link']['exit']==0
   ma,mr=command([str(img)],img.parent,8,offer,True);row.update(run=ma,complete=complete(ma,mr),equal=mr==rr,firstdiff=firstdiff(rr,mr))
  except Exception as e:row['error']=str(e)
  print(json.dumps(row),flush=True)
 f.write_bytes(orig);command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','-c',f.name,'-o',obj.name],img.parent,45)
finally:fcntl.flock(lock,fcntl.LOCK_UN)
