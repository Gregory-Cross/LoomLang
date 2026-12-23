"""plant.py BUILD OLD_PLANT.py KEYED_STARTS SCRATCH PART PARTS : one fault at a time in the staged program.ml of a regular build; the populations
KEYED_STARTS/NAME.in (observer, key, start) answer; a fault is noticed where exit or record differs from the unchanged build (NAME.good)."""
import os,re,shutil,subprocess,sys
from pathlib import Path
build,old,ins,scratch=map(Path,sys.argv[1:5]); part,parts=int(sys.argv[5]),int(sys.argv[6]); here=Path(__file__).resolve().parent
t=old.read_text(encoding='utf-8'); a=t.index('F = ['); b=t.index('MODE = "translate"'); env={}; exec(t[a:b],env); F=env['F']
i=t.index('MODE, F = "raw", ')+len('MODE, F = "raw", '); j=t.index('\n]\n',i)+2; F=F+eval(t[i:j])[1:]
# the same faults where their line reads otherwise now
R={"digitwise: gamma one step short":("ignore widest; r + 1","ignore widest; r"),
 "digitwise: gamma by the narrower for and":("ignore widest; r + 1","widest + 1"),
 "wrong kind: old route name":('?wrong:(match row with `Mul | `Bits _ -> Some (operation ^ ".wrong-kind") | `Add | `Sub -> None)','?wrong:None'),
 "missing manifest without rules":('let e3_rules profile = profile = "a3b-pair" || e4 profile','let e3_rules profile = profile = "a3b-pair"'),
 "divmod: a stop at hold forgets the work hold":("holds := pair q :: reached; releases","holds := [pair q]; releases")}
R.update({"wrong kind: primitive keeps the old name":("| B8.Wrong_kind, Some name -> name\n      | B8.Zero_divisor, _ when","| B8.Wrong_kind, Some _ -> B8.name plan.route\n      | B8.Zero_divisor, _ when"),
 "a stop at hold names the row":("| `Mul | `Bits _ -> None in\n    let ready","| `Mul | `Bits _ -> Some route in\n    let ready"),
 "compare keeps single digits":("let shown_reads () =\n      if e4 s.profile then begin","let shown_reads () =\n      if e4 s.profile && op <> Some Compare then begin")})
F=[(n,*R[n]) if n in R else (n,x,y) for n,x,y in F]
F+=[("NEW price: the draft's 2(max+1)","ignore widest; r + 1","ignore r; 2 * (widest + 1)"),
 ("NEW names: tuple before its parts","let fresh = fresh_name in\n    if natural_domain","let first = ref None in let fresh () = if mixed && plan.route = B8.Funded && !first = None then (let k = fresh_name () in first := Some k; fresh_name ()) else fresh_name () in\n    if natural_domain"),
 ("NEW names: remainder takes the quotient's name when equal","let reference = fresh () in\n            insert (staged_numbers numbers)","let reference = (match b8_lookup new_children key with Some r -> r | None -> let r = fresh () in Hashtbl.add new_children key r; r) in\n            insert (staged_numbers numbers)"),
 ("NEW names: a computed zero is the standing one","let reference = if mixed then fresh_name () else begin","let reference = if mixed then (if B8.is_zero value && e4 s.profile then Canonical_zero else fresh_name ()) else begin"),
 ("NEW standing zero takes a number","let zero = Core.of_b8_bits [|false|] in\n","let zero = Core.of_b8_bits [|false|] in\n          ignore (fresh_name ());\n"),
 ("NEW parts: body named wrongly, the tuple's name","embody id part [||]; id) parts in","embody id name [||]; id) parts in"),
 ("NEW parts: both under one body","let id = -(Array.length parts * w.count + k) in","let id = -(Array.length parts * w.count) in ignore k;"),
 ("NEW parts: bodies of neighbouring payments collide","let id = -(Array.length parts * w.count + k) in","let id = -(w.count + k) in"),
 ("NEW parts: order of the two bodies","tuple ?parts:(if mixed then Some [|qr;rr|] else None) [qr;rr]","tuple ?parts:(if mixed then Some [|rr;qr|] else None) [qr;rr]"),
 ("NEW parts: no bodies at all","tuple ?parts:(if mixed then Some [|qr;rr|] else None) [qr;rr]","tuple ?edges:(if mixed then Some [|0;0|] else None) [qr;rr]"),
 ("NEW subtract digit read after the borrow","let cell = buffer.(place) - digit - !borrow in","let cell = buffer.(place) - digit + !borrow in"),
 ("NEW build limit off by one","(Nat.of_int digits_bound) <= 0 then small n","(Nat.of_int digits_bound) < 0 then small n")]
src=(build/'program.ml').read_text(encoding='utf-8'); f=scratch/f'm{part}'; shutil.rmtree(f,ignore_errors=True); shutil.copytree(build,f)
objs=[m+'.cmx' for m in 'early nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()]
pops=sorted((p.stem for p in ins.glob('*.in')),key=lambda n:(n!='own',n)); done=set(open(sys.argv[7]).read().split('\n')) if len(sys.argv)>7 else set()
for n,(name,x,y) in enumerate(F):
    if n%parts!=part or name in done: continue
    if x and src.count(x)!=1: print(f'NOT PLANTED ({src.count(x)} places)\t{name}',flush=True); continue
    (f/'program.ml').write_text(src.replace(x,y) if x else src,encoding='utf-8'); c=None
    for s in(['-open','Early','-c','program.ml'],['-open','Early','-c','admission.ml'],['-open','Early','-c','driver.ml'],['-o','evaluator',*objs]):
        c=subprocess.run(['ocamlopt','-w','-a',*s],cwd=f,capture_output=True,text=True)
        if c.returncode: print('NOT BUILT\t'+name+'\t'+c.stderr[:300].replace('\n',' '),flush=True); break
    else:
        cells=[]; total=0
        for p in pops:
            if total and x: break        # own starts first; the others are asked only while the fault is silent
            o=subprocess.run([here/'batch',f/'evaluator','0','1','5'],stdin=open(ins/(p+'.in')),capture_output=True,text=True,env={**os.environ,'HASH':'1'}).stdout.splitlines()
            g=(ins/(p+'.good')).read_text().splitlines(); k=sum(u.split('\t')[:3]!=v.split('\t')[:3] for u,v in zip(g,o)); total+=k; cells.append(f'{p} {k}/{len(g)}')
        print(('noticed' if total else 'NOT NOTICED' if x else 'silent, as it must be')+'\t'+name+'\t'+'; '.join(cells),flush=True)
