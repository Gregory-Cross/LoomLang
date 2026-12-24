"""Frozen 200 case generator; independently derive expected outer value from scope."""
import json,sys,hashlib
def case(i):
 k=i%4;v=i%19;u=v if i%5==0 else (v+1+i%13)%37
 if i%5!=0 and u==v:u+=1
 x='x';z=x if u==v else 'z';ch='truth';tag=i%2
 pool={x:v};pool[z]=u;pool['c']=['case',ch,2,tag,z]
 b='b'+str(k);rule=i%2;site='r'+str(rule)
 ch='custom';count=k+2;tag=k;pool['c']=['case',ch,count,tag,z]
 arms=[[j,'br'+str(j)] for j in range(k+1)]
 fs={'L':['let',site,'out'],site:['case_of','subj',ch,arms,'els'],'subj':['literal','c'],'els':['literal',x],'out':['local','f.r'+str(rule)+'.'+b]}
 for j in range(k+1):fs['br'+str(j)]=['literal',z]
 rules=[]
 if rule:
  fs['dead']=['literal',z];rules.append(dict(patterns=[['con','truth',1,[]]],body='dead'))
 rules.append(dict(patterns=[['var',b]],body='L'))
 ds={'a':['local','d.p'],'call1':['call','f',['a']]}
 if i%3==0:
  ds['a2']=['local','d.p'];ds['call2']=['call','f',['a2']];ds['r']=['tuple',['call1','call2']];want='⟨'+str(v)+','+str(v)+'⟩'
 else:ds['r']=['let','call1','rbody'];ds['rbody']=['local','d.r'];want=v
 d=dict(batch='NAMES',start='name-'+str(i),context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool=pool,admissions={'h':x},offered=['h'],builtin_pool=[],grant={'W':200,'C':200},declarations=[[ch,count]],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='r',sites=ds),'f':dict(parameters=['p'],rules=rules,sites=fs)}),selection=['f','out',2 if i%3==0 and i%2==0 else 1])
 return d,want
for i in range(200):
 d,want=case(i);s=json.dumps(d,ensure_ascii=False,separators=(',',':'))
 print(json.dumps(dict(start=s,want=want),ensure_ascii=False,separators=(',',':')))
