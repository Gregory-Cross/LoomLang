from baselines import *
# f(n)= outer analysis of (if n>0 then identity(f(n-1)) else 0).  Identity is an ordinary call, recursion occurs as its operand.
d=base('depth-nested',{'d':tr(['p'],'r',r=['call','f',['a']],a=['local','d.p']),
 'f':tr(['n'],'outer',outer=['case_of','inner','order',[],'ret'],ret=['literal','zero'],
 inner=['case_of','cmp','order',[[2,'wrap']],'z'],cmp=['prim','compare',['x','zero']],x=['local','f.n'],zero=['literal','zero'],
 wrap=['call','g',['rec']],rec=['call','f',['minus']],minus=['prim','sub',['arg','one']],arg=['local','f.n'],one=['literal','one'],z=['literal','zero']),
 'g':tr(['p'],'r',r=['local','g.p'])})
for n in (62,63):
 d['start']='depth-nested-'+str(n);d['pool']['v']=n
 try:b=a1_emit.written(d);c,_=a1_emit.emit(b,'production'); (G/(d['start']+'.json')).write_bytes(b);(G/(d['start']+'.c')).write_bytes(c);print(d['start'],hashlib.sha256(c).hexdigest())
 except Exception as e:print('blocked',str(e))
