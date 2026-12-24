"""Names that are taken, one definition twice, documents of a wrong shape."""
from common import *
import tempfile,os
def base():
    d={'program':{'entry':'main','definitions':{'main':{'parameters':['x'],'root':'s0','sites':{'s0':['call','bit',['s1']],'s1':['local','main.x']}},'bit':{'parameters':['z'],'root':'r','sites':{'r':['prim','add',['a','b']],'a':['local','bit.z'],'b':['literal','one']}}}},'declarations':[],'pool':{'one':1},'builtin_pool':[]}
    return d
def show(t,o,**k): print(t,'|',*summary(o)[:5],str(summary(o)[5])[:140])
print('== a name that is taken'); d=start(base(),[]); d['pool']['seven']=7; d['admissions']={'input':'seven'}
a=run(d); show('before',a); e,n=drawer.install(d,'bit'); b=run(e); show('after as '+n,b); print('record equal',a[1]==b[1])
print('== twice'); e2,n2=drawer.install(e,'bit'); c=run(e2); print(n2, c[1]==a[1]); show('',c)
print('== a name with a dot whose variable reads like one of the new definition')
d=json.loads(json.dumps(d)); P=d['program']['definitions']
P['max.s0']={'parameters':['b0'],'root':'r','sites':{'r':['local','max.s0.b0']}}; P['main']['sites']['s0'][1]='max.s0'
a=run(d); show('before',a); e,n=drawer.install(d,'max'); b=run(e); show('after as '+n,b)
P['max']={'parameters':['x'],'root':'r','sites':{'r':['local','max.x']}}; P['main']['sites']['s0'][1]='max'
print('== difference of the records of 07'); d=load('07',1,'a4-pair'); a=run(d); e,n=drawer.install(d,'eq'); b=run(e)
for x,y in zip(a[1].splitlines(),b[1].splitlines()):
    if x!=y:
        x,y=json.loads(x),json.loads(y); print({k:(str(x.get(k))[:160],str(y.get(k))[:160]) for k in {*x,*y} if x.get(k)!=y.get(k)}); break
print('== wrong shapes, through the command')
good=start(base(),[]); good['pool']['seven']=7; good['admissions']={'input':'seven'}
def cmd(doc,k='eq',text=None):
    with tempfile.TemporaryDirectory() as t:
        i,o=t+'/in.json',t+'/out.json'; open(i,'w',encoding='utf-8').write(text if text is not None else json.dumps(doc,ensure_ascii=False)); 
        p=subprocess.run([sys.executable,'-B',os.environ['DRAWER']+'/drawer.py',i,k,o],capture_output=True,text=True)
        out=json.load(open(o)) if os.path.exists(o) else None
        return p.returncode,p.stdout.strip(),(p.stderr.strip().splitlines() or [''])[-1][:110],out
def var(f):
    d=json.loads(json.dumps(good)); f(d); return d
S={'definitions is a list':lambda d:d['program'].__setitem__('definitions',[]),
 'no program':lambda d:d.pop('program'),'no pool':lambda d:d.pop('pool'),'pool is a list':lambda d:d.__setitem__('pool',[]),
 'pool names a missing label':lambda d:d['pool'].__setitem__('t',['tuple',['gone']]),
 'pool goes in a circle':lambda d:d['pool'].__setitem__('t',['tuple',['t']]),
 'pool has 1 twice':lambda d:d['pool'].__setitem__('uno',1),
 'pool has true for 1':lambda d:d['pool'].__setitem__('one',True),
 'pool has a natural with leading 0':lambda d:d['pool'].__setitem__('n',["natural",3,"100"]),
 'pool has a natural of wrong length':lambda d:d['pool'].__setitem__('n',["natural",9,"01"]),
 'a site of main is missing':lambda d:d['program']['definitions']['main']['sites'].pop('s1'),
 'the choice option is declared again':lambda d:d.__setitem__('declarations',[['option',3]]),
 'a program without its document (the shelf file)':lambda d:[d.pop(k) for k in ('batch','start','context','grant')]}
for t,f in S.items():
    d=var(f); before=run(d) if 'batch' in d else None; r=cmd(d)
    print('-',t,'| before:',before and (before[0],(before[1] or before[2])[-150:]),'\n     script:',r[:3], end='')
    if r[3] is not None and 'batch' in r[3]: a=run(r[3]); print('\n     after:',(a[0],(a[1] or a[2])[-150:]), 'equal' if a==before else 'DIFFERENT')
    else: print()
print(cmd(None,text='{"program":{},"program":{}}')[:3]); print(cmd(good,'sqrt')[:3])
