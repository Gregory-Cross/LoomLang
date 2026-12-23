import json,copy,pathlib
p=pathlib.Path('delivery/examples');items=[]
def add(key,n,q,e,expected):
 x={'question':q,'evidence':e};f=p/(key+'.json');f.write_text(json.dumps(x,indent=2)+'\n');items.append(dict(key=key,checker=n,expect=expected))
def yesno(key,n,q,e,badq=None,bade=None):
 add(key,n,q,e,'SHOWN');add(key+'-false',n,badq or copy.deepcopy(q),bade if bade is not None else copy.deepcopy(e),'NOT_SHOWN')
yesno('01-prime','prime',{'n':2,'claim':'prime'},{'proof':{'leaf':True}},badq={'n':4,'claim':'prime'})
yesno('01-composite','prime',{'n':9,'claim':'composite'},{'factors':[3,3]},badq={'n':11,'claim':'composite'})
q={'n':2,'s':1,'t':2,'edges':[[1,2,2]],'claim':'distance','distance':2};e={'S':[1,1],'T':[1,1],'P':[0,2],'path':[1]}
# false distance with valid evidence for a different asserted distance gives UNKNOWN not NOT_SHOWN, since actual result tag differs.
add('02-distance','shortest',q,e,'SHOWN');add('02-distance-false','shortest',dict(q,distance=3),dict(e,P=[0,3]),'NOT_SHOWN');add('02-binding','shortest',dict(q,distance=3),e,'UNKNOWN')
yesno('02-no-path','shortest',{'n':2,'s':1,'t':2,'edges':[],'claim':'no-path'},{'S':[1,0]},badq={'n':2,'s':1,'t':2,'edges':[[1,2,1]],'claim':'no-path'})
yesno('02-unbounded','shortest',{'n':1,'s':1,'t':1,'edges':[[1,1,-1]],'claim':'unbounded'},{'v':1,'prefix':[],'cycle':[1],'suffix':[]},badq={'n':1,'s':1,'t':1,'edges':[[1,1,0]],'claim':'unbounded'})
yesno('03-pell','pell',{'d':2,'claim':'plus','x':3,'y':2},{'a0':1,'period':[[1,1,2]]},badq={'d':2,'claim':'plus','x':17,'y':12})
yesno('03-minus','pell',{'d':2,'claim':'minus','x':1,'y':1},{'a0':1,'period':[[1,1,2]]},badq={'d':2,'claim':'minus','x':3,'y':2})
yesno('03-no-minus','pell',{'d':3,'claim':'no-minus'},{'a0':1,'period':[[1,2,1],[1,1,2]]},badq={'d':2,'claim':'no-minus'})
q={'m':1,'n':1,'A':[[2]],'D':[[2]],'claim':'smith'};e={'U':[[1]],'Ui':[[1]],'V':[[1]],'Vi':[[1]],'B':[[2]],'q':[]}
yesno('04-smith','matrix',q,e,badq=dict(q,D=[[3]]))
q={'m':1,'n':1,'A':[[2]],'b':[1],'claim':'infeasible'};e={'y':[1],'g':2,'q':[1],'t':0,'r':1}
yesno('04-obstruction','matrix',q,e,badq=dict(q,b=[2]))
q={'n':3,'edges':[[0,1],[1,2],[2,0]],'claim':'planar'}
e={'rotations':[[0,5],[1,2],[3,4]],'darts':[[0,0,0,0,1],[1,0,1,0,0],[1,1,0,1,3],[2,0,1,2,2],[2,1,0,2,5],[0,1,1,1,4]],'faces':[[0,2,4],[1,5,3]],'forest':[[0,0,3],[0,1,0],[0,1,2]]}
yesno('05-planar','planarity',q,e,bade=dict(e,faces=[[0,2],[1,5,3]]))
edges=[[i,j] for i in range(3) for j in range(3,6)];q={'n':6,'edges':edges,'claim':'K33'};e={'branches':list(range(6)),'paths':[[edge,[i]] for i,edge in enumerate(edges)],'owners':[[1,i] for i in range(6)]}
yesno('05-k33','planarity',q,e,bade=dict(e,paths=e['paths'][:-1]))
yesno('06-eisenstein','polynomial',{'coefficients':[2,0,1],'claim':'eisenstein'},{'prime':2,'shift':0},badq={'coefficients':[-1,0,1],'claim':'eisenstein'})
yesno('06-factor','polynomial',{'coefficients':[-1,0,1],'claim':'factor'},{'a':[-1,1],'b':[1,1]},badq={'coefficients':[1,0,1],'claim':'factor'})
yesno('06-mod','polynomial',{'coefficients':[1,1,1],'claim':'mod'},{'rows':[{'prime':2,'factors':[[1,1,1]]}]},badq={'coefficients':[-1,0,1],'claim':'mod'})
q={'n':3,'G':[[1,1,1]],'d':3,'claim':'plain'};e={'witness':[[1],[1,1,1]],'lower':[[0,0,0],[1,1,1]]}
yesno('07-code','code',q,e,badq=dict(q,d=4))
yesno('07-code-too-large','code',dict(q,d=4,claim='too-large'),dict(e,lower=[]),badq=dict(q,d=3,claim='too-large'))
yesno('07-code-zero','code',{'n':1,'G':[[0]],'d':0,'claim':'zero'},{'witness':[],'lower':[]},badq={'n':1,'G':[[1]],'d':0,'claim':'zero'})
# repetition3: parity H rows[1,0,1],[0,1,1] gives syndromes row-order binary 2,1,3. verify exact row packing order from 0363 proof.
q={'n':3,'G':[[1,1,1]],'d':3,'claim':'strong'}
e={'witness':[[1],[1,1,1]],'lower':[[[1,0,1],[0,1,1]],1,1,[[[],0,0],[[0],2,2],[[1],1,1],[[2],3,3]],[0,2,1,3]]}
yesno('07-code-strong','code',q,e,bade=dict(e,lower=[*e['lower'][:-1],[0,1,2,3]]))
# Extension repetition3→repetition4, all weights divisible by4; t=0,H empty, q=4
q={'n':3,'G':[[1,1,1]],'d':3,'claim':'extension'}
e={'witness':[[1],[1,1,1]],'lower':[[[1,1,1,1]],[[],4,0,[[[],0,0]],[0]]]}
yesno('07-code-extension','code',q,e,bade=dict(e,lower=[[[1,1,1,0]],e['lower'][1]]))
q={'A':[[0,1],[1,0]],'B':[[0,1],[1,0]],'claim':'iso','method':'full'}
g={'inverse':[0,1],'generators':[],'words':[]};e={'A':g,'B':g,'certificate':[0,1]}
yesno('08-group','groups',q,e,bade=dict(e,certificate=[1,0]))
A=[[(i+j)%4 for j in range(4)]for i in range(4)];B=[[i^j for j in range(4)]for i in range(4)]
q={'A':A,'B':B,'claim':'noniso','method':'full'};e={'A':{'inverse':[0,3,2,1],'generators':[],'words':[]},'B':{'inverse':[0,1,2,3],'generators':[],'words':[]},'certificate':[2,1,3]}
yesno('08-noniso','groups',q,e,bade=dict(e,certificate=[2,2,3]))
q={'A':[[0,1],[1,0]],'B':[[0,1],[1,0]],'claim':'iso','method':'generators'};g={'inverse':[0,1],'generators':[1],'words':[[0,0,0],[1,0,0]]}
yesno('08-generated','groups',q,{'A':g,'B':g,'certificate':[0,1]},bade={'A':g,'B':g,'certificate':[0,0]})
(p.parent/'PANEL.json').write_text(json.dumps(items,indent=2)+'\n')
