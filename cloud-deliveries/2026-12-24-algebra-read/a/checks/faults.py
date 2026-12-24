"""Eight planted faults in the program: each must be seen by the thirty questions, the wrong evidence or the broken shapes."""
import json,subprocess,sys,copy
t=json.load(open(sys.argv[1]));D=t['program']['definitions']
def site(f,kind,k=0):return [o for o,n in D[f]['sites'].items() if n[0]==kind or n[:2]==['prim',kind]][k]
def lit(P,f,o,name):P['program']['definitions'][f]['sites'][o]=['literal',name]
def fault(name,change):
    P=copy.deepcopy(t);change(P['program']['definitions'],P)
    open('fault.json','w').write(json.dumps(P))
    r=subprocess.run([sys.executable,'try30.py','mine','fault.json'],capture_output=True,text=True);out=r.stdout
    healthy='wrong 0\n' in out and 'not refused 0' in out and 'yes among them []' in out
    print('PASSED UNSEEN' if healthy else 'noticed',name,'|',(out.splitlines() or [r.stderr[-200:]])[0][:110])
def swap_arms(f,k):
    def go(D,P):
        n=D[f]['sites'][site(f,'case_of',k)];a=n[3];a[0][1],a[1][1]=a[1][1],a[0][1]
        s=D[f]['sites'];o=site(f,'case_of',k)          # the names of the binders move with the branches
        def walk(x):
            for y in s.values():
                if y[0]=='local' and y[1] in (f+'.'+o+'.b0',f+'.'+o+'.b1'):y[1]=y[1][:-1]+('1' if y[1][-1]=='0' else '0')
        walk(0)
    return go
fault('the sign of the first factor is read the other way, in rows only',swap_arms('along',1))
# with both signs of the first factor exchanged in columns, every sum only changes its sign: that is no fault, and none is seen
fault('in columns, the sign of a multiplier is read the other way beside a number above 0',swap_arms('down',2))
def no_d(D,P):
    for o,n in list(D['meets']['sites'].items()):
        if n[:2]==['prim','mul']:D['meets']['sites'][n[2][1]]=['literal','one']
fault('the denominator is forgotten',no_d)
def branch(f,k,arm,name):
    def go(D,P):
        n=D[f]['sites'][site(f,'case_of',k)];old=n[3][arm][1];s=D[f]['sites']
        def drop(o):
            n=s.pop(o)
            def each(x):
                if isinstance(x,str) and x in s:drop(x)
                elif isinstance(x,list):
                    for y in x:each(y)
            if n[0] not in('local','literal'):each(n[1:])
        drop(old);s[old]=['literal',name]
    return go
fault('right side 0 counts as a contradiction',branch('main',7,1,'none at all'))
fault('a denominator 0 is let through',branch('main',4,1,'solution'))
fault('rows may be too long for no solution',branch('wide',1,2,'true'))
fault('the first column is not looked at',lambda D,P:D['cancels']['sites'].__setitem__(site('cancels','literal',0),['literal','one']))
fault('the first equation is not looked at',lambda D,P:D['holds']['sites'].__setitem__(site('holds','literal',0),['literal','one']))
