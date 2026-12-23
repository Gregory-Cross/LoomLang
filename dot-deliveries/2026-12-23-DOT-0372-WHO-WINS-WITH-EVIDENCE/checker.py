"""Card 0372 E3 finite-game certificate checker. Use only exact bound 0359 AST and tariff utilities."""
import importlib.util,pathlib,sys,hashlib,json
P=pathlib.Path(__file__).resolve().parent
SOURCE='dot-deliveries/2026-12-23-DOT-0359-CAN-A-GRAPH-BE-DRAWN-FLAT/checker.py'
r=next(r for r in json.loads((P/'INPUT_BINDINGS.json').read_text())['files'] if r['path']==SOURCE);p=P.parent/'inputs'/SOURCE;assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
spec=importlib.util.spec_from_file_location('bound_graph_0359',p);lib=importlib.util.module_from_spec(spec);sys.modules[spec.name]=lib;spec.loader.exec_module(lib)
Case=lib.Case;PaperModel=lib.PaperModel;NONE=lib.NONE;TRUE=lib.TRUE;FALSE=lib.FALSE;bits=lib.bits;nat=lib.nat;value_json=lib.value_json
v,lit,call,prim,add,sub,cmp,tup,get,length,let,choose,iff,order,gates,lets,f,fn,eq,le,lt,natok,inc,at,shape,neq=(getattr(lib,k) for k in ('v','lit','call','prim','add','sub','cmp','tup','get','length','let','choose','iff','order','gates','lets','f','fn','eq','le','lt','natok','inc','at','shape','neq'))
z,one,two,three,four,T,F=(getattr(lib,k) for k in ('z','one','two','three','four','T','F'))
D=lib.D;old={k:D[k] for k in ('eq','le','lt','natok')};D.clear();D.update(old)
def g(x,i):return get(x,i if type(i)!=int else (z,one,two,three,four)[i])
def vv(*a):return tuple(map(v,a))
R,C,n,i,j,owner,term,rank,ch,M,L,row,label,k,d,claim,start=vv('R','C','n','i','j','owner','term','rank','ch','M','L','row','label','k','d','claim','start')
def labelof(C,i):return g(g(C,i),0)
def rankof(C,i):return g(g(C,i),1)
def tag(i):return ('case','game',i,lit('empty'))
fn('movesValid','M L n j',order(cmp(j,L),gates([lt(g(M,j),n),iff(eq(j,z),T,lt(g(M,sub(j,one)),g(M,j)))],f('movesValid',M,L,n,inc(j))),T,F))
fn('graphRow','row n',gates([shape(row,three)],lets([('owner',g(row,0)),('term',g(row,1)),('M',g(row,2)),('L',length(M))],gates([le(one,owner),le(owner,two),le(term,three),natok(L),iff(eq(term,z),T,eq(L,z))],f('movesValid',M,L,n,z)))))
fn('graphScan','R n i',order(cmp(i,n),gates([f('graphRow',g(R,i),n)],f('graphScan',R,n,inc(i))),T,F))
fn('certRow','row n',gates([shape(row,three),le(one,g(row,0)),le(g(row,0),three),le(g(row,1),n),le(g(row,2),n)]))
fn('certScan','C n i',order(cmp(i,n),gates([f('certRow',g(C,i),n)],f('certScan',C,n,inc(i))),T,F))
fn('endLabel','owner term',iff(eq(term,z),iff(eq(owner,one),two,one),term))
fn('endProof','owner term label rank ch n',gates([eq(label,f('endLabel',owner,term)),eq(rank,z),eq(ch,n)]))
fn('chosenWin','M L C ch label rank',gates([lt(ch,L)],let('d',g(M,ch),gates([eq(labelof(C,d),label),lt(rankof(C,d),rank)]))))
fn('allWin','M L C label rank j',order(cmp(j,L),let('d',g(M,j),gates([eq(labelof(C,d),label),lt(rankof(C,d),rank)],f('allWin',M,L,C,label,rank,inc(j)))),T,F))
fn('winProof','M L C n owner label rank ch',gates([lt(z,rank)],iff(eq(owner,label),f('chosenWin',M,L,C,ch,label,rank),gates([eq(ch,n)],f('allWin',M,L,C,label,rank,z)))))
fn('allDraw','M L C owner j',order(cmp(j,L),gates([neq(labelof(C,g(M,j)),owner)],f('allDraw',M,L,C,owner,inc(j))),T,F))
fn('drawProof','M L C owner rank ch',gates([eq(rank,z),lt(ch,L),eq(labelof(C,g(M,ch)),three)],f('allDraw',M,L,C,owner,z)))
fn('stateProof','R C n i',lets([('row',g(R,i)),('owner',g(row,0)),('term',g(row,1)),('M',g(row,2)),('L',length(M)),('row',g(C,i)),('label',g(row,0)),('rank',g(row,1)),('ch',g(row,2))],iff(eq(L,z),f('endProof',owner,term,label,rank,ch,n),iff(eq(label,three),f('drawProof',M,L,C,owner,rank,ch),f('winProof',M,L,C,n,owner,label,rank,ch)))))
fn('proofScan','R C n i',order(cmp(i,n),gates([f('stateProof',R,C,n,i)],f('proofScan',R,C,n,inc(i))),T,F))
input=v('input')
fn('check','input',gates([shape(input,four)],lets([('R',g(input,0)),('C',g(input,1)),('start',g(input,2)),('claim',g(input,3)),('n',length(R))],gates([natok(n),lt(start,n),eq(length(C),n),le(one,claim),le(claim,three),f('graphScan',R,n,z),f('certScan',C,n,z),f('proofScan',R,C,n,z),eq(labelof(C,start),claim)],iff(eq(claim,one),tag(0),iff(eq(claim,two),tag(1),tag(2)))))))
# Bound graph compiler expects no live direct analysis operand at primitive/get/length.
# All choices here are conditional bodies or function-call operands; statically audit after generation.
PROGRAM=lib.compile_program();lib.PROGRAM=PROGRAM
lib.DECL={'game':3,'option':2,'truth':2,'order':3};lib.CONSTANTS={k:lib.CONSTANTS[k] for k in ('zero','one','two','three','four','five','six','empty','none','false','true')}
def pack(x):return value_json(x)
def unpack(x):
 if type(x)==int:return x
 if type(x)==list and len(x)==3 and type(x[0])==str:return Case(x[0],x[1],unpack(x[2]))
 if type(x)==list:return tuple(map(unpack,x))
 raise TypeError(x)
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def encode(x):return (compact(x)+'\n').encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def document(obj,start,grant):
 d=lib.document(obj,start,grant);d['batch']='DOT-0372';d['context']['program']='finite-game-certificate';return d
def conclusion(x):return x.tag+1 if type(x)==Case and x.name=='game' and 0<=x.tag<3 and x.payload==() else None
def audit():
 counts={'order':3,'truth':2,'option':2,'game':3}
 for name,d in PROGRAM['definitions'].items():
  ss=d['sites']
  for id,a in ss.items():
   if a[0]=='case_of':assert a[4] is not None or len(a[3])==counts[a[2]],(name,id)
   if a[0] in ('prim','get','length'):
    for op in a[2] if a[0]=='prim' else a[1:]:
     while ss[op][0]=='let':op=ss[op][2]
     assert ss[op][0]!='case_of',(name,id,op)
if __name__=='__main__':audit();(P/'PROGRAM.json').write_bytes(encode(PROGRAM));print('static case coverage/B14 checks; definitions',len(PROGRAM['definitions']))
