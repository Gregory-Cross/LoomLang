"""Hand-priced discriminating reach cases. Expected observations are frozen before native."""
import copy,json,hashlib,sys
from pathlib import Path
from lister import doc
P=Path(__file__).resolve().parent
def f(sites,root='r',params=('p',)):return {'parameters':list(params),'root':root,'sites':sites}
def rule(sites,heads,params=('p',)):return {'parameters':list(params),'rules':[{'patterns':p,'body':b}for p,b in heads],'sites':sites}
def L(x):return ['literal',x]
def R(x):return ['local',x]
def K(c,j,s):return ['case',c,j,s]
def A(s,c,arms,e):return ['case_of',s,c,arms,e]
def C(d,*xs):return ['call',d,list(xs)]
def ev(s,k,w=1,c=0,a=1):return [s,k,w,c,a]
E=ev('main.entry','entry',a=None)
def m(s,k,w=1,c=0):return ev('main.'+s,k,w,c)
def v(s,k,w=1,c=0,a=2):return ev('f.'+s,k,w,c,a)
def b(x):return max(1,x.bit_length())
def add(x,y):
 a,z=b(x),b(y);return a+z+3*(max(a,z)+1)+4*b(2*(a+z+2)),b(x+y)
def sub(x,y):
 a,z=b(x),b(y);return a+z+a+4*b(2*(a+z+2))+2*(max(a,z)+1),b(max(0,x-y))
def cmp(x,y):
 a,z=b(x),b(y);return a+z+4+4*b(2*(a+z+2))+(2*max(a,z)if a==z else 0),2
PANEL=[]
def make(key,main,events,result,*,defs=None,pool=None,decl=None,select=None,grant=None,schedule=None,struct=None,flags=None,tag='return',special=None):
 d=doc(('var',0),key);d['batch']='dot0400-reach';d['program']['definitions']={'main':main,**(defs or{})}
 if pool:d['pool'].update(pool)
 if decl is not None:d['declarations']=decl
 if select:d['selection']=select
 if grant:d['grant']=grant
 if schedule:d['context']['schedule']=schedule
 d['context']['program']=key
 expected={'class':'run','events':events,'terminal':{('result'if tag=='return'else tag):result},'struct':struct or [],'flags':flags or [],'special':special or {}}
 PANEL.append({'key':key,'doc':d,'expected':expected})
def simple(key,root,sites,events,result,**kw):make(key,f(sites,root),[E]+events,result,**kw)
simple('literal-none','r',{'r':L('none')},[m('r','literal')],'option.0(⟨⟩)')
simple('carry-bit4','r',{'r':['prim','add',['a','z']],'a':L('fifteen'),'z':L('one')},[m('a','literal'),m('z','literal'),m('r','add',*add(15,1))],16,pool={'fifteen':15})
simple('tuple-three','r',{'r':['tuple',['a','b','c']],'a':L('two'),'b':L('one'),'c':L('z')},[m('a','literal'),m('b','literal'),m('c','literal'),m('r','tuple',8,4)],'⟨2,1,0⟩')
simple('pool-tuple','r',{'r':['length','a'],'a':L('pair')},[m('a','literal'),m('r','length',3,2)],2,pool={'pair':['tuple',['two','one']]})
simple('get-second','r',{'r':['get','t','i'],'t':['tuple',['a','b']],'a':L('z'),'b':L('one'),'i':L('one')},[m('a','literal'),m('b','literal'),m('t','tuple',5,3),m('i','literal'),m('r','get',3,0)],1,select=['main','r',1],flags=['get-second'])
simple('truth-case','r',{'r':K('truth',1,'a'),'a':L('empty')},[m('a','literal'),m('r','case',3,2)],'truth.1(⟨⟩)')
simple('second-choice','r',{'r':K('d',0,'a'),'a':L('one')},[m('a','literal'),m('r','case',3,2)],'d.0(1)',decl=[['c',2],['d',1]])
base={'q':K('c',1,'a'),'a':L('two'),'x':R('main.r.b0'),'y':L('one'),'z':L('z')}
simple('branch-reversed','r',{'r':A('q','c',[[1,'x'],[0,'y']],'z'),**base},[m('a','literal'),m('q','case',4,2),m('x','local')],2,struct=[['main.r','analysis-enter',None],['main.r','analysis-select','branch:0']],flags=['branch-bound-prefix-3'])
simple('else-one-branch','r',{'r':A('q','c',[[0,'x']],'y'),**{k:base[k]for k in ('q','a','x','y')}},[m('a','literal'),m('q','case',4,2),m('y','literal')],1,struct=[['main.r','analysis-enter',None],['main.r','analysis-select','else']])
simple('else-only','r',{'r':A('q','c',[],'y'),**{k:base[k]for k in ('q','a','y')}},[m('a','literal'),m('q','case',4,2),m('y','literal')],1,struct=[['main.r','analysis-enter',None],['main.r','analysis-select','else']])
simple('unreached-selection','r',{'r':A('q','c',[[1,'x'],[0,'y']],None),**{k:base[k]for k in ('q','a','x','y')}},[m('a','literal'),m('q','case',4,2),m('x','local')],2,select=['main','y',1],struct=[['main.r','analysis-enter',None],['main.r','analysis-select','branch:0']])
simple('builtin-analysis','r',{'r':A('q','option',[[0,'x'],[1,'y']],None),'q':L('none'),'x':R('main.r.b0'),'y':L('two')},[m('q','literal'),m('x','local')],'⟨⟩',struct=[['main.r','analysis-enter',None],['main.r','analysis-select','branch:0']])
simple('call-of-call','r',{'r':C('f','q'),'q':C('f','a'),'a':L('two')},[m('a','literal'),m('q','call'),v('r','local'),m('r','call'),v('r','local',a=3)],2,defs={'f':f({'r':R('f.p')})},flags=['activation-3'])
simple('multiargument','r',{'r':C('f','a','b'),'a':L('one'),'b':L('two')},[m('a','literal'),m('b','literal'),m('r','call'),v('a','local'),v('b','local'),v('r','tuple',6,3)],'⟨1,2⟩',defs={'f':f({'r':['tuple',['a','b']],'a':R('f.p'),'b':R('f.q')},params=('p','q'))})
simple('call-in-operand','r',{'r':['prim','add',['q','b']],'q':C('f','a'),'a':L('one'),'b':L('two')},[m('a','literal'),m('q','call'),v('r','local'),m('b','literal'),m('r','add',*add(1,2))],3,defs={'f':f({'r':R('f.p')})})
simple('long-callee','r',{'r':C('f','a'),'a':L('two')},[m('a','literal'),m('r','call'),v('a','local'),v('u','local'),v('z','literal'),v('b','tuple',6,3)],'⟨2,1⟩',defs={'f':f({'r':['let','a','b'],'a':R('f.p'),'b':['tuple',['u','z']],'u':R('f.r'),'z':L('one')})},struct=[['f.r','let-extension',None]])
simple('tail-self','r',{'r':C('f','q'),'q':K('c',0,'a'),'a':L('one')},[m('a','literal'),m('q','case',3,2),m('r','call'),v('p','local'),v('x','local'),v('q','case',3,2),v('u','call'),v('p','local',a=3),v('y','local',a=3)],1,defs={'f':f({'r':A('p','c',[[0,'u'],[1,'y']],None),'p':R('f.p'),'u':C('f','q'),'q':K('c',1,'x'),'x':R('f.r.b0'),'y':R('f.r.b1')},params=('p0',))},struct=[['f.r','analysis-enter',None],['f.r','analysis-select','branch:0'],['f.r','analysis-enter',None],['f.r','analysis-select','branch:1']],flags=['activation-3'])
# fix f parameter distinct from own site
PANEL[-1]['doc']['program']['definitions']['f']['sites']['p']=R('f.p0')
simple('ruled-self','r',{'r':C('f','q'),'q':K('c',0,'a'),'a':L('one')},[m('a','literal'),m('q','case',3,2),m('r','call'),v('x','local'),v('q','case',3,2),v('u','call'),v('y','local',a=3)],1,defs={'f':rule({'x':R('f.r0.x'),'q':K('c',1,'x'),'u':C('f','q'),'y':R('f.r1.y')},[([['con','c',0,[['var','x']]]],'u'),([['con','c',1,[['var','y']]]],'y')])},struct=[['main.r','rule-selection','matched'],['f.u','rule-selection','matched']])
simple('nested-head','r',{'r':C('f','outer'),'outer':K('c',0,'inner'),'inner':K('c',1,'a'),'a':L('two')},[m('a','literal'),m('inner','case',4,2),m('outer','case',3,2),m('r','call'),v('x','local')],2,defs={'f':rule({'x':R('f.r0.x')},[([['con','c',0,[['con','c',1,[['var','x']]]]]],'x')])},struct=[['main.r','rule-selection','matched']],flags=['rule-bound-prefix-5','nested-head'])
simple('empty-head-nonempty-payload','r',{'r':C('f','q'),'q':K('c',0,'a'),'a':L('two')},[m('a','literal'),m('q','case',4,2),m('r','call'),v('y','literal')],1,defs={'f':rule({'x':L('z'),'y':L('one')},[([['con','c',0,[]]],'x'),([['var','x']],'y')])},struct=[['main.r','rule-selection','matched']],flags=['head-rejected'])
unmatch=rule({'x':R('f.r0.x')},[([['con','c',0,[['var','x']]]],'x')])
simple('unmatched-in-operand','r',{'r':['prim','add',['q','b']],'q':C('f','a'),'a':L('two'),'b':L('one')},[m('a','literal'),m('q','call')],{'held':[],'payload':{'definition':'f','arguments':[2]}},defs={'f':unmatch},tag='failure',struct=[['main.q','rule-selection','unmatched']])
bare=f({'r':A('a','c',[[0,'b']],'c'),'a':R('f.p'),'b':L('one'),'c':L('z')})
simple('bare-none-callee-operand','r',{'r':['prim','add',['q','b']],'q':C('f','a'),'a':L('two'),'b':L('one')},[m('a','literal'),m('q','call'),v('a','local'),m('b','literal'),m('r','add',3,0)],'option.0(⟨⟩)',defs={'f':bare},struct=[['f.r','analysis-enter',None],['f.r','analysis-select','Q-CaseNone']],flags=['bare-none-call-producer'])
simple('bare-none-callee-argument','r',{'r':C('g','q'),'q':C('f','a'),'a':L('two')},[m('a','literal'),m('q','call'),v('a','local'),m('r','call'),ev('g.r','local',a=3)],'option.0(⟨⟩)',defs={'f':bare,'g':f({'r':R('g.p')})},struct=[['f.r','analysis-enter',None],['f.r','analysis-select','Q-CaseNone']],flags=['bare-none-call-producer'])
simple('inner-selected','r',{'r':['length','a'],'a':L('one')},[m('a','literal'),m('r','length',2,0)],'option.0(⟨⟩)',select=['main','a',1])
simple('input-other','r',{'r':R('main.p')},[m('r','local')],63,pool={'other':63});PANEL[-1]['doc']['admissions']['h']='other'
simple('zero-choice','r',{'r':A('a','d',[],None),'a':L('one')},[m('a','literal')],'option.0(⟨⟩)',decl=[['d',0]],struct=[['main.r','analysis-enter',None],['main.r','analysis-select','Q-CaseNone']])
simple('compare-high-to-low','r',{'r':['prim','compare',['a','b']],'a':L('five'),'b':L('six')},[m('a','literal'),m('b','literal'),m('r','compare',*cmp(5,6))],'order.0(⟨⟩)',pool={'five':5,'six':6},flags=['compare-digits'])
simple('two-equal-formations','r',{'r':['tuple',['a','b']],'a':['tuple',[]],'b':['tuple',[]]},[m('a','tuple',1,1),m('b','tuple',1,1),m('r','tuple',5,3)],'⟨⟨⟩,⟨⟩⟩',flags=['old-interned-equal','new-fresh-names-not-native'])
# Specific short grants and host phases; preserve predicted reached but unpaid row separately.
simple('rule-unreached-work','r',{'r':C('f','a'),'a':L('two')},[m('a','literal')],{'axis':'work'},defs={'f':unmatch},grant={'W':2,'C':0},tag='stop',special={'unpaid':['main.r','call',[1,0],[1,0]],'unreached':True})
simple('sub-work-unknown-C','r',{'r':['prim','sub',['a','b']],'a':L('seven'),'b':L('two')},[m('a','literal'),m('b','literal')],{'axis':'work'},pool={'seven':7},grant={'W':3+sub(7,2)[0]-1,'C':1},tag='stop',special={'unpaid':['main.r','sub',[sub(7,2)[0],None],[1,None]]})
simple('get-hold','r',{'r':['get','t','i'],'t':['tuple',['a','b']],'a':L('z'),'b':L('one'),'i':L('one')},[m('a','literal'),m('b','literal'),m('t','tuple',5,3),m('i','literal')],{'cause':'test'},tag='stop',select=['main','r',1],schedule={'selection':['main','r',1],'after':'hold','cause':'test'},special={'unpaid':['main.r','get',[3,0],[0,0]],'released':[3,0]})
simple('nested-subject-cut','r',{'r':A('q','c',[[0,'x']],'y'),'q':A('a','c',[[0,'b']],'c'),'a':K('c',0,'l'),'l':L('one'),'b':K('c',0,'z'),'z':L('two'),'c':L('one'),'x':R('main.r.b0'),'y':L('z')},[],{'cause':'test'},tag='stop',select=['main','l',1],schedule={'selection':['main','l',1],'after':'before-quote','cause':'test'},struct=[['main.r','analysis-enter',None],['main.q','analysis-enter',None],['main.q','analysis-subject-cut',None],['main.r','analysis-subject-cut',None]],special={'unpaid':['main.l','literal',None,None]})
simple('host-commit','r',{'r':['tuple',['a']],'a':L('one')},[m('a','literal')],{'cause':'test'},tag='stop',select=['main','a',1],schedule={'selection':['main','a',1],'after':'commit','cause':'test'})
# Grounds: use valid topology; independently predict current listed cause and diagnostic class.
def ground(key,change,cause,obs='both'):
 d=doc(('var',0),key);d['batch']='dot0400-reach';change(d);PANEL.append({'key':key,'doc':d,'observers':['linked-exact']if obs=='linked'else['ordinary','linked-exact'],'expected':{'class':'ground','cause':cause}})
def gsites(d,sites,root='r'):d['program']['definitions']['main']=f(sites,root)
def gf(d,definition):d['program']['definitions']['f']=definition
ground('missing-grant',lambda d:d['grant'].pop('C'),'missing-required-grant')
ground('visit-zero',lambda d:d['selection'].__setitem__(2,0),'visit-zero','linked')
ground('unknown-occurrence',lambda d:d['selection'].__setitem__(1,'absent'),'unknown-occurrence','linked')
ground('structural-selection',lambda d:(gsites(d,{'r':['let','a','b'],'a':L('one'),'b':R('main.r')}),d.update(selection=['main','r',1])),'structural-selection','linked')
ground('unadmitted-handle',lambda d:d.update(admissions={}),'unadmitted-handle')
ground('builtin-redeclared',lambda d:d.update(declarations=[['truth',2]]),'built-in-choice-redeclared')
ground('repeated-choice',lambda d:d.update(declarations=[['c',2],['c',2]]),'duplicate-choice-declaration')
ground('undeclared-choice',lambda d:gsites(d,{'r':K('d',0,'a'),'a':L('one')}),'undeclared-choice')
ground('case-range',lambda d:gsites(d,{'r':K('c',2,'a'),'a':L('one')}),'case-number-out-of-range')
ground('undeclared-analysis',lambda d:gsites(d,{'r':A('a','d',[],'b'),'a':L('one'),'b':L('two')}),'undeclared-analysis-choice')
ground('duplicate-arm',lambda d:gsites(d,{'r':A('a','c',[[0,'b'],[0,'c']],'e'),'a':L('one'),'b':L('two'),'c':L('one'),'e':L('z')}),'duplicate-branch-number')
ground('arm-range',lambda d:gsites(d,{'r':A('a','c',[[2,'b']],'e'),'a':L('one'),'b':L('two'),'e':L('z')}),'branch-number-out-of-range')
ground('coverage',lambda d:gsites(d,{'r':A('a','c',[[0,'b']],None),'a':L('one'),'b':L('two')}),'incomplete-case-coverage')
ground('empty-rules',lambda d:gf(d,rule({},[])),'empty-rule-definition')
ground('head-arity',lambda d:gf(d,rule({'r':L('one')},[([], 'r')])),'rule-head-arity')
ground('duplicate-var',lambda d:gf(d,rule({'r':L('one')},[([['var','x'],['var','x']],'r')],params=('p','q'))),'duplicate-pattern-variable')
ground('undeclared-head',lambda d:gf(d,rule({'r':L('one')},[([['con','d',0,[]]],'r')])),'undeclared-pattern-choice')
ground('head-range',lambda d:gf(d,rule({'r':L('one')},[([['con','c',2,[]]],'r')])),'pattern-alternative-out-of-range')
ground('profile',lambda d:(gsites(d,{'r':A('a','c',[],'b'),'a':L('one'),'b':L('two')}),d['context']['descriptors'].update(profile='a3a-pair')),'missing-operation-row')
ground('root-descriptor',lambda d:(d['pool'].update(bad=['case','d',1,0,'empty']),d['admissions'].update(h='bad')),'choice-descriptor-outside-program')
ground('root-number',lambda d:(d['pool'].update(bad=['case','c',2,2,'empty']),d['admissions'].update(h='bad')),'root-case-number-out-of-range')
# Doc error B14 (not a ground)
d=doc(('var',0),'B14-analysis');d['batch']='dot0400-reach';gsites(d,{'r':['prim','add',['q','b']],'q':A('a','c',[],'x'),'a':L('one'),'x':L('two'),'b':L('one')})
PANEL.append({'key':'B14-analysis','doc':d,'expected':{'class':'diagnostic'}})
if __name__=='__main__':
 (P/'R1-REACH-PANEL.json').write_text(json.dumps(PANEL,ensure_ascii=False,separators=(',',':'))+'\n')
 print('frozen',len(PANEL),'docs',sum(len(x.get('observers',['ordinary','linked-exact']))for x in PANEL),'purchases')
