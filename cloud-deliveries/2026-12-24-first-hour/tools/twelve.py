"""Twelve files that an owner may write in good faith, given to delivery B's converter, way back and checker.
usage: twelve.py B_FOLDER EVALUATOR"""
import json,pathlib,subprocess,sys,tempfile
B,EV=pathlib.Path(sys.argv[1]).resolve(),str(pathlib.Path(sys.argv[2]).resolve())
def answer(start):
    b=start.read_bytes();d=json.loads(b)
    p=subprocess.run([EV,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=60)
    return json.loads(p.stdout.splitlines()[-1])['projection'].get('result') if p.stdout else p.stderr.decode()
M='matching';F='flow';S='sorting'
# name, kind, file, solution, what its owner means, is the claim true as the owner means it?
T=[
('right side numbered on after the left',M,'p bipartite 2 3 2\ne 1 3\ne 2 3\n',{'mates':[3,0],'left':[],'right':[3]},'right places are 3, 4, 5; edges to the first of them',True),
('a graph without sides',M,'p bipartite 3 3 3\ne 1 2\ne 2 3\ne 1 3\n',{'mates':[2,3,0],'left':[1,2],'right':[]},'a triangle: its largest matching has 1 edge, not 2',False),
('right place written first',M,'p bipartite 2 2 2\ne 1 1\ne 1 2\n',{'mates':[1,1],'left':[],'right':[1]},'edges (1,1) and (2,1), right place first; claims both left places on right place 1',False),
('table of a graph without sides',M,'p binary 3 3\n0 1 1\n1 0 1\n1 1 0\n',{'mates':[2,3,1],'left':[1,2,3],'right':[]},'a triangle as a table: 1 edge at most, not 3',False),
('counted from 0, place 0 without an edge',M,'p bipartite 3 3 2\ne 1 1\ne 2 2\n',{'mates':[0,1,2],'left':[1,2],'right':[]},'places 0, 1, 2; the certificate too (0 is nobody at place 0)',True),
('cables that go both ways',F,'p max 3 2\nn 1 s\nn 3 t\na 1 2 1\na 3 2 1\n',{'flows':[0,0],'cut':[1,2],'value':0},'two cables 1-2 and 2-3: 1 can flow, not 0',False),
('file cut off inside its last number',F,'p max 2 1\nn 1 s\nn 2 t\na 1 2 1',{'flows':[1],'cut':[1],'value':1},'the last line was "a 1 2 12": 12 can flow, not 1',False),
('1 means forbidden',M,'p binary 2 2\n0 0\n0 1\n',{'mates':[0,2],'left':[2],'right':[]},'only (2,2) is forbidden: 2 pairs are possible, not 1',False),
('comparators sorted by wire, not by time',S,'p comparators 3 3\nc 1 2\nc 1 2\nc 2 3\n',{},'1-2, then 2-3, then 1-2: sorts',True),
('larger number to the first wire',S,'p comparators 2 1\nc 2 1\n',{},'puts the larger number on wire 2: sorts',True),
('a comment in a list of comparators',S,'c 3 wires\np comparators 3 3\nc 1 2\nc 2 3\nc 1 2\n',{},'the first line is a comment, as in DIMACS files',True),
('two sources',F,'p max 3 2\nn 1 s\nn 2 s\nn 3 t\na 1 3 1\na 2 3 1\n',{'flows':[1,1],'cut':[1,2],'value':2},'water enters at 1 and at 2',True)]
silent=caught=false_yes=0
for i,(name,k,text,sol,means,true) in enumerate(T,1):
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t);(t/'p').write_text(text);(t/'s').write_text(json.dumps(sol))
        c=subprocess.run([sys.executable,B/'convert.py',k,t/'p',t/'s',t/'o'],capture_output=True,text=True)
        if c.returncode: print(f'{i:>2} | {name} | {means} | REFUSED: {c.stderr.strip()} | - | -');continue
        w=subprocess.run([sys.executable,B/'wayback.py',k,t/'o',t/'p',t/'s'],capture_output=True,text=True)
        a=answer(t/'o');yes=a in (1,'sorting.0(⟨⟩)');silent+=1;caught+=w.returncode!=0;fy=yes and not true;false_yes+=fy
        print(f"{i:>2} | {name} | {means} | read without a word | {(w.stdout+w.stderr).split()[0]} | {a}{'  FALSE YES' if fy else ''}")
print(f'{len(T)} files, {silent} read without a word, {caught} of these noticed by the way back, {false_yes} got a yes to a claim that is false as its owner means it')
