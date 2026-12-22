"""Freeze generator and comparison before opening the sealed start files."""
import hashlib,json,os,sys
from pathlib import Path
from itertools import product
from support import decode,Outside,js
from recursive import Direct
from machine import Machine
D=Path(__file__).parent
INPUT=D.parent/'inputs'
def sig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def doc(top,others,vals,grant,selection=('d','entry',1),profile='a3b-pair',schedule='no-external-interruption',input_key='x'):
    pool={'e':['tuple',[]],'none':['case','option',2,0,'e'],**vals}
    return {'batch':'trial','start':'synthetic','context':{'descriptors':{'profile':profile},'schedule':schedule},'pool':pool,
            'admissions':{'h':input_key},'offered':['h'],'builtin_pool':['e','none'],
            'declarations':[['a',2],['b',2]],'grant':{'W':grant[0],'C':grant[1]},
            'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':top},**others}},
            'selection':list(selection)}
def literal(k):return ['literal',k]
def local(d='d',p='p'):return ['local',d+'.'+p]
def family(f,x,y):
    vals={'x':x,'y':y,'z':0,'one':1}
    if x==1:vals.pop('one')
    k='x' if x==1 else 'one'
    leaves={'i':literal('x'),'j':literal('y')}
    idx=(x*17+y*3+f)%8
    # Some precisely/sufficiently funded, some construction/work and joint cuts.
    grants=[(2000,200),(2,200),(2000,0),(3,0),(70,4),(2000,5),(2000,200),(0,0)]
    grant=grants[idx];others={};profile='a3b-pair';selection=('d','r',1)
    if f==0:
        top={'r':['prim','compare',['i','j']],**leaves}
    elif f==1:
        top={'r':['tuple',['a0','j']],'a0':['case','a',x%2,'i'],**leaves}
    elif f==2:
        # choose matching mapped arm, else, or outside type. Distinct literal and input values.
        subject=['case','a',x%2,'i'] if y%3 else ['case','b',x%2,'i']
        top={'r':['case_of','s','a',[[y%2,'b']],'else'],'s':subject,'i':literal('x'),
             'b':['local','d.r.b0'],'else':literal('y')}
        selection=('d','s',1)
    elif f==3:
        top={'r':['call','f',['s','j']],'s':['case','a',x%2,'i'],**leaves}
        first=[['con','a',y%2,[['var','v']]],['con','a',0,[]]] if y%3 else [['con','a',y%2,[['var','v']]],['var','w']]
        # the second head catches only some cases, others fail
        heads=[{'patterns':first,'body':'q'},{'patterns':[['con','a',0,[['var','u']]],['var','v']],'body':'z'}]
        others={'f':{'parameters':['p','q'],'rules':heads,'sites':{'q':['local','f.r0.v'],'z':['local','f.r1.v']}}}
    elif f==4:
        top={'r':['call','f',['s','j'],{'0':'test'}],'s':literal('x'),'j':literal('y')}
        profile='guard-trial';vals['yes']=['case','truth',2,1,'e'];vals['no']=['case','truth',2,0,'e']
        # test takes reused x, chooses truth from ordinary compare against y.
        ts={'r':['case_of','cmp','order',[[x%3,'yes']],'no'],
            'cmp':['prim','compare',['a','b']],'a':local('test'),'b':literal('y'),
            'yes':literal('yes'),'no':literal('no')}
        others={'f':{'parameters':['p','q'],'root':'r','sites':{'r':local('f','q')}, 'conditions':[{'test':'condition','on':[1]}]},
                'condition':{'parameters':['p'],'root':'r','sites':{'r':literal('yes')}},
                'test':{'parameters':['p'],'root':'r','sites':ts}}
    elif f==5:
        top={'r':['call','f',['i']],'i':literal('x')}
        # The chosen final arm returns literal y; recursion on x-1 is whole result.
        others={'f':{'parameters':['p'],'root':'r','sites':{
            'r':['case_of','c','order',[[1,'done'],[2,'again']],'outside'],
            'c':['prim','compare',['p','z']],'p':local('f'),'z':literal('z'),
            'done':literal('y'),'outside':literal('y'),'again':['call','f',['sub']],
            'sub':['prim','sub',['u','one']],'u':local('f'),'one':literal(k)}}}
    elif f==6:
        top={'r':['let','t','out'],'t':['tuple',['i','j']],**leaves,'out':['get','u','idx'],
             'u':['local','d.r'],'idx':literal('idx')}
        vals['idx']=0 if x%2 else 2
        # avoid duplicate catalogue contents
        if vals['idx']==0:vals.pop('idx');top['idx']=literal('z')
        if 'idx'in vals and x==2:vals.pop('idx');top['idx']=literal('x')
        selection=('d','out',1)
    else:
        top={'r':['let','s','q'],'s':['prim','add',['i','j']],**leaves,
             'q':['tuple',['read','t']],'read':['local','d.r'],'t':['prim','sub',['a','b']],
             'a':literal('y'),'b':literal('x')}
        selection=('d','s',1)
    if top['r'][0] in ('let','case_of'):selection=('d','entry',1)
    s=doc(top,others,vals,grant,selection,profile)
    # Reference input also counted; distinguish programs by resolved literal contents.
    return s
def result(doc_,obs):
    try:s=decode(doc_,obs,doc_['context']['descriptors']['profile']=='guard-trial')
    except (Outside,AssertionError,KeyError,ValueError,TypeError,IndexError) as exc:return {'status':'outside','reason':str(exc)},None
    if s['status']!='admitted':return s,None
    try:
        a=Direct(s);ra=a.run();rb=Machine(s).run()
    except Outside as exc:return {'status':'outside','reason':str(exc)},None
    return {'status':'equal' if ra==rb else 'different','A_sha':sig(ra),'B_sha':sig(rb),'events':sum(r['kind']=='event' for r in ra['trace']),
            'commits':sum(r['kind']=='event' and r['debit']!=[0,0] for r in ra['trace']),
            'terminal':ra['end']['kind'],'paid':ra['paid'],'remaining':ra['remaining'],'ordinary':ra['ordinary'],'linked-exact':ra['linked-exact']},(ra,rb,a.cut_context)
def synthetic():
    rows=[];bad=[];ids=set();counts={}
    for f,x,y in product(range(8),range(1,21),range(21,36)):
        d=family(f,x,y)
        # distinct program objects include typed resolved literal contents.
        labels={n[1] for f0 in d['program']['definitions'].values() for n in f0['sites'].values() if n[0]=='literal'}
        ident=sig((d['program'],{k:d['pool'][k] for k in sorted(labels)}))
        assert ident not in ids;ids.add(ident)
        r,records=result(d,'linked-exact');r.update(family=f,x=x,y=y,program_sha=ident)
        counts[r['status']]=counts.get(r['status'],0)+1;rows.append(r)
        if r['status']=='different':bad.append({'start':d,'A':records[0],'B':records[1]})
        if r['status']!='equal' and r['status']!='different':bad.append({'start':d,'classification':r})
    return rows,bad,counts
def frozen():
    rows=[];bad=[];full=[];prev=json.loads((INPUT/'dot-deliveries/2026-12-22-DOT-0207-THE-EVALUATOR-ON-A-FEW-PAGES/logical-comparison.json').read_text())
    for f in sorted((INPUT/'compiler/m2/editions/E3').glob('*/*.json')):
        doc_=json.loads(f.read_text())
        for obs in ('ordinary','linked-exact'):
            r,records=result(doc_,obs);r.update(path=str(f.relative_to(INPUT)),observer=obs);rows.append(r)
            if records is not None:
                full.append(dict(path=r['path'],observer=obs,record=records[0],pending_A=records[2]))
            if r['status']=='different':bad.append({'path':r['path'],'observer':obs,'A':records[0],'B':records[1]})
    return rows,bad,full
def controls():
    rows=[]
    # Independently hand-computed expected debit and terminal/cut axis.
    tests=[]
    tests.append(('entry unpaid',doc({'r':local()},{},{'x':2},(0,8)),[0,0],'cut','work'))
    tests.append(('tuple followed by paid read',doc({'r':['let','t','v'],'t':['tuple',['i']],'i':local(),'v':['local','d.r']},{},{'x':2},(7,2)),[7,2],'returned',None))
    tests.append(('tuple C only',doc({'r':['tuple',['i']],'i':local()},{},{'x':2},(6,1)),[2,0],'cut','construction'))
    tests.append(('case C only',doc({'r':['case','a',0,'i'],'i':local()},{},{'x':2},(6,1)),[2,0],'cut','construction'))
    tests.append(('arithmetic C only',doc({'r':['prim','add',['i','j']],'i':local(),'j':literal('x')},{},{'x':1},(27,1)),[3,0],'cut','construction'))
    tests.append(('natural get decision',doc({'r':['get','t','i'],'t':literal('e'),'i':local()},{},{'x':0},(6,0)),[6,0],'returned',None))
    for label,d,paid,kind,axis in tests:
        r,rs=result(d,'linked-exact')
        assert r['status']=='equal',(label,r)
        assert r['paid']==paid and r['terminal']==kind,(label,r)
        if axis is not None:assert r['ordinary']['stop']['axis']==axis,(label,r)
        if label=='arithmetic C only':
            assert 'ConstructionCheck' in rs[0]['trace'][-1]['phases']
        if label=='natural get decision':
            assert rs[0]['trace'][-1]['witness']['header_only'] and not rs[0]['trace'][-1]['witness']['inside']
        if label=='entry unpaid':
            assert rs[0]['trace'][0]['locus'][-1] is None
        rows.append({'label':label,**r,'record':rs[0]})
    more=[('guard accepts',family(4,3,21),'returned'),('guard rejects',family(4,2,21),'guard-failure'),('tail replacement',family(5,2,21),'returned'),('paid unmatched',family(3,1,22),'failure')]
    for label,d,terminal in more:
        d['grant']={'W':5000,'C':500};r,rs=result(d,'linked-exact');assert r['status']=='equal' and r['terminal']==terminal,(label,r)
        if label=='tail replacement':assert sum(row['kind']=='replacement' for row in rs[0]['trace'])==2
        if label=='guard accepts':assert [row['tag'] for row in rs[0]['trace'] if row['kind']=='guard-verdict']==['membership(1)','condition(1)']
        if label=='guard rejects':assert [row['tag'] for row in rs[0]['trace'] if row['kind']=='guard-verdict']==['membership(1)'] and not any(row.get('operation')=='call' for row in rs[0]['trace'])
        rows.append({'label':label,**r,'record':rs[0]})
    return rows
def write(name,x):
    if name in ('SYNTHETIC.json','FROZEN-RECORDS.json'):
        entries=[json.dumps(i,ensure_ascii=False,separators=(',',':'))+'\n' for i in x]
        count=0;buf='';prefix=name[:-5]
        for e in entries:
            if len(buf.encode())+len(e.encode())>65000 and buf:
                (D/(prefix+'-%02d.jsonl'%count)).write_text(buf);count+=1;buf=''
            buf+=e
        if buf:(D/(prefix+'-%02d.jsonl'%count)).write_text(buf)
        return
    (D/name).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def main():
    c=controls();write('CONTROLS.json',c)
    rows,bad,counts=synthetic();write('SYNTHETIC.json',rows);write('SYNTHETIC-DIFFERENCES.json',bad)
    print('synthetic programs',len(rows),'statuses',counts)
    r,bad,full=frozen();write('FROZEN-RESULTS.json',r);write('FROZEN-DIFFERENCES.json',bad);write('FROZEN-RECORDS.json',full)
    from collections import Counter
    print('frozen',len(r),Counter(x['status'] for x in r), 'equal events',sum(x.get('events',0) for x in r if x['status']=='equal'),'controls',len(c))
if __name__=='__main__':main()
