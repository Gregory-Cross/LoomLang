"""Hand cases: joined texts, keys, look-alikes, two names equal in two roles."""
from binder_twice import base
from shapes import *
import copy
def show(t,d,o='ordinary',key=None,fields=None):
    raw=enc(d); c,so,se=run_raw(raw,o,key); k=kind(c,so,se)
    print('%-46s %-12s %s %s'%(t,o,k,se.decode()[:210] if c else dump(rows(so)[-1].get('projection',rows(so)[-1].get('report',{})).get('result','')) )); return c,so
def one(dn,sn,p='p',**k):
    return base({dn:{'parameters':[p],'root':sn,'sites':{sn:['local',dn+'.'+p]}}},'t',[dn,sn,1],**k)|{'program':{'entry':dn,'definitions':{dn:{'parameters':[p],'root':sn,'sites':{sn:['local',dn+'.'+p]}}}}}
show('definition d.a, site b',one('d.a','b')); show('definition d, site a.b',one('d','a.b'))
d=one('d','n'); d['program']['definitions']['d.a']={'parameters':['q'],'root':'b','sites':{'b':['literal','v']}}; show('d.a unreached beside d',d)
show('parameter = site of its definition',one('d','p'))
d=one('d','n'); d['program']['definitions']['f']={'parameters':['n'],'root':'k','sites':{'k':['local','f.n']}}; show('parameter n of f, site n of d',d)
d=one('entry','n'); d['selection']=['entry','entry',1]; show('definition "entry", selection entry.entry',d,'linked-exact')
# NFC and NFD, Latin and Cyrillic, zero-width: distinct definitions, labels and choices in one program
for a,b in(('é','e\u0301'),('a','а'),('a','a\u200b'),('K','\u212a'),('⟨'.replace('⟨','\u2329'),'\u3008')):
    P={'e':['tuple',[]],'none':['case','option',2,0,'e'],a:['case',a,2,0,'none'],b:['case',b,2,0,'none']}
    x=base({a:{'parameters':['p'],'root':'t','sites':{'t':['tuple',['c1','c2']],'c1':['call',b,['x']],'x':['local',a+'.p'],'c2':['literal',b]}},b:{'parameters':['p'],'root':'n','sites':{'n':['local',b+'.p']}}},'two-spellings',[a,'c1',1],decl=((a,2),(b,2)))
    x['pool']=P; x['admissions']={a:a,b:b}; x['offered']=[a]; x['program']['entry']=a; show('two spellings '+ascii(a)+' '+ascii(b),x)
# the purchase key joins batch and start
x=one('d','n'); y=copy.deepcopy(x); x['batch'],x['start']='R/a','b'; y['batch'],y['start']='R','a/b'; y['admissions']={'h':'a1w'}
r1=show('batch R/a, start b (key R/a/b)',x,key='R/a/b'); r2=show('batch R, start a/b (key R/a/b), other input',y,key='R/a/b'); print('   one key, two records differ:',r1!=r2)
# label look-alikes
for lab in('','formed','["formed",1]'.replace('"',"'"),'7','nat:7','canonical','natural-zero','d.p','⟨7,0⟩','.','/','a\tb'):
    x=one('d','n'); x['pool'][lab]=['tuple',['v','w']]; x['admissions']={'h':lab}; show('label '+ascii(lab),x)
for n in(100_000,3_000_000):
    big='n'*n; x=one(big,'n'); show('definition of %d bytes'%n,x,key='R0366/t')
for n in(10_000,200_000):
    x=one('d','n'); x['batch']='b'*n
    try: show('batch of %d bytes'%n,x)
    except OSError as e: print('batch of %d bytes: the key does not fit in one argument:'%n,e)
# profile by names: the frozen G28 start of b4-pair
g={'batch':'B4','start':'G28','context':{'admission':'A0','admission_map':'A01','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'b4-pair'},'export':'b','program':'P11','schedule':'no-external-interruption','scope':'serial-root'}}
import json
G=[z for z in json.load(open('/home/user/LoomLang/reference/ocaml/b4-program-starts.json')) if z['start']=='G28'][0]
show('G28 as frozen',G); t=dump(G).replace('"n1"','"m1"'); show('G28 with site n1 renamed m1',json.loads(t))
B=[z for z in json.load(open('/home/user/LoomLang/reference/ocaml/b8-program-starts.json'))]; print('b8 results',{dump(rows(run_raw(enc(z),'ordinary',key=z['fixture_key'])[1])[-1].get('projection',{}).get('result')) for z in B[:12]})
