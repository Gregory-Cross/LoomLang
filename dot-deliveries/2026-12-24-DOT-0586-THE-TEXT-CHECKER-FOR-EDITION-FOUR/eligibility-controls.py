"""Pure source-graph screening controls; no C text altered or produced."""
import pathlib,sys,copy
sys.path.insert(0,str(pathlib.Path(__file__).parent/'checker'))
from invariants import unscreened
from rule_reader import Reject
def row(op,ch=(),callee=None):return dict(op=op,children=list(ch),callee=callee)
r=[row('ENTRY'),row('LITERAL'),row('LITERAL'),row('ANALYSIS',[1,2]),row('LITERAL'),row('ADD',[3,4])]
m={'rows':r,'entry':'d','roots':{'d':5}}
cases=[('analysis-as-operand',m,False),('analysis-in-tail',dict(m,roots={'d':3}),True)]
u=copy.deepcopy(m);u['roots']={'d':1,'dead':5};cases.append(('unreachable-analysis-operand',u,True))
v=copy.deepcopy(m);v['rows'].append(row('LET',[1,3]));v['rows'].append(row('ADD',[6,4]));v['roots']={'d':7};cases.append(('let-ends-in-analysis-operand',v,False))
for name,d,want in cases:
 try:unscreened(d);yes=True
 except Reject:yes=False
 assert yes==want;print(name,'YES' if yes else 'NO','expected')
