import shutil,subprocess,sys,os
P=[("price-shr-far","(n (if wide then 1 else b + r))","(n (if wide then 2 else b + r))"),
("price-wide-bitwise","ignore widest; r + 1","if widest > 1000 then r + 2 else r + 1"),
("range-and-size","(match op with And -> min a b | _ -> max a b) - 1","(match op with And -> max a b | _ -> max a b) - 1"),
("names-divmod",'let qr,qs = stage_natural "quotient" qbits in let rr,rs = stage_natural "remainder" rbits in','let rr,rs = stage_natural "remainder" rbits in let qr,qs = stage_natural "quotient" qbits in'),
("bound-xor-equal","interval Nat.one (n (max 1 (a - 1)))","interval Nat.one (n (max 1 a))"),
("no-price-border","(Nat.add (Nat.bits available_work) (n 2)) >= 0","(Nat.add (Nat.bits available_work) (n 3)) >= 0")]
for n,a,b in P:
    t="f/"+n; shutil.rmtree("f/"+n,ignore_errors=True); shutil.rmtree("f/b-"+n,ignore_errors=True)
    shutil.copytree("t1/reference",t+"/reference"); 
    if os.path.isdir("t1/compiler"): os.symlink(os.path.abspath("t1/compiler"),t+"/compiler")
    p=t+"/reference/ocaml/src/program.ml"; s=open(p,newline="").read(); assert s.count(a)==1,(n,s.count(a)); open(p,"w",newline="").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"-B","p/build.py",t,"f/b-"+n],capture_output=True,text=True); 
    if r.returncode: print(n,"BUILD",r.stdout[-300:],r.stderr[-600:]); continue
    r=subprocess.run([sys.executable,"-B","out/cmp.py","out/starts.jsonl","--ocaml","f/b-"+n+"/evaluator","--lean","../bin/e4run","--show","1"],capture_output=True,text=True)
    print(n,"exit",r.returncode,*r.stdout.split("\n")[:2],r.stderr[-300:],flush=True)
