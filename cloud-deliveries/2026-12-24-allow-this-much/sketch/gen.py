import json
S={}
def site(k,v):S[k]=v;return k
F='abguvst';n=[0]
def loc(x):n[0]+=1;return site(f's{n[0]}',['local','check.'+x])
def lit(x):n[0]+=1;return site(f's{n[0]}',['literal',x])
def prim(k,o,l,r):return site(k,['prim',o,[l,r]])
no=lambda:lit('no')
def cond(k,l,r,then):
    c=prim(k+'Cmp','compare',l,r);return site(k,['case_of',c,'order',[[0,no()],[1,then],[2,no()]],None])
third=cond('largest',prim('sa','mul',loc('s'),loc('a')),prim('right','add',loc('g'),prim('tb','mul',loc('t'),loc('b'))),lit('yes'))
second=cond('intoB',loc('b'),prim('gv','mul',loc('g'),loc('v')),third)
first=cond('intoA',loc('a'),prim('gu','mul',loc('g'),loc('u')),second)
M={'go':['call','check',['f'+x for x in F]]}
for i,x in enumerate(F):M['f'+x]=['get','of'+x,'at'+x];M['of'+x]=['local','main.x'];M['at'+x]=['literal','n%d'%i]
prog={'entry':'main','definitions':{'main':{'parameters':['x'],'root':'go','sites':M},'check':{'parameters':list(F),'root':first,'sites':S}}}
pool={'n%d'%i:i for i in range(7)};pool.update(empty=['tuple',[]],no=['case','truth',2,0,'empty'],yes=['case','truth',2,1,'empty'])
def start(data,W=100000,C=100000):
    p=dict(pool);by={v:k for k,v in p.items() if type(v)is int};names=[]
    for i,v in enumerate(data):
        if v not in by:by[v]='d%d'%i;p['d%d'%i]=v
        names.append(by[v])
    p['input']=['tuple',names]
    return {'batch':'sketch','start':'gcd','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},
     'pool':p,'admissions':{'input':'input'},'offered':['input'],'grant':{'W':W,'C':C},'declarations':[],'builtin_pool':[],'selection':['main','go',1],'program':prog}
if __name__=='__main__':
    import sys;out=sys.argv[1]
    for name,d in(('yes',[1071,462,21,51,22,19,44]),('no',[1071,462,7,153,66,19,44])):
        json.dump(start(d),open(f'{out}/{name}.json','w'),indent=1)
