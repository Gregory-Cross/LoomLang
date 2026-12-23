"""The 'Try' sentences of the shelf pages: each changed input, and what the page says will come out."""
import json,subprocess,sys,pathlib
sys.path.insert(0,'.')
def ed(path,v):
    def f(d):
        o=d
        for k in path[:-1]:o=o[k]
        o[path[-1]]=v
    return f
q,e=('data','question'),('data','evidence')
T=[('01-add-and-budget',ed(('data',),4),'Stopped: work ran out',32),('01-add-and-budget',ed(('data',),4),'Result: 6',40),('02-larger-number',ed(('data',),6),'Result: 6',0),
('03-recursive-sum',ed(('data',),2),'Result: 3',0),('04-tuple-sum',ed(('data',),[2,4,2]),'Result: 8',0),('05-first-rule',ed(('data','payload'),8),'Result: 8',0),
('06-check-a-double',ed(('data',),[5,3]),'truth.0',0),('07-exact-difference',ed(('data',),[5,5]),'Result: 0',0),
('08-prime-proof-tree',ed((*q,'n'),8),'| not shown',0),('09-shortest-walk',ed((*q,'distance'),3),'nothing shown',0),('10-pell-least-solution',ed((*q,'x'),4),'| not shown',0),
('11-planar-triangle',ed((*e,'faces',0,2),5),'| not shown',0),('12-irreducible-polynomial',ed((*q,'coefficients',0),4),'Result: 0 ',0),('12-irreducible-polynomial',ed((*q,'coefficients',0),4),'| not shown',0),('13-code-distance',ed((*q,'G',0,0),0),'| not shown',0)]
bad=0
for n,f,want,W in T:
    i=1 if n!='03-recursive-sum' else 2
    d=json.load(open(f'examples/{n}/input-{i}.json'));f(d)
    if W:d['grant']['W']=W
    json.dump(d,open('../try.json','w'));o=subprocess.run([sys.executable,'-B','examples/run.py',n,'--input','../try.json'],capture_output=True,text=True);o=o.stdout+o.stderr
    ok=want in o;bad+=not ok;print('ok ' if ok else 'NOT',want,'<-',o.strip())
sys.exit(bad>0)
