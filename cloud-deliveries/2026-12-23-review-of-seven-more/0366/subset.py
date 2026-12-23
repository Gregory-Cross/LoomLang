"""Build the proposed small set. Writes a3b-name-starts.json (admitted starts, format of the reference suites)
and name-refusals.json (offer + expected exit and stderr / report line, format of E3/byte-cases.json).
Each admitted start gives ONE name to every role that may have it, all other names stay short and neutral."""
import json,hashlib,sys
from names import *
from binder_twice import two,unread
R={'e':'main','f':'f','p':'p','q':'q','s':'s','k':'k','v':'v','c':'c','l':'l0','z':'z0','h':'h','b':'E3-names','a':'w'}
NAMES={}  # start -> the names it uses, for the check against a marked twin
def small(n,start,grant=(200,200),host=False,sel=None):
    """main(p) = <f(p), f(zero case), 0>; f: rule 0 (c.0 v) -> fresh c.1(v); rule 1 w -> analysis with a branch."""
    r=dict(R); r.update(n); e,f,p,q,s,k,v,c,l,z,h,b,w=(r[x] for x in('e','f','p','q','s','k','v','c','l','z','h','b','a'))
    cx=r.get('x'); NAMES[start]=dict(n)
    return {'batch':b,'start':start,'context':{'admission':('A0' if cx is None else cx),'admission_map':('M' if cx is None else cx),'build':('B0' if cx is None else cx),'descriptors':{'canonical':('K0' if cx is None else cx),'hash':('H0' if cx is None else cx),'profile':'a3b-pair'},'export':'b','program':('P' if cx is None else cx),
       'schedule':{'selection':[f,'rd',1],'after':'hold','cause':r.get('u','cut')} if host else 'no-external-interruption','scope':'serial-root'},
     'pool':{'e':['tuple',[]],'no':['case','option',2,0,'e'],z:0,l:['case',c,2,0,z],'one':1,'c1':['case',c,2,1,'one']},'admissions':{h:l},'offered':[h],'builtin_pool':['e','no'],
     'grant':{'W':grant[0],'C':grant[1]},'declarations':[[c,2]],
     'program':{'entry':e,'definitions':{e:{'parameters':[p],'root':s,'sites':{s:['let','a0','t'],'a0':['call',f,['x0']],'x0':['local',e+'.'+p],
         't':['tuple',['y0','a1','n0']],'y0':['local',e+'.'+s],'a1':['call',f,['x1']],'x1':['literal','c1'],'n0':['literal',z]}},
       f:{'parameters':[q],'rules':[{'patterns':[['con',c,0,[['var',v]]]],'body':'mk'},{'patterns':[['var',w]],'body':k}],
          'sites':{'mk':['case',c,1,'rd'],'rd':['local',f+'.r0.'+v],k:['case_of','sb',c,[[1,'br']],'el'],'sb':['local',f+'.r1.'+w],'br':['local',f+'.'+k+'.b0'],'el':['literal',z]}}}},
     'selection':sel or [e,'a0',1]}
BAD=set('.(),⟨⟩')
def everywhere(n,**extra):
    # definition f and entry can't share a name: f gets it; a second start gives it to the entry
    a={x:n for x in 'fvclzh'}; a.update(b=n,x=n,u=n); a['z']='z0'; a['p']=n
    if n=='' or '.' in n: [a.pop(x) for x in('f','v','p')]
    if n=='entry': a.pop('p')
    if set(n)&BAD or n in('option','order','truth'): a.pop('c')
    a.update(extra); return a
def other(n):
    a={x:n for x in 'eqszw'}; a={**a,'k':n,'a':n}; a.pop('w',0); a['b']='E3-names'
    if n=='entry': [a.pop(x) for x in('q','s','k')]
    if n=='': a={'z':n,'h':n,'c':n}
    if '.' in n: a={'z':n,'h':n}
    if a.get('q')==a.get('k'): a.pop('q',0)
    return a
def admitted():
    out=[]; ad=lambda t,n,**k: out.append(small(n,t,**k))
    # words of the record, each in both halves of the roles
    for t,n in(('formed','formed'),('interned','interned'),('WorkHold','WorkHold'),('natural-zero','natural-zero'),('none','none'),('entry','entry'),('stop','stop'),('kind','kind')):
        ad(t+'-1',everywhere(n)); ad(t+'-2',other(n))
    # built-in choices as other names; punctuation; empty; blanks
    ad('option-1',everywhere('option')); ad('option-2',other('option'))
    ad('empty-1',everywhere('')); ad('empty-2',other(''))
    ad('blank-1',everywhere(' ')); ad('blank-2',other(' lead')); ad('print-marks',everywhere('⟨7,0⟩')); ad('dot',everywhere('a.b')); ad('dot-zero',other('.'))
    ad('slash',everywhere('a/b~1')); ad('percent',everywhere('%s%n'))
    # numerals and texts that look like references
    ad('numeral',everywhere('7')); ad('numeral-zero',other('0')); ad('nat',everywhere('nat:7')); ad('list-text',everywhere("['formed', 1]"))
    ad('comma-text',{'l':'formed,1','z':'canonical,natural-zero','h':'builtin,none'})
    # code points
    ad('DEL',everywhere('\x7f')); ad('NEL',everywhere('\x85')); ad('line-separator',everywhere('\u2028')); ad('bracket-alike',everywhere('\u27ea')); ad('long',everywhere('n'*300,b='E3-names'))
    ad('script-key',everywhere('__proto__'))
    # two names that some readers take for one, in one scope or one object
    ad('case-pair',{'p':'a','s':'A','v':'b','a':'B','e':'g','f':'G','l':'Z0'}); ad('accent-pair',{'p':'é','s':'e\u0301','f':'é','e':'e\u0301','l':'é','z':'e\u0301'})
    d=small({'c':'\uffff'},'order-of-keys'); d['declarations'].append(['\U00010000',1]); d['declarations'].append(['B',1]); d['declarations'].append(['a',1]); out.append(d)
    # ends other than a return
    ad('host-cause',{'u':'HostStop','f':'HostStop'},host=True); ad('HostStop',everywhere('HostStop')); ad('host-formed',everywhere('formed'),host=True); ad('cut-hold',everywhere('Release'),grant=(12,200))
    # binder texts: one text, two binders
    for d,t in((two('r0'),'binder-twice'),(unread,'binder-unread')): d=json.loads(dump(d)); d['batch']='E3-names'; d['start']=t; out.append(d)
    # no zero in the catalogue: the word natural-zero is only a label
    d=json.loads(dump(two('s0')).replace('"v"','"natural-zero"')); d['batch']='E3-names'; d['start']='no-zero'; out.append(d)
    return out
def refused():
    out=[]
    def ad(t,d): d['start']=t; out.append(d)
    ad('definition-dot',small({'f':'d.a'},'')); ad('site-dot',small({'k':'a.b'},'')); ad('variable-dot',small({'v':'b.0'},'')); ad('definition-empty',small({'f':''},''))
    ad('site-entry',small({'k':'entry'},'')); ad('parameter-is-site',small({'p':'t'},'')); ad('choice-bracket',small({'c':'a⟨'},'')); ad('choice-dot',small({'c':'option.0'},''))
    d=small({'c':'option'},''); ad('choice-built-in',d)
    d=json.loads(dump(two('r0'))); d['batch']='E3-names'; f=d['program']['definitions']['f']; f['rules']=[{'patterns':[['var','b0']],'body':'r0'}]; f['sites'].pop('u'); f['sites']['sub']=['literal','a1w']; ad('binder-ambiguous',d)
    return out
if __name__=='__main__':
    A,B=admitted(),refused(); assert len({d['batch']+'/'+d['start'] for d in A+B})==len(A)+len(B)
    json.dump(A,open('a3b-name-starts.json','w'),ensure_ascii=False,separators=(',',':'),); exp=[]; import collections; n=collections.Counter()
    cap=b''
    for d in A:
        for o in OBS:
            c,so,se=run_raw(enc(d),o); k=kind(c,so,se); assert c==0 and not se,(d['start'],se); cap+=so; n[o,k]+=1
            exp.append({'start':d['batch']+'/'+d['start'],'observer':o,'kind':k,'paid':paid(so),'bytes':len(so),'sha256':hashlib.sha256(so).hexdigest()})
    ref=[]
    for d in B:
        for o in OBS:
            c,so,se=run_raw(enc(d),o); n[o,kind(c,so,se)]+=1; ref.append({'offer':d,'observer':o,'exit':c,'expected_line':so.decode(),'stderr':se.decode()})
    json.dump(ref,open('name-refusals.json','w'),ensure_ascii=False,indent=0)
    json.dump({'suite':'a3b-names','runs':len(A)*2,'records':[len(cap),hashlib.sha256(cap).hexdigest()],'each':exp},open('a3b-name-expected.json','w'),ensure_ascii=False,separators=(',',':'))
    print(len(A),'admitted',len(B),'refused',dict(n),'records.jsonl',len(cap),hashlib.sha256(cap).hexdigest(),'longest start',max(len(enc(d)) for d in A))
    for r in ref[::2]: print(r['offer']['start'],r['exit'],(r['stderr'] or r['expected_line'])[:150].strip())
