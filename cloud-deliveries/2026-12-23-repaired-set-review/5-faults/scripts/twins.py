"""The compiled faults that were missed, planted in the evaluator: does the set of 288 or the one of 298 see them there?  And: existing documents, extended."""
import json,subprocess,sys,re
from pathlib import Path
from plant import plant
from evrun import run
S=Path('..').resolve(); p="program.ml"; e="evaluator"
T=[dict(id="T-C01",side=e,file=p,old="Nat.equal selected_visit (Nat.of_int paid.p_visit) then",new="(match int_of_string_opt (Nat.to_decimal selected_visit) with Some n -> n land 0xffffffff = paid.p_visit | None -> false) then"),
 dict(id="T-C03",side=e,file=p,old="let origin = match o.witness with Paid p -> paid_json p | Structural (origin, _) -> origin in\n",new="let origin = paid_json (paid_of o) in\n"),
 dict(id="T-C08",side=e,file=p,old='structure_line "analysis-subject-cut" (ledger () @ identity @ [cause])',new='structure_line "analysis-subject-cut" (ledger () @ (("activation", i (current ()).activation_id) :: List.remove_assoc "activation" identity) @ [cause])'),
 dict(id="T-C10",side=e,file=p,old='| Selected (reference, evidence) -> read ~owner:binder env occurrence "local" evidence reference k)',new='| Selected (reference, evidence) -> let evidence = (match binder, evidence, analysis_counts with Branch_of (d,o,_), Json.Dict fields, Some counts -> obj (("analysis_visit", i (Int64.to_int (Hashtbl.find counts (site_id d o)))) :: List.remove_assoc "analysis_visit" fields) | _ -> evidence) in read ~owner:binder env occurrence "local" evidence reference k)')]
res=[]
for x in T:
    try: r=plant(x,S/'ref-decided-src',Path('ev')/x["id"]).resolve()
    except AssertionError as why: print(x["id"],why); continue
    got={}
    for s in("E3","E3x"):
        q=subprocess.run([sys.executable,'-B','run.py','evaluator',str(r),'-','decided'],cwd=s+'/tests',capture_output=True,text=True)
        got[s]=sorted(set(re.findall(r'^FAILED (\S+?), ',q.stdout,re.M)))
    print(x["id"],got); res.append(dict(x,noticed_by_288=got["E3"],noticed_by_298=got["E3x"]))
json.dump(res,open('twins.json','w'),indent=1,ensure_ascii=False)
