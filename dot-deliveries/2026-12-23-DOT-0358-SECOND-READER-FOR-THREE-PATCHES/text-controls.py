import pathlib,json,copy
p=pathlib.Path(__file__).parent
template=json.load(open(p/'controls.json'))[0]
def make(start,sites,root='r',pool=None,admitted='two',defs=None,L=999,W=1000,C=1000):
 d=copy.deepcopy(template);d['start']=start
 d['pool']=pool or d['pool'];d['admissions']={'input':admitted}
 d['program']['definitions']={'main':{'parameters':['p'],'root':root,'sites':sites},**(defs or {})}
 d['grant']={'W':W,'C':C,'L':L}; return d
pool=copy.deepcopy(template['pool']); pool.update({'wrap1':['case','option',2,1,'none'],'wrap2':['case','option',2,1,'wrap1']})
g={'parameters':['p'],'root':'r','sites':{'r':['case_of','s','option',[[0,'z'],[1,'w']],None],'s':['local','g.p'],'z':['literal','none'],'w':['case_of','c','option',[[0,'v'],[1,'q']],None],'c':['call','g',['x']],'x':['local','g.r.b1'],'v':['literal','none'],'q':['literal','none']}}
docs=[make('nested-visits',{'r':['call','g',['x']],'x':['local','main.p']},pool=pool,admitted='wrap2',defs={'g':g})]
analysis={'a':['case_of','x','option',[[0,'y']],'z'],'x':['local','main.p'],'y':['literal','two'],'z':['literal','one']}
docs.append(make('B14-direct',{'r':['prim','add',['a','b']],'b':['literal','two'],**analysis},admitted='none'))
f={'parameters':['p'],'root':'a','sites':{**analysis,'x':['local','f.p']}}
docs.append(make('B14-through-call',{'r':['prim','add',['a','b']],'a':['call','f',['x']],'x':['local','main.p'],'b':['literal','two']},admitted='none',defs={'f':f}))
docs.append(make('tuple-shared',{'r':['tuple',['a','a']],'a':['literal','two']}))
docs.append(make('prim-shared',{'r':['prim','add',['a','a']],'a':['literal','two']}))
docs.append(make('disconnected',{'r':['literal','two'],'a':['literal','one']}))
pool=copy.deepcopy(template['pool']);pool['bad']=['case','option',3,0,'empty']
docs.append(make('bad-unrooted',{'r':['local','main.p']},pool=pool))
docs.append(make('bad-rooted',{'r':['literal','bad']},pool=pool))
docs.append(make('else-release',{'r':['case_of','s','option',[[1,'b']],'e'],'s':['case','option',0,'t'],'t':['tuple',['x']],'x':['local','main.p'],'b':['literal','one'],'e':['tuple',['y']],'y':['local','main.p']},L=8))
docs.append(make('call-unmatched',{'r':['call','f',['a']],'a':['literal','two']},defs={'f':{'parameters':['p'],'sites':{'r':['literal','one']},'rules':[{'patterns':[['con','option',0,[]]],'body':'r'}]}}))
docs.append(make('construction-priority',{'r':['prim','add',['a','b']],'a':['local','main.p'],'b':['local','main.p']},L=4,C=2))
(p/'textcases.json').write_text(json.dumps(docs,separators=(',',':'))+'\n')
