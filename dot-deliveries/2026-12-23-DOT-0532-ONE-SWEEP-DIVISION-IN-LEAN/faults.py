from pathlib import Path
import subprocess, hashlib, json, re, sys
root=Path(".")
s=(root/"OneSweep.lean").read_text()
mutations=[
 ("no-correction","let r := correct sgn old ds false\n    ⟨q,r.digits,r.actions⟩","let r := correct false old ds false\n    ⟨q,r.digits,r.actions⟩"),
 ("top-incoming-carry","let (v,c) := column prev (invert subtract d) carry","let (v,c) := column prev (invert subtract d) (if olds.isEmpty then false else carry)"),
 ("short-round-count","onePass (n.take (ds.length-1)) (n.drop (ds.length-1)) ds","onePass (n.take (ds.length-1)) (n.drop (ds.length-1)).dropLast ds"),
 ("wrong-initial-carry","sweep (!sgn) old (ds ++ [false]) x (!sgn) false","sweep (!sgn) old (ds ++ [false]) x false false"),
 ("wrong-quotient-sign","let r := rounds ds xs s.digits s.sign ((!s.sign)::q)\n    {r with actions := s.actions + 1 + r.actions}","let r := rounds ds xs s.digits s.sign (s.sign::q)\n    {r with actions := s.actions + 1 + r.actions}"),
]
tails='''\nopen LoomE4.OneSweep
#eval ([([false],[true]),([true],[true]),([true,false],[true]),([true,true],[true,true])].map
  (fun (n,d) => let o := divide n d; (value n.reverse,value d,value o.q,value o.r,o.actions)))
'''
for name,old,new in mutations[int(sys.argv[1]) if len(sys.argv)>1 else 0:]:
 assert s.count(old)==1,(name,s.count(old))
 mutated=s.replace(old,new)+tails
 p=root/("Mutant-"+name+".lean")
 p.write_text(mutated)
 run=subprocess.run(["./run.sh",str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 log=run.stdout.decode(errors="replace")
 # Full failed kernel diagnostics can duplicate goals; retain first 32 KiB
 # and final witness, plus hash/length. Never claim parse error as logical failure.
 diagnostics=log.splitlines()
 line_errors=[x for x in diagnostics if ": error" in x]
 print(json.dumps({"fault":name,"exit":run.returncode,"bytes":len(run.stdout),"log_sha256":hashlib.sha256(run.stdout).hexdigest(),"first_errors":line_errors[:5],"witness":[x for x in diagnostics if x.startswith("[(")]}))
 (root/("FAIL-"+name+".log")).write_text("\n".join(diagnostics[:120])+"\n\n... final lines ...\n"+"\n".join(diagnostics[-20:])+"\n")
