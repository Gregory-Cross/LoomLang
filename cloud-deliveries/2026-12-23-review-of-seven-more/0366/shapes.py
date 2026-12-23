"""Six marked starts. Every name of every role is a mark zQ<role><n>Qz, so a start with other names is a
text substitution of marks in the marked start, and its expected record the same substitution in the record.
Roles: e entry definition, d ruled definition, g plain definition, p parameter, q parameter of d, s site,
v rule variable, c choice, l pool label, h handle, b batch, i start, x context string, u cause."""
from names import *
M=lambda r,n=0:'zQ%s%dQz'%(r,n)
L={k:M('l',n) for n,k in enumerate(['e','none','zero','seven','nine','tup','c0','c1','two','unused'])}
S=[M('s',n) for n in range(40)]
E,F,G=M('e'),M('d'),M('g'); P,Q,Y=M('p'),M('q'),M('q',1); V0,V1,V2=M('v'),M('v',1),M('v',2); C,K=M('c'),M('c',1); H=M('h')
def start(defs,sel,offer='c0',grant=(2000,2000),schedule='no-external-interruption',pool=None,decl=None,sid=0,offered=None):
    lab=dict({L['e']:['tuple',[]],L['none']:['case','option',2,0,L['e']],L['zero']:0,L['seven']:7,L['nine']:9,L['two']:2,
      L['tup']:['tuple',[L['seven'],L['zero']]],L['c0']:['case',C,2,0,L['seven']],L['c1']:['case',C,2,1,L['tup']],L['unused']:['case',K,1,0,L['c1']]},**(pool or {}))
    return {'batch':M('b'),'start':M('i',sid),'context':{'admission':M('x'),'admission_map':M('x',1),'build':M('x',2),'descriptors':{'canonical':M('x',3),'hash':M('x',4),'profile':'a3b-pair'},'export':'b','program':M('x',5),'schedule':schedule,'scope':'serial-root'},
     'pool':lab,'admissions':{H:L[offer]},'offered':offered or [H],'builtin_pool':[L['e'],L['none']],'grant':dict(zip('WC',grant)),'declarations':decl or [[C,2],[K,1]],'program':{'entry':E,'definitions':defs},'selection':sel}
def wide(call_arg='lit1'):
    s=S
    return {E:{'parameters':[P],'root':s[0],'sites':{
        s[0]:['let',s[1],s[2]], s[1]:['call',F,[s[3]]], s[3]:['local',E+'.'+P],
        s[2]:['tuple',[s[4],s[5],s[6],s[7],s[8],s[9],s[10]]],
        s[4]:['local',E+'.'+s[0]],
        s[5]:['call',F,[s[11]]], s[11]:['literal',L['c1']],
        s[6]:['prim','add',[s[12],s[13]]], s[12]:['literal',L['seven']], s[13]:['literal',L['two']],
        s[7]:['prim','compare',[s[14],s[14]]], s[14]:['literal',L['zero']],
        s[8]:['get',s[15],s[16]], s[15]:['literal',L['tup']], s[16]:['literal',L['zero']],
        s[9]:['call',G,[s[17],s[18]]], s[17]:['case',K,0,s[19]], s[19]:['literal',L['c0']], s[18]:['prim','sub',[s[20],s[21]]], s[20]:['literal',L['two']], s[21]:['literal',L['two']],
        s[10]:['length',s[22]], s[22]:['literal',L['tup']]}},
      F:{'parameters':[Q],'rules':[{'patterns':[['con',C,0,[['var',V0]]]],'body':s[30]},{'patterns':[['var',V1]],'body':s[31]}],
        'sites':{s[30]:['case',C,1,s[32]], s[32]:['local',F+'.r0.'+V0],
          s[31]:['case_of',s[33],C,[[1,s[34]]],s[35]], s[33]:['local',F+'.r1.'+V1], s[34]:['local',F+'.'+s[31]+'.b0'], s[35]:['literal',L['nine']]}},
      G:{'parameters':[Q,Y],'root':s[36],'sites':{s[36]:['case_of',s[37],C,[[0,s[38]]],s[39]], s[37]:['local',G+'.'+Q], s[38]:['local',G+'.'+Y], s[39]:['local',G+'.'+Y]}}}
def unmatched():
    d=wide(); d[F]['rules'][1]['patterns']=[['con',K,0,[['con',C,1,[['var',V1]]]]]]; return d
SEL=[E,S[1],1]
W=wide
def shapes():
    r={'wide':start(W(),SEL),
       'unmatched':start(unmatched(),[E,S[11],1]),
       'cut':start(W(),[E,S[9],1],grant=(60,60)),
       'host':start(W(),[E,S[6],1],schedule={'selection':[F,S[33],1],'after':'hold','cause':M('u')})}
    d=W(); d[F]['sites'][S[30]]=['case',M('c',9),1,S[32]]; r['pre-undeclared']=start(d,SEL)
    d=W(); d[F]['rules'][1]['patterns']=[['con',K,0,[['var',V1]]]]; d[F]['rules'][0]['patterns']=[['con',C,0,[['var',V0]]]]; d[F]['parameters']=[Q,Y]
    d[E]['sites'][S[1]]=['call',F,[S[3],S[23]]]; d[E]['sites'][S[23]]=['literal',L['two']]; d[E]['sites'][S[5]]=['call',F,[S[11],S[24]]]; d[E]['sites'][S[24]]=['literal',L['two']]
    d[F]['rules'][0]['patterns']=[['con',C,0,[['var',V0]]],['var',V0]]; d[F]['rules'][1]['patterns']=[['var',V1],['var',V2]]; r['pre-variable']=start(d,SEL)
    d=W(); d[E]['sites'][S[11]]=['literal',L['unused']]; r['pre-path']=start(d,SEL,decl=[[C,2],[K,0]],pool={L['unused']:['case',K,1,0,L['c1']]})
    d=W(); d[E]['sites'][S[17]]=['local',E+'.'+P]; d[E]['sites'].pop(S[19]); r['pre-path']=start(d,SEL,pool={L['tup']:['tuple',[L['seven'],L['zero']]],L['unused']:['case',M('c',9),1,0,L['c1']]}); r['pre-path']['program']['definitions'][E]['sites'][S[11]]=['literal',L['unused']]
    r['pre-handle']=start(W(),SEL,offered=[M('h',1)])
    r['pre-selection']=start(W(),[M('g',3),M('s',50),1])
    return r
if __name__=='__main__':
    for k,d in shapes().items():
        for o in OBS:
            c,so,se=run_raw(enc(d),o); print(k,o,kind(c,so,se),len(so),paid(so),se.decode()[:200], '' if c else rows(so)[-1].get('projection',{}) if kind(c,so,se)!='pre-entry' else dump(rows(so)[0]['report'])[:300], c or write(rows(so))==so)
