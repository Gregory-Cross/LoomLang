import json,pathlib,sys,re
P=pathlib.Path;out=P(sys.argv[1]);out.mkdir(exist_ok=True);orig=json.load(open(sys.argv[2]));prev=P(sys.argv[3]);T={'22':[2,2],'3':[3],'33':[3,3],**{str(i):[i] for i in range(4,8)},'G':[4]}
def ll(a):return '['+','.join(map(str,a))+']'
def tup(a):return '('+','.join(map(str,a))+')'
def seq(a):return '['+','.join(tup(x) for x in a)+']'
def b(a):return str(a).lower()
def gadget(k,w,a,side):return '('+tup(k)+','+ll(w)+','+str(a)+','+str({None:0,'low':1,'high':2}[side])+')'
for ix in (3,5,8,13):
 p,op,ps=orig['core_edges'][ix];q=(p+sum(T[op]))%2;S=orig['cores'][p];dst=orig['cores'][q];lookup={tuple(t):(s,t,k,w) for s,t,k,w in ps};assert set(lookup)==set(map(tuple,dst));chunks=[dst[i:i+4] for i in range(0,len(dst),4)];theorems=[]
 for j,chunk in enumerate(chunks):
  rs=[lookup[tuple(t)] for t in chunk];gs={tuple(k):(w,a,side) for s,t,k,(w,a,side) in rs};g='['+','.join(gadget(k,*v) for k,v in gs.items())+']';sup='['+','.join('('+tup(s)+','+tup(t)+','+tup(k)+')' for s,t,k,w in rs)+']';name=f'e{ix:02}_p{j:02}'
  theorems.append(f'theorem {name} : edgeOK {seq(S)} {seq(chunk)} {ll(T[op])} {b(op=="G")} {b(op not in ("22","3","33"))}\n {sup}\n {g} = true := by decide\n#print axioms {name}\n')
 theorems.append(f'theorem e{ix:02}_partition : (List.flatten ({"["+",".join(seq(x) for x in chunks)+"]"} : List (List Triple))) = {seq(dst)} := by decide\n#print axioms e{ix:02}_partition\n')
 # Split into <=3 proofs per Lean process.
 for i in range(0,len(theorems),3):
  name=f'ChunkCore{ix:02}_{i//3:02}';(out/(name+'.lean')).write_text('import CertificateEdges\nnamespace '+name+'\nopen CertificateCore\n'+''.join(theorems[i:i+3])+'end '+name+'\n')
# exact unchanged theorem bodies, new namespaces
s=(prev/'TrimEdge11.lean').read_text();theorems=re.findall(r'theorem [\s\S]+?#print axioms [^\n]+\n',s);assert len(theorems)==12
for i in range(0,12,3):
 name=f'ChunkTrim11_{i//3:02}';(out/(name+'.lean')).write_text('import CertificateEdges\nnamespace '+name+'\nopen CertificateCore\n'+''.join(theorems[i:i+3])+'end '+name+'\n')
