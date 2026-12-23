"""EXTENSION-PROOF calls code.2 of `strong` (no witness) a proof of 'all nonzero weights >= d+1'. Call the written definition `strong` itself."""
import copy,json
from lib import *
from flat import flat
P=copy.deepcopy(PR['p']);P['definitions']['check']={'parameters':['input'],'root':'s0','sites':{'s0':['call','strong',['a0','a1','a2','a3','a4']],
  **{'a%d'%i:['get','b%d'%i,'c%d'%i] for i in range(5)},**{'b%d'%i:['local','check.input'] for i in range(5)},**{'c%d'%i:['literal',x] for i,x in enumerate(['zero','one','two','three','four'])}}}
open(B+'/lemma.txt','w').write(flat(P))
def go(name,M,n,d,q,t):
    G=tuple(vec(g,n) for g in M);o=(G,n,len(M),d,strong(dual(M,n),n,q,t));f=fast([o],'p',B+'/lemma.txt')[0];e=evaluate(start(o,prog=P))
    print(name,'n=%d m=%d claimed lower bound %d with q=%d t=%d; true minimum distance %s; reader %s; evaluator %s %s E=%d'%(n,len(M),d,q,t,mind(M),f[4],e['out'],e['paid'],e['E']))
go('row 1111',[15],4,6,4,1)
go('row 1111, t=0',[15],4,4,4,0)
go('extended Hamming',[0b10000111,0b10011001,0b10101010,0b01001011],8,6,4,1)
