"""Plants one fault per entry into a copy of the reference evaluator, builds it and runs it on every document. usage: plants.py [KEY...]"""
import concurrent.futures as cf,gzip,json,os,shutil,subprocess,sys
B="/tmp/w/build/"; T=os.environ.get("SETDIR","/tmp/w/repo/compiler/m2/editions/E3/tests/"); W="/tmp/w/sentences/w/"
P={}
def p(k,*edits): P[k]=edits      # (old,new[,which occurrence, 0 = all])
p("n19-counter-from-0",("w.number <- w.number+1; Formed w.number","w.number <- w.number+1; Formed (w.number-1)"))
p("n21-call-moves-counter",("w.activation_id <- w.activation_id+1;","w.activation_id <- w.activation_id+1; w.number <- w.number+1;"))
p("n21-wrong-kind-moves-counter",("let wrong _ _ _ = (if mixed then stage_action","let wrong _ _ _ = (if mixed then ignore (fresh_name ())); (if mixed then stage_action"))
p("n29-formed-none-not-a-case",("| Case_node tag when tag.choice_token = choice.c_token ->","| Case_node tag when tag.choice_token = choice.c_token && not ((match o.reference with Formed _ -> true | _ -> false) && choice.c_name=\"option\" && Nat.equal tag.alternative Nat.zero) ->"))
p("n29-formed-empty-tuple-not-empty",("| Tuple_node 0 -> None\n","| Tuple_node 0 when (match payload with Formed _ -> false | _ -> true) -> None\n"))
p("n34-argument-is-the-inner-value",("(\"argument_reference\", reference_json argument.reference)","(\"argument_reference\", reference_json reference)"))
p("n37-call-keeps-the-bodys-origin",("k { reference = o.reference; witness = Paid paid }","k { reference = o.reference; witness = (match o.witness with Structural (x,_) -> Structural (x,Some paid) | _ -> Paid paid) }"))
p("n41-repeated-number-not-checked-again",("Some (at \"branch-number-out-of-range\" (position, alternative)) else None)\n                 numbered","Some (at \"branch-number-out-of-range\" (position, alternative)) else None)\n                 (List.filteri (fun q (_,a,_) -> not (List.exists (fun (z,b,_) -> z<q && Nat.equal a b) numbered)) numbered)"))
p("n42-no-construction_affordable",("if b8_pair || work_ok then","if work_ok then"))
p("n42-entry-Hold",("(if Option.is_some b8_pool then \"FullHold\" else \"Hold\")","(if kind <> \"entry\" then \"FullHold\" else \"Hold\")"))
p("n48-depth-from-one",("let _loom_ord5_279560_1 = (\"payload_depth\", i depth)","let _loom_ord5_279560_1 = (\"payload_depth\", i (depth+1))"))
p("n60-C-of-the-grant",("\"C\",Json.Num available_construction","\"C\",Json.Num (snd grant)"))
p("n65-origin-visit-1",("let _loom_ord5_267126_1 = (\"visit\", i visit)","let _loom_ord5_267126_1 = (\"visit\", i 1)"))
p("n68-none-without-origin",("(if quoted then origin_fields o else [])","[]"))
p("n66-operand-none-by-payment",("| Structural (origin, Some _) when not quoted -> \"origin\",origin\n","| Structural (origin, Some _) when quoted && not quoted -> \"origin\",origin\n"))
p("n86-latest-0-at-refusal",("if paid then q else Core.last a","if paid then q else zero"))
p("n88-pair-without-this",("if paid then (let _loom_ord5_212672_0 = (Nat.add cw qw)","if paid && kind=\"case\" then (cw,cc) else if paid then (let _loom_ord5_212672_0 = (Nat.add cw qw)"))
p("n90-work-refusal-names-a-hold",("~deficits:(work_short,exact_deficit) ~reached:[]","~deficits:(work_short,exact_deficit) ~reached:[pair (work,Nat.zero)]"))
p("n95-no-pending_arguments-when-none",("\"pending_arguments\", Json.Arr pending_arguments;\n        \"phase\"","\"pending_argumentsx\", Json.Arr pending_arguments;\n        \"phase\""))
p("n96-empty-primitives-shown",("(match !primitive_frames with [] -> [] | stack -> [\"pending_primitives\",Json.Arr (List.rev stack)])","(match !primitive_frames with stack -> [\"pending_primitives\",Json.Arr (List.rev stack)])",0))
p("n96-none-at-before-quote",("\"pending_primitives\", Json.Arr (List.rev !primitive_frames); \"phase\"","\"phase\""))
p("n97-empty-construction-at-before-quote",("@ (match pending_construction with [] -> []\n           | fields","@ (match pending_construction with \n           | fields"))
p("n98-no-pending_loops",("\"pending_loops\", Json.Arr (List.rev !loop_frames);\n","\n"))
p("n99-primitive-at-before-quote",("\"pending_loops\", Json.Arr (List.rev !loop_frames);\n","\"pending_loops\", Json.Arr []; \"primitive\", Json.Null;\n"))
p("n100-phase-HostStop-after-commit",("let row = record true ~phase:\"Commit\" ~terminal","let row = record true ~phase:(if stopped=None then \"Commit\" else \"HostStop\") ~terminal"))
p("n104-callee-forgets-frames",("pending_construction = env.pending_construction; return }","pending_construction = []; return }",0),("pending_arguments = env.pending_arguments;","pending_arguments = [];",0))
p("n106-innermost-first",("env.pending_construction @ [pending]","pending :: env.pending_construction"))
p("n110-frames-without-reads",("\"contribution_reads\", Json.Arr (List.rev reads);\n                \"definition\"","\"contribution_reads\", Json.Arr [];\n                \"definition\""))
p("n117-let-prefix-of-the-read",("if s.admission_mode then [\"bound_at_prefix\", i prefix] else []","if s.admission_mode then [\"bound_at_prefix\", i (ignore prefix; let p = (current ()).count in p)] else []"))
p("n117-let-none-as-paid",("| Structural (origin, _) -> \"initializer_origin\", origin\n         in","| Structural (_, Some p) -> \"initializer_paid_event\", paid_json p | Structural (origin, _) -> \"initializer_origin\", origin\n         in"))
p("n118-visit-1-in-a-binding",("(\"analysis_visit\", i visit)","(\"analysis_visit\", i 1)"))
p("n120-formals-without-definition",("str (site_id target p)) callee.parameters","str p) callee.parameters"))
p("n138-right-digit-first",("fragment \"SizePass\" [\"construction\",Json.Num construction;\"digit_reads\",Json.Arr (List.rev !reads)]","fragment \"SizePass\" [\"construction\",Json.Num construction;\"digit_reads\",Json.Arr !reads]"))
p("n141-wide-index-read",("if arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0","if arity = 0"))
p("n141-index-read-at-arity-0",("if arity = 0 || Nat.compare","if Nat.compare"))
p("n151-short-only-if-always-largest",("else if (((least) = (Nat.zero))) then \"undetermined\"\n        else \"short\"","else if (((least) <> (most))) || least = Nat.zero then \"undetermined\"\n        else \"short\""))
p("n152-set-as-interval",("let set pair = obj [\"kind\",str \"set\";\"members\",Json.Arr (members pair)] in\n          set","let set (x,y) = interval x y in\n          set"))
p("n153-interval-of-one-as-set",("interval low high, low, high, interval (construction_short low) (construction_short high))","(let interval a b = if Nat.equal a b then obj [\"kind\",str \"set\";\"members\",Json.Arr [Json.Num a]] else interval a b in interval low high, low, high, interval (construction_short low) (construction_short high)))"))
p("n152-member-twice",("| first, second when Nat.equal first second -> [Json.Num first]\n","\n"))
p("n165-outside-as-wrong-kind",("publish [checked] \"out-of-range\"","publish [checked] \"wrong-kind\""))
p("n169-equal-difference-0",("(((j) < (0))) then 1,Json.Null","(((j) < (0))) then 1,(i 0)"))
p("n169-all-digits",("else (let _loom_ord5_180649_0 = ((if (((left) < (right))) then 0 else 2)) in","else (let _loom_ord5_180649_0 = ((if (((left) < (right))) then 0 else 2)) in for q=j-1 downto 0 do ignore (read 1 q \"compare\"); ignore (read 2 q \"compare\") done;"))
p("o43-widths-read-digits",("if (((a) <> (b))) then\n      (let","if (((a) <> (b))) then\n      (ignore (read 1 (a-1) \"compare\"); let"))
p("n178-prefix-at-the-select",("(let _loom_ord5_264590_0 = (ledger ()) in\n             let _loom_ord5_264590_1 = (identity","(let _loom_ord5_264590_0 = (ledger ()) in\n             let _loom_ord5_264590_1 = (List.map (fun (k,v) -> if k=\"subject_prefix_before\" then k,i (prefix ()) else k,v) identity"))
p("n180-number-for-position",("(\"branch_position\", i position)","(\"branch_position\", Json.Num tag.alternative)"))
p("n182-activation-of-the-caller",("let _loom_ord5_280077_0 = (\"activation\", i fresh)","let _loom_ord5_280077_0 = (\"activation\", i env.activation)"))
p("n182-no-argument_origin",("| Structural (origin, Some _) -> [\"argument_origin\", origin]\n","\n"))
p("n184-payload-access-before-header",("access \"pattern-header\" position depth reference [\"header\", header_json header];\n              (match header with\n               | Case_node tag when tag.token = expected.token ->\n                 let payload = slot_of reference 1 in\n                 access \"pattern-payload-reference\" position depth","access \"pattern-header\" position depth reference [\"header\", header_json header];\n              (match header with\n               | Case_node tag when tag.token = expected.token ->\n                 let payload = slot_of reference 1 in\n                 access \"pattern-payload-reference\" position (depth+1)"))
p("n185-empty-payload-same-depth",("access \"empty-payload-header\" position (depth + 1)","access \"empty-payload-header\" position depth"))
p("n186-variable-reads-a-header",("let binder = Variable_of (target, index, x) in","let binder = Variable_of (target, index, x) in access \"pattern-header\" position depth reference [\"header\", header_json (header_of reference)];"))
p("n187-rows-backwards",("let bound = List.rev !bound and accesses","let bound = !bound and accesses"))
p("n189-failure-argument-from-0",("shown [\"failure_argument\", i (n + 1)]","shown [\"failure_argument\", i n]"))
p("o3-available-at-the-end",("match (if mixed then (current ()).selected else !sample) with Some x -> x","match (if mixed then (current ()).selected else !sample) with Some (x,_) -> x,Core.available a"))
p("o13-screen-only-with-work",("| Case_of _ -> fail (site_path d.name child) \"analysis as a live primitive operand\"","| Case_of _ when List.assoc \"W\" s.grant <> Nat.zero -> fail (site_path d.name child) \"analysis as a live primitive operand\" | Case_of _ -> ()"))
p("row-undeclared-choice",("report \"undeclared-choice\"","report \"unknown-choice\""))
p("row-pattern-alternative",("\"pattern-alternative-out-of-range\"","\"case-number-out-of-range\""))
p("row-undeclared-pattern-choice",("\"undeclared-pattern-choice\"","\"undeclared-choice\""))
p("row-missing-grant",("\"missing-required-grant\"","\"missing-grant\"",0))
p("row-branch",("\"duplicate-branch-number\"","\"repeated-branch-number\"",0))
p("o36-outstanding-0-at-hold",("\"outstanding_at_stop\",pair q] in\n      let bytes","\"outstanding_at_stop\",pair zero] in\n      let bytes"))
p("o36-commit-stop-before-its-debit",("\"committed_pair\",pair (plus (Core.committed a) q)","\"committed_pair\",pair (Core.committed a)"))
p("o46-null-size-at-the-construction-refusal",("refuse \"ConstructionCheck\" \"construction\" ~requested:(Some construction)","refuse \"ConstructionCheck\" \"construction\" ~requested:None"))
p("o46-null-size-at-the-hold",("let row = make_record \"HostStop\" ~requested:(Some construction)","let row = make_record \"HostStop\" ~requested:None"))
p("o37-after-hold-named-full-hold",("\"after\",str \"hold\";\n        \"scheduled_stage\"","\"after\",str \"full-hold\";\n        \"scheduled_stage\""))
p("o35-no-ConstructionCheck",("fragment \"ConstructionCheck\" [\"affordable\",Json.Bool false;\"deficit\",Json.Num short];","ignore short;"))
p("n52-at-most-64-activations",("w.activation_id <- w.activation_id+1;","w.activation_id <- w.activation_id+1; if not jump && w.activation_id>64 then failwith \"frames\";"))
p("n8-only-W-required",("(has_key \"grant-presence\" \"W\" s.grant) && (has_key \"grant-presence\" \"C\" s.grant)","(has_key \"grant-presence\" \"W\" s.grant)"))
p("n10-any-label-for-hash",("[\"canonical\",\"K0\"; \"hash\",\"H0\"]","[\"canonical\",\"K0\"]"))
p("new-shared-part-read-once",("  let tuple_view extra root =\n","  let tuple_view extra root =\n    let seen = Hashtbl.create 9 in\n"),("| Tuple_node arity ->\n          access extra [\"access\", str \"construction-header\"; \"reference\", reference_json reference];\n          Buffer.add_string b","| Tuple_node arity when Hashtbl.mem seen reference -> ignore arity; Buffer.add_string b \"^\"; advance stack\n      | Tuple_node arity -> Hashtbl.add seen reference ();\n          access extra [\"access\", str \"construction-header\"; \"reference\", reference_json reference];\n          Buffer.add_string b"))
p("new-shared-formed-case-read-once",("  let tuple_view extra root =\n","  let tuple_view extra root =\n    let seen = Hashtbl.create 9 in\n"),("| Case_node tag when e3 s.profile ->\n          access","| Case_node _ when Hashtbl.mem seen reference && (match reference with Formed _ -> true | _ -> false) -> Buffer.add_string b \"^\"; advance stack\n      | Case_node tag when e3 s.profile -> Hashtbl.add seen reference ();\n          access"))
p("new-binders-by-written-name",("(match List.assoc binder env.bindings with","(match snd (List.find (fun (x,_) -> spelling x = spelling binder) env.bindings) with"))
p("new-r0-b0-refused-when-both-in-scope",("let outcome = head 1 rule.patterns arguments held_bodies in","let outcome = head 1 rule.patterns arguments held_bodies in if index=0 && rule.body=\"r0\" && List.exists (fun (b,_,_,_) -> match b with Variable_of (_,_,x) -> x=\"b0\" | _ -> false) !bound then failwith \"two binders\";"))
p("new-unknown-pattern-form-is-a-variable",("| _ -> fail (path j.path \"0\") \"unknown pattern form\"","| _ -> (match xs with [_;x] -> Var (text x) | _ -> fail (path j.path \"0\") \"unknown pattern form\")"))
p("new-unknown-pool-form-is-a-tuple",("| _ -> fail (path j.path \"0\") \"unknown pool entry form\")","| _ -> (match xs with [_;x] -> Tuple_entry (List.map text (items x)) | _ -> fail (path j.path \"0\") \"unknown pool entry form\"))"))
p("new-exit-1-at-a-cut",("| Returned _ | Interrupted _ | Cut _ | Failure _ -> project ());","| Returned _ | Interrupted _ | Cut _ | Failure _ -> project (); (match result with Cut _ -> flush stdout; exit 1 | _ -> ()));"))
p("new-exit-1-at-a-failure",("| Returned _ | Interrupted _ | Cut _ | Failure _ -> project ());","| Returned _ | Interrupted _ | Cut _ | Failure _ -> project (); (match result with Failure _ -> flush stdout; exit 1 | _ -> ()));"))
p("new-no-projection-at-a-stop",("| Conditional _ -> ()\n   | Returned _ | Interrupted _","| Conditional _ | Interrupted _ -> ()\n   | Returned _"))
p("new-bindings-in-one-flat-table-of-written-names",("  let rec eval env occurrence (k : obtained -> unit) : unit =\n","  let flat = Hashtbl.create 9 in\n  let rec eval env occurrence (k : obtained -> unit) : unit =\n"),("(match List.assoc binder env.bindings with","(match (match binder with Branch_of _ | Variable_of _ when Hashtbl.mem flat (spelling binder) -> Hashtbl.find flat (spelling binder) | _ -> List.assoc binder env.bindings) with"),("             eval { env with bindings = (binder, Selected (payload, evidence)) :: env.bindings }","             Hashtbl.replace flat (spelling binder) (Selected (payload, evidence)); eval { env with bindings = (binder, Selected (payload, evidence)) :: env.bindings }"),("             install ();\n             eval { activation = fresh; d = callee;","             install (); List.iter (fun (binder, reference, e, _) -> Hashtbl.replace flat (spelling binder) (Selected (reference, e))) bound;\n             eval { activation = fresh; d = callee;"))
p("new-no-arm-at-r0-beside-a-variable-b0",("  let execute () =\n","  let execute () =\n  List.iter (fun d -> match d.shape with Ruled rs -> List.iteri (fun q r -> let rec go = function Var x -> if List.exists (fun (o,_) -> o = Printf.sprintf \"r%d\" q) d.sites && x=\"b0\" then bad \"one written name\" | Con (_,_,_,l) -> List.iter go l in List.iter go r.patterns) rs | _ -> ()) s.definitions;\n"))
def edit(s,e):
    old,new,*w=e; w=w[0] if w else 1; n=s.count(old)
    if n==0 or (w==1 and n!=1): raise SystemExit("PLANT %r stands %d times"%(old[:70],n))
    return s.replace(old,new)
def build(k):
    f=W+k; shutil.rmtree(f,1); os.makedirs(f)
    for x in os.listdir(B):
        if x.endswith((".cmx",".cmi",".o",".ml",".mli")) : os.symlink(B+x,f+"/"+x)
    s=open(B+"program.ml").read()
    for e in P[k]: s=edit(s,e)
    for x in "program.ml","program.cmx","program.o","admission.cmx","admission.o","admission.cmi","driver.cmx","driver.o","driver.cmi","program.cmi":
        if os.path.lexists(f+"/"+x) and not (x.endswith(".cmi") and os.path.exists(B+x[:-4]+".mli")): os.unlink(f+"/"+x)
    open(f+"/program.ml","w").write(s)
    if not os.path.exists(f+"/admission.ml"): os.symlink(B+"admission.ml",f+"/admission.ml")
    for m in "program","admission","driver":
        r=subprocess.run(["ocamlopt","-open","Compat","-w","-a","-c",m+".ml"],cwd=f,capture_output=True,text=True)
        if r.returncode: return k,"BUILD "+r.stderr[:500]
    L="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
    r=subprocess.run(["ocamlopt","-o","ref","compat.cmx",*[m+".cmx" for m in L]],cwd=f,capture_output=True,text=True)
    if r.returncode: return k,"LINK "+r.stderr[:500]
    return k,run(f+"/ref")
rec={(n,o):t.encode() for n,o,t in map(json.loads,gzip.open(T+"records.jsonl.gz","rt"))}
ex=[json.loads(x) for x in open(T+"expected.jsonl")]
def key(raw):
    try: d=json.loads(raw); k="%s/%s"%(d["batch"],d["start"]); k.encode(); return k
    except Exception: return "x/x"
def run(prog):
    bad=[]
    for r in ex:
        raw=open(T+"documents/"+r["name"]+".json","rb").read()[:-1]
        for o,e in r["answers"].items():
            try: q=subprocess.run([prog,key(raw),o,"program-stdin",str(len(raw))],input=raw,capture_output=True,timeout=20); a=(q.returncode,q.stdout)
            except subprocess.TimeoutExpired: a=("late",b"")
            if a[0]!=e["exit"] or a[1]!=rec.get((r["name"],o),b"") : bad.append(r["name"]); break
            if e["exit"]==2 and " pre-entry faults" in e["words"] and q.stderr.decode().strip()!=e["words"].strip(): bad.append(r["name"]); break
    return bad
if __name__=="__main__":
    os.makedirs(W,exist_ok=True)
    keys=sys.argv[1:] or list(P)
    if keys==["-"]: print(run("/tmp/w/build/ref")); sys.exit()
    old=json.load(open("plants.json")) if os.path.exists("plants.json") else {}
    def one(k):
        try: return build(k)
        except SystemExit as e: return k,str(e)
    with cf.ThreadPoolExecutor(4) as x:
        for k,v in x.map(one,keys):
            old[k]=v; json.dump(old,open(os.environ.get('OUT','plants.json'),'w'),indent=0); print(k, v if isinstance(v,str) else "%d: %s"%(len(v)," ".join(v[:5])),flush=True)
            shutil.rmtree(W+k,1)
    json.dump(old,open(os.environ.get("OUT","plants.json"),"w"),indent=0)
