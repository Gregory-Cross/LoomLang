from pathlib import Path
import json
p=Path(__file__).parent
E=[[1,2,[2,0]],[2,4,[3,0]],[1,4,[8,0]],[1,2,[4,0]],[1,3,[1,0]],[3,3,[0,1]]]
H=E+[[3,1,[0,0]]]
A=[1,1,1,1]
T4=[1,1,0,1]; T1=[1,0,0,0];T3=[1,0,1,0]
def P(*x):return [[max(i,0),max(-i,0)] for i in x]
def finite(T,p,path):return [0,A,T,p,path]
cases=[
 ('A-shortest',1,[4,1,4,E,finite(T4,P(0,2,0,5),[1,2])],'distance 5'),
 ('A-parallel-nonshortest-false-potential',0,[4,1,4,E,finite(T4,P(0,4,0,7),[4,2])],'arc 1 inequality 4>2'),
 ('A-direct-nonshortest-false-potential',0,[4,1,4,E,finite(T4,P(0,2,0,8),[3])],'arc 2 inequality 6>3'),
 ('A-nonshortest-valid-potential',0,[4,1,4,E,finite(T4,P(0,2,0,5),[4,2])],'walk cost 7 disagrees with endpoint difference 5'),
 ('B-self-empty',1,[4,1,1,E,finite(T1,P(0,0,0,0),[])],'distance 0'),
 ('B-self-false-unbounded',0,[4,1,1,E,[2,3,[5],[6],[]]],'empty suffix ends at 3, not target 1'),
 ('C-unbounded',1,[4,1,3,E,[2,3,[5],[6],[]]],'cost 1-k'),
 ('C-false-finite',0,[4,1,3,E,finite(T3,P(0,0,1,0),[5])],'arc 6 inequality 0>-1'),
 ('D-self-unbounded',1,[4,1,1,H,[2,3,[5],[6],[7]]],'cost 1-k'),
 ('D-self-empty-false',0,[4,1,1,H,finite(T3,P(0,0,1,0),[])],'arc 6 inequality 0>-1')]
(p/'SCHEMA-CASES.json').write_text(json.dumps([dict(case=n,expected_accept=bool(a),root=d,reason=r)for n,a,d,r in cases],indent=2)+'\n')
