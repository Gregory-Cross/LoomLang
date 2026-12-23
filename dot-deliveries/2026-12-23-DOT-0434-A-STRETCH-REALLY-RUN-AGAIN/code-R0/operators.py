from base_model import *

class Operators(Run):
 def apply(self,d,o,a,frame,values,ready,target,t,x):
  if target:
   f=self.defs[target];self.act+=1;na=self.act
   source=dict(target=target,child_sites=children,formals=[target+'.'+p for p in f['parameters']])
   bindings=[dict(binder=b,bound_by_commit=self.n+1,reference=v.r) for b,v in zip(source['formals'],values)]
   try:p=self.event(d,o,a,t,source,1,0,dict(activation=na,definition=target,bindings=bindings),q=dict(prepayment=ready))
   except Stop as z:
    if 'rules'in f and z.s.get('phase')=='WorkCheck':self.struct(d,o,a,'rule-selection',visit=self.vis[d,o],target=target,phase='WorkCheck',ready_arguments=ready,selection='unreached')
    raise
   e={b['binder']:(v,b) for b,v in zip(bindings,values)}
   if 'root'in f:b=f['root']
   else:
    rejected=[];matched=False
    for ri,r in enumerate(f['rules']):
     sub=[];access=[]
     def match(pat,v,pos,depth):
      base=dict(phase='RuleSelection',parameter_position=pos,payload_depth=depth,reference=v.r)
      if pat[0]=='var':
       arg=ready[pos-1];sub.append(dict(binder=target+'.r'+str(ri)+'.'+pat[1],reference=v.r,rule=ri,parameter_position=pos,payload_depth=depth,activation=na,bound_at_prefix=self.n,argument_reference=arg['reference'],argument_paid_event=arg['paid_event'],**({'argument_origin':arg['origin']} if 'origin'in arg else {})));return None
      access.append(dict(access='pattern-header',header=v.h,**base))
      if v.h['kind']!='case':return dict(reason='non-case',payload_depth=depth)
      ex=[pat[1],self.choices[pat[1]],pat[2]];obs=[v.h['choice'],v.h['count'],v.h['alternative']]
      if ex!=obs:return dict(reason='different-tag',payload_depth=depth,expected=ex,observed=obs)
      u=v.s[0];access.append(dict(access='pattern-payload-reference',obtained_reference=u.r,**base))
      if pat[3]:return match(pat[3][0],u,pos,depth+1)
      access.append(dict(access='empty-payload-header',phase='RuleSelection',parameter_position=pos,payload_depth=depth+1,reference=u.r,header=u.h))
      if u.h!=dict(kind='tuple',arity=0):return dict(reason='non-empty-payload',payload_depth=depth+1)
     for i,(pat,v) in enumerate(zip(r['patterns'],values),1):
      failure=match(pat,v,i,0)
      if failure:rejected.append(dict(rule=ri,failing_position=i,accesses=access,discarded_bindings=sub,failure=failure));break
     else:
      matched=True;b=r['body'];selected=dict(rule=ri,body=site(target,b),accesses=access,substitution=sub)
      def find(v,ref):
       if v.r==ref:return v
       for u in v.s:
        z=find(u,ref)
        if z:return z
      e={s['binder']:(find(values[s['parameter_position']-1],s['reference']),s) for s in sub};break
    common=dict(visit=self.vis[d,o],target=target,phase='RuleSelection',ready_arguments=ready,callee_activation=na,call_commit_ordinal=self.n,rejected=rejected)
    if matched:self.struct(d,o,a,'rule-selection',**common,selection='matched',selected=selected)
    else:
     self.struct(d,o,a,'rule-selection',**common,selection='unmatched',failure=dict(definition=target,argument_references=[v.r for v in values],held=[]));raise Stop(None,(target,values))
   self.jobs.append(dict(k="return_call",paid=p));self.jobs.append(dict(k="eval",d=target,o=b,a=na,env=e));return
  src=dict(operands=frame['completed']);q={}; arith=None;pair=False;primitive=None;position=None
  def formed(v):
   v.r=['formed',self.form+1];return v
  if t in ('tuple','case'):
   q=dict(arity=len(values),contribution_reads=frame['contribution_reads'])
   if t=='tuple':v=formed(tup(None,values));c=len(values)+1;w=sum(v.contribution() for v in values)+c
   else:ch=x[1];j=x[2];v=formed(case(None,ch,self.choices[ch],j,values[0]));w=values[0].contribution()+2;c=2;src.update(choice=ch,count=self.choices[ch],alternative=j)
   stage=dict(header=v.h,slots=[s.r for s in v.s],reference=v.r);pair=True
  else:
   q['operand_headers']=[dict(access='operand-header',phase='Quote',position=i,reference=v.r,contribution=v.contribution(),kind=v.h['kind'],**({'width':bits(v.n)} if v.n is not None else {'arity':len(v.s)} if t=='length' and v.h['kind']=='tuple' else {})) for i,v in enumerate(values,1)]
   h=[v.contribution() for v in values];k=[v.h['kind'] for v in values]
   if t=='length':
    if k[0]=='tuple':
     j=len(values[0].s);v=formed(number(None,j));c=bits(j);w=1+c;pair=True;stage=dict(route='tuple',result_source=dict(kind='arity',reference=v.r),arity=j,width=c,reference=v.r,accesses=[])
    else:v=self.none;w=h[0]+1;c=0;stage=dict(route='wrong-kind',result_source=dict(kind='admitted-none',reference=v.r),reference=v.r,accesses=[])
   elif t=='get':
    u,i=values;j=len(u.s)
    if k==['tuple','natural']:
     inside=i.n<j;w=2+bits(i.n) if inside else sum(h)+1;c=0;v=u.s[i.n] if inside else self.none
     position=dict(phase='PositionCheck',arity=j,tuple=u.r,index=i.r,in_range=inside,accesses=[dict(access='index-value',phase='PositionCheck',position=2,reference=i.r,value=i.n)] if j and bits(i.n)<=bits(j) else [])
     route='in-range' if inside else 'out-of-range';kind='field-slot' if inside else 'admitted-none';access=[dict(access='field-slot',phase='Stage',position=1,index=i.n,reference=u.r,obtained_reference=v.r)] if inside else []
    else:w=sum(h)+1;c=0;v=self.none;route='wrong-kind';kind='admitted-none';access=[]
    stage=dict(route=route,result_source=dict(kind=kind,reference=v.r),reference=v.r,accesses=access)
   elif k!=['natural','natural']:
    v=self.none;w=sum(h)+1;c=0;key='b8_price' if t=='compare' else 'wrong_kind_'+t+'_price';q[key]=dict(route='wrong-kind',contributions=h,alpha=sum(h),R=0,T=0,gamma=1)
    stage=dict(construction=0,reference=v.r);primitive=dict(position_check='unreached',route='wrong-kind',result_source=dict(kind='admitted-none',reference=v.r))
   else:
    left,right=values;aa,bb=h;m=max(h);p=bits(2*(aa+bb+2));T=4*p
    def digit(i,j):return dict(position=j,index=i,digit=(values[j-1].n>>i)&1,reference=values[j-1].r)
    if t=='compare':
     gamma=1 if aa!=bb else 1+2*m;w=aa+bb+3+T+gamma;c=2;pair=True
     q['b8_price']=dict(route='natural-compare',a=aa,b=bb,m=m,p=p,alpha=aa+bb,R=3,T=T,gamma=gamma)
     j=0 if left.n<right.n else 1 if left.n==right.n else 2;v=formed(case(None,'order',3,j,self.empty))
     if aa!=bb:ow=dict(method='width',widths=h,digit_reads=[])
     else:
      reads=[];diff=None
      for i in range(m-1,-1,-1):
       ds=[dict(digit(i,j),sweep='compare') for j in (1,2)];reads+=ds
       if ds[0]['digit']!=ds[1]['digit']:diff=i;break
      ow=dict(method='digits',first_difference=diff,digit_reads=reads)
     stage=dict(header=v.h,slots=[self.empty.r],reference=v.r,construction=2,payload_source=dict(kind='admitted-empty-tuple',reference=self.empty.r),order_witness=ow)
     primitive=dict(route='natural-compare',result_source=dict(kind='order-case',reference=v.r))
    else:
     R=m+1 if t=='add' else aa;w=aa+bb+R+T+2*(m+1);n=left.n+right.n if t=='add' else max(0,left.n-right.n);v=formed(number(None,n));c=bits(n)
     q['natural_'+t+'_price']=dict(left_width=aa,right_width=bb,m=m,p=p,T=T,R=R,work=w)
     reads=[digit(i,j) for i in range(m) for j in (1,2) if i<h[j-1]]
     if t=='add':S=[aa+1] if aa==bb and aa>=2 else [m,m+1];kind='set'
     else:
      S=([1] if aa<bb else list(range(1,max(1,aa-1)+1)) if aa==bb else list(range(1,aa+1)) if aa==bb+1 else [aa-1,aa]);kind='set' if aa>=bb+2 else 'interval'
     D=sorted(set(max(0,b-self.av[1]) for b in S))
     def series(s):return dict(kind=kind,members=s) if kind=='set' else dict(kind=kind,lower=min(s),upper=max(s))
     ev=dict(classification='sufficient' if max(D)==0 else 'short' if min(D)>0 else 'undetermined',minimum=min(D),exact_width=S[0] if len(S)==1 else None,exact_deficit=D[0] if len(D)==1 else None,possible_widths=series(S),deficit_image=series(D),symbolic_deficit=dict(**site(d,o),visit=self.vis[d,o]+1,C=self.av[1],operands=[v.r for v in values],profile=self.profile,price_row=t,expression='max(0,bits(left+right)-C)' if t=='add' else 'max(0,bits(max(left-right,0))-C)'))
     arith=(reads,(S,D,ev));stage=dict(natural=n,width=c,binary_digits=bin(n)[2:],reference=v.r,accesses=[dict(access='natural-payload',phase='Stage',position=j,reference=u.r) for j,u in enumerate(values,1)])
     primitive=dict(position_check='unreached',route='natural-'+t,result_source=dict(kind='constructed-sum' if t=='add' else 'constructed-difference',reference=v.r))
  p=self.event(d,o,a,t,src,w,c,stage,q=q,arith=arith,pair=pair,primitive=primitive,position=position)
  if v.r==['formed',self.form+1]:self.form+=1
  self.result=[v,p,p]
