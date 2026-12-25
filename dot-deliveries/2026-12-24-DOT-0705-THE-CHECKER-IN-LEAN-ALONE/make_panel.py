"""Generate the frozen six typed mathematical offers and Lean main. No evaluator execution."""
import json,sys,pathlib,hashlib
base=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
def grant(F,S):
    m,s=len(F),len(S);h=sum(len(t[1]) for t in S)
    v=max((abs(v) for c in F+[t[0] for t in S] for v in c),default=0)
    M=max((i for t in S for i in t[1]),default=0)
    B=max(2,v,max(m+s+1,h+3,M).bit_length());p=(4*B+4).bit_length()
    return dict(W=(m+1)*(38+25*B+20*p)+(h+s+1)*(68+54*B+48*p)+(s+1)*(40+17*B+12*p)+29+9*B+4*p,
                C=(m+1)*(3*B+6)+(h+s+1)*(8*B+8)+(s+1)*(2*B+4)+B+2)
def lit(i):
    assert type(i) is int and i!=0
    return f'⟨{abs(i)-1},{str(i>0).lower()}⟩'
def clause(c):return '['+','.join(lit(i) for i in c)+']'
def step(t):return f'⟨{clause(t[0])},[{",".join(map(str,t[1]))}]⟩'
rows=[]; lines=['import Checker705','import Count705','open Refute705','set_option maxRecDepth 100000','set_option maxHeartbeats 10000000']
for k in range(1,4):
    x=json.loads((base/f'input-{k}.json').read_text());F=x['data']['question']['clauses'];S=x['data']['evidence']['steps'];name=f'shelf{k}'
    lines.append(f'def {name} : Input := ⟨[{",".join(clause(c) for c in F)}],[{",".join(step(t) for t in S)}]⟩')
    x['grant']=grant(F,S);p=out/(name+'.json');p.write_text(json.dumps(x,separators=(',',':'))+'\n')
    rows.append(dict(name=name,input_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),m=len(F),s=len(S),h=sum(len(t[1]) for t in S),expected=['yes','bad 38','yes'][k-1],grant=x['grant']))
lines += ['def chain (n : Nat) : Input :=', '  ⟨[[⟨0,true⟩]] ++ (List.range (n-1)).map (fun i => [⟨i,false⟩,⟨i+1,true⟩]) ++ [[⟨n-1,false⟩]], [⟨[], List.range (n+1)⟩]⟩']
for n in (128,256,512):
    F=[[1]]+[[-i,i+1] for i in range(1,n)]+[[-n]];S=[[[],list(range(n+1))]];x={'data':{'question':{'clauses':F},'evidence':{'steps':S}},'grant':grant(F,S)};name=f'chain{n}';p=out/(name+'.json');p.write_text(json.dumps(x,separators=(',',':'))+'\n')
    rows.append(dict(name=name,input_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),m=len(F),s=1,h=n+1,expected='yes',grant=x['grant']))
lines += ['def choose (s : String) : Option Input :=', '  match s with', '  | "shelf1" => some shelf1','  | "shelf2" => some shelf2','  | "shelf3" => some shelf3','  | "chain128" => some (chain 128)','  | "chain256" => some (chain 256)','  | "chain512" => some (chain 512)','  | _ => none', 'def resultText : Result → String','  | .yes => "yes"','  | .initialBad => "initialBad"','  | .bad k => "bad "++toString k','def main (args : List String) : IO UInt32 := do','  let some name := args.head? | return 2','  let some x := choose name | return 2','  let t0 ← IO.monoNanosNow','  let r := check x','  let text := resultText r.1','  let paid := r.2','  let t1 ← IO.monoNanosNow','  IO.println s!"{name}|{text}|{paid}|{bound x}|{t1-t0}"','  return 0']
(out/'Main705.lean').write_text('\n'.join(lines)+'\n');(out/'PANEL.json').write_text(json.dumps(rows,indent=2)+'\n')
