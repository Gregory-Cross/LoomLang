# faults.py SOURCES SET SCRATCH MYDOCS MYANSWERS OWNBUILD OUT [ID...] : plants each fault in a copy of the decided evaluator's sources, rebuilds it,
# runs the author's whole set against it and then my documents. A fault is a dropped or changed check; edits are (file, old text, new text), old text once.
import json,os,shutil,subprocess,sys,re,concurrent.futures as cf
P='program.ml'
F=[]
def f(i,title,*edits): F.append((i,title,[e if len(e)==3 else (P,)+e for e in edits]))
e3list='| "rule_mode" | "guard_mode" | "result_maps" -> fail (path "" k) "field outside %s" tuple_name\n      | _ -> ()) (dictionary doc)\n  end;'
e3head='      | "reading" | "statement" | "fixture_key" | "admission_mode"\n      | "rule_mode"'
# ---- members
f('extra-context','an unknown member of the context is accepted',('"schedule"; "scope"] context;','"schedule"; "scope"; "zz"; "extra"] context;'))
f('extra-descriptors','an unknown member of the descriptors is accepted',('  only ["canonical"; "hash"; "profile"] descriptors;\n',''))
f('extra-grant','an unknown member of the grant is accepted',('  only ["W"; "C"] grant;\n',''))
f('extra-rule','an unknown member of a rule is accepted',('          only ["patterns"; "body"] rule;\n',''))
f('extra-schedule','an unknown member of the schedule is accepted',('          only ["selection"; "after"; "cause"] input;\n',''))
f('member-rule_mode','rule_mode is accepted',(e3list,e3list.replace('"rule_mode" | ','')),(e3head[-20:],e3head[-20:]) if 0 else ('  if s.rule_mode && not s.admission_mode then fail',"  if s.rule_mode && not s.admission_mode && not (e3 s.profile) then fail"))
f('member-guard_mode','guard_mode is accepted',(e3list,e3list.replace('"guard_mode" | ','')),('  if s.guard_mode && not s.rule_mode then fail','  if s.guard_mode && not s.rule_mode && not (e3 s.profile) then fail'))
f('member-result_maps','result_maps is accepted',(e3list,e3list.replace(' | "result_maps"','')))
f('member-statement','statement is accepted',(e3head,e3head.replace(' | "statement"','')),('  if !stated && not is_fueled then fail "/statement" "statement belongs to a start with a reading";\n',''))
f('member-reading','reading is accepted without effect',(e3head,e3head.replace('"reading" | ','')),('  if is_b8 && is_fueled then fail "/reading" "a start has the B8 pool or a B13 reading, not both";\n','  let is_fueled = is_fueled && not is_b8 in\n'))
f('default-declarations','missing declarations count as none',('    let input = (member "declarations" doc) in','    let input = (match optional_field "declarations" doc with Some x -> x | None -> {path="/declarations";raw=Json.Dict []}) in'))
f('default-grant','a missing grant counts as an empty one: a report in place of a document error',('  let grant = (member "grant" doc) in','  let grant = (match optional_field "grant" doc with Some x -> x | None -> {path="/grant";raw=Json.Dict []}) in'))
f('default-cause','a schedule without cause is accepted',('          let cause = word input "cause" in','          let cause = (match optional_field "cause" input with Some x -> text x | None -> "") in'))
# ---- values and forms
f('export','any export is accepted',('  if context "export" <> "b" then fail "/context/export" "this increment defines export b only";\n',''))
f('scope','any scope is accepted',('  if ((((s.scope) <> ("serial-root")))) then fail "/context/scope" "this increment defines the serial root scope only";\n',''))
f('natural-as-string','a string of digits counts as a natural',('    | Json.Num n ->  n\n    | _ -> fail j.path "expected a natural"','    | Json.Num n ->  n\n    | Json.Str x when Nat.of_decimal x <> None -> Option.get (Nat.of_decimal x)\n    | _ -> fail j.path "expected a natural"'))
f('string-as-natural','a natural counts as a string',('    | Json.Str x ->  x\n    | _ -> fail j.path "expected a string"','    | Json.Str x ->  x\n    | Json.Num n -> Nat.to_decimal n\n    | _ -> fail j.path "expected a string"'))
f('null-as-array','null counts as an empty array',('    | _ -> fail j.path "expected an array"','    | Json.Null -> []\n    | _ -> fail j.path "expected an array"'))
f('null-as-object','null counts as an empty object',('    | _ -> fail j.path "expected an object"','    | Json.Null -> []\n    | _ -> fail j.path "expected an object"'))
f('case_of-else-form','an else that is neither a site nor null counts as none',('        | _ -> fail otherwise.path "an else is a site or null" in','        | _ -> None in'))
# ---- pool
f('pool-digit','a digit other than 0 counts as 1',('      | _ -> fail (path payload_input.path (string_of_int index)) "expected a binary digit") in','      | _ -> true) in'))
f('pool-width-zero','a natural without digits is accepted',('    if (((length) = (0))) then\n      fail payload_input.path "empty natural backing";\n',''))
f('pool-cycle','a cycle off every root is accepted',('                    fail (edge ()) "pool reference %s holds itself" child;\n                  (match Hashtbl.find_opt entries child with','                    supply frame (-1) else\n                  (match Hashtbl.find_opt entries child with'))
f('pool-unresolved','a slot off every root may name no entry',('                   | None -> fail (edge ()) "unknown pool reference %s" child','                   | None -> supply frame (-2)'))
f('pool-repeat-case','two equal cases of the pool are accepted',('             if Hashtbl.mem contents descriptor then\n','             if (match descriptor with Written_case _ -> false | _ -> true) && Hashtbl.mem contents descriptor then\n'))
# ---- names
mark=open(os.path.join(sys.argv[1],P)).read(); mark=mark[mark.index('let has_print_mark name ='):]; mark=mark[:mark.index('\nlet ')]
f('mark-ascii','of the six marks only the two angle brackets are refused',(mark,'let has_print_mark name =\n  let has x = let n=String.length x in let rec go i = i+n <= String.length name && (String.sub name i n = x || go (i+1)) in go 0 in\n  has "\\xE2\\x9F\\xA8" || has "\\xE2\\x9F\\xA9"\n'))
f('mark-object','marks are refused in the pair form only',('    if has_print_mark choice then begin','    if s.declaration_list && has_print_mark choice then begin'))
f('name-definition','a definition key may be empty or have a dot',('    if not (name_ok d.name) then','    if false && not (name_ok d.name) then'))
f('name-parameter-empty','a parameter may be empty',('      if not (name_ok p) || p = "entry"','      if not (name_ok (if p="" then "x" else p)) || p = "entry"'))
f('name-parameter-dot','a parameter may have a dot',('      if not (name_ok p) || p = "entry"','      if p = "" || p = "entry"'))
f('name-parameter-site','a parameter may have the name of a site',('                                            List.mem_assoc (_loom_ord4_74737_0) (_loom_ord4_74737_1)) then','                                            false && List.mem_assoc (_loom_ord4_74737_0) (_loom_ord4_74737_1)) then'))
f('name-parameter-repeat-plain','two equal parameters are refused in a ruled definition only',('    if not (distinct_at "parameter-domain" d.parameters) then','    if (match d.shape with Ruled _ -> true | _ -> false) && not (distinct_at "parameter-domain" d.parameters) then'))
f('name-site-dot','a site key may have a dot',('      if not (name_ok occurrence) || occurrence = "entry"','      if occurrence = "" || occurrence = "entry"'))
f('name-variable-empty','a pattern variable may be empty',('           | Var x -> if not (name_ok x) then','           | Var x -> if x<>"" && not (name_ok x) then'))
# ---- entry
f('entry-ruled','the entry may be a ruled definition (it then fails inside)',('   | Ruled _ -> fail (definition_path entry.name ^ "/rules") "the entry must be a definition with a root, not one by rules");','   | Ruled _ -> ());'))
f('entry-binary','the entry may have two parameters (the second is never bound)',('  if (((entry_count) <> (1))) then','  if (((entry_count) < (1))) then'))
f('offered-none','no offered handle passes this check',('  if (((count) <> (1))) then reject_entry false;','  if (((count) > (1))) then reject_entry false;'))
# ---- tree and scope
f('shared-get','the two positions of get may name one child',('      | Get (left, right) -> List.iter (walk scope) [left;right]','      | Get (l,r) when l = r -> walk scope l\n      | Get (left, right) -> List.iter (walk scope) [left;right]'))
f('shared-tuple','two fields of a tuple may name one child',('      | Tuple members -> List.iter (walk scope) members','      | Tuple members -> List.iter (walk scope) (List.sort_uniq compare members)'))
f('scope-let-initializer','a let binder is in scope in its own initializer',('        walk scope initializer_;','        walk (Let_of (d.name, occurrence) :: scope) initializer_;'))
f('scope-subject','the first arm binding is in scope in the subject',('        walk scope subject;','        walk (Branch_of (d.name, occurrence, 0) :: scope) subject;'))
f('scope-other-arm','every arm sees the bindings of all arms',('walk (Branch_of (d.name, occurrence, position) :: scope) body)','walk (Branch_of (d.name, occurrence, position) :: List.filter_map (fun (q,_,_) -> if q<>position then Some (Branch_of (d.name, occurrence, q)) else None) (Branch_map.entries branches) @ scope) body)'))
f('scope-other-rule','a rule body sees the variables of all rules',('         (let _loom_ord4_80671_0 = ((List.map (fun x -> Variable_of (d.name, index, x)) (List.concat_map pattern_variables rule.patterns))) in','         (let _loom_ord4_80671_0 = (List.concat (List.mapi (fun index rule -> List.map (fun x -> Variable_of (d.name, index, x)) (List.concat_map pattern_variables rule.patterns)) rules)) in'))
f('literal-dangling','a literal without a pool entry is accepted where no run comes',('      | Literal r -> if not (match','      | Literal r -> if d.name = s.entry && not (match'),('                match Hashtbl.find entries r with\n                | Nat_entry _ -> ()','                match (try Hashtbl.find entries r with Not_found -> Tuple_entry []) with\n                | Nat_entry _ -> ()'))
f('call-few','too few arguments are accepted',('        if (((count) <> (expected))) then\n          (let _loom_ord4_77990_0','        if (((count) > (expected))) then\n          (let _loom_ord4_77990_0'))
f('call-unknown','a call of an unknown definition is accepted where no run comes',('        let found = (find_definition s target) in','        let found = (try find_definition s target with Malformed _ when d.name <> s.entry -> List.find (fun x -> List.length x.parameters = List.length arguments) s.definitions) in'))
# ---- forms of sites
f('form-old-add','the older spelling ["add",l,r] is accepted',('  | ("add" | "sub") as op when tuple_mode ->','  | ("add" | "sub") as op when tuple_mode || e3_mode ->'))
f('form-loop','a loop is accepted where no run comes',('  | spelling when is_fueled && (((spelling) = ("for"))) ->','  | spelling when (is_fueled || e3_mode) && (((spelling) = ("for"))) ->'))
f('form-prim-one','a prim with one operand takes it twice',('      let first, (second, ()) = unpack arguments two (items arguments) in\n      let left = text first in\n      let right = text second in\n      (match text operation with\n       | "add"','      let first, (second, ()) = (match items arguments with [x] -> x,(x,()) | xs -> unpack arguments two xs) in\n      let left = text first in\n      let right = text second in\n      (match text operation with\n       | "add"'))
# ---- schedule
f('schedule-definition','a stop in an unknown definition is accepted',('      | None, _ -> fail (definition_path name) "unknown definition %s" name\n      | Some _, `Priced -> ()','      | None, _ -> ()\n      | Some _, `Priced -> ()'))
f('schedule-site','a stop at an unknown site is accepted',('      | Some _, `Priced -> ()\n','      | Some _, (`Priced | `Missing) -> ()\n'))
f('schedule-analysis','an analysis counts as a priced target of a stop',("              | Some (Let _ | Case_of _ | For _) -> `Structural\n              | Some _ -> `Priced in","              | Some (Case_of _) -> if s.intervention <> None then `Priced else `Structural\n              | Some (Let _ | For _) -> `Structural\n              | Some _ -> `Priced in"))
# ---- reader
J='json_in.ml'
f('reader-control','control bytes in strings are accepted',(J,'      if byte < 0x20 then fail path "control byte in a string";\n',''))
f('reader-leading-zero','02 is read as 2',(J,"      if text.[start] = '0' && !pos < n && text.[!pos] >= '0' && text.[!pos] <= '9' then\n        fail path \"noncanonical natural\";\n","      while text.[!pos-1]='0' && !pos < n && text.[!pos] >= '0' && text.[!pos] <= '9' && !pos-1=start+(!pos-1-start) && String.for_all ((=) '0') (String.sub text start (!pos-start)) do incr pos done;\n"),(J,'(match Nat.of_decimal (String.sub text start (!pos - start)) with','(match Nat.of_decimal (let x=String.sub text start (!pos - start) in let k=ref 0 in while !k < String.length x-1 && x.[!k]=\'0\' do incr k done; String.sub x !k (String.length x - !k)) with'))
f('reader-trailing','what follows the document is ignored',(J,'    if !pos <> n then fail [] "trailing bytes";\n',''))
f('reader-overlong','overlong forms are accepted',(J,'    if lead < 0xc2 || lead > 0xf4','    if lead < 0xc0 || lead > 0xf4'))
f('reader-above','scalars above U+10FFFF are accepted',(J,'(if lead = 0xf4 then 0x8f else 0xbf)','0xbf'))
f('reader-lone','a lone continuation byte is accepted',(J,'    if lead < 0xc2 || lead > 0xf4 then fail path "invalid UTF-8";\n    incr pos;\n    if lead <= 0xdf then rest ()','    if lead > 0xf4 then fail path "invalid UTF-8";\n    incr pos;\n    if lead < 0xc2 then () else if lead <= 0xdf then rest ()'))
f('reader-depth-64','64 open containers are refused',(J,'let depth_bound = 64','let depth_bound = 63'))
f('reader-true','true is read as 1 and false as 0',(J,"    | 'n' ->\n","    | 't' when !pos+4<=n && String.sub text !pos 4=\"true\" -> pos := !pos+4; Json.Num (Nat.of_int 1)\n    | 'f' when !pos+5<=n && String.sub text !pos 5=\"false\" -> pos := !pos+5; Json.Num Nat.zero\n    | 'n' ->\n"))
# ---- bounds
f('bound-reserved-labels','no bound on reserved labels',('                if !steps > walk_bound then begin','                if !steps > walk_bound && not reserved then begin'))
f('bound-reserved-grounds','no bound on reserved grounds',('          if !reserved_total > walk_bound then excess r\n',''))
f('bound-shared','offered and literal walks have a bound each',('      List.iter (fun d -> List.iter (function\n        | occurrence, Literal r ->\n            walk false','      steps := 0;\n      List.iter (fun d -> List.iter (function\n        | occurrence, Literal r ->\n            walk false'))
# ---- pre-entry
f('grant-W','only a missing C is reported',('    if (has_key "grant-presence" "W" s.grant) && (has_key "grant-presence" "C" s.grant) then []','    if (has_key "grant-presence" "C" s.grant) then []'))
f('grant-C','only a missing W is reported',('    if (has_key "grant-presence" "W" s.grant) && (has_key "grant-presence" "C" s.grant) then []','    if (has_key "grant-presence" "W" s.grant) then []'))
f('cause-duplicate-declaration','another word for duplicate-choice-declaration',('then [fault "duplicate-choice-declaration"]','then [fault "duplicate-declaration"]'))
f('cause-root-range','another word for root-case-number-out-of-range',('                  if range then note "root-case-number-out-of-range";','                  if range then note "case-number-out-of-range";'))
f('cause-analysis-choice','another word for undeclared-analysis-choice',('                located_only "undeclared-analysis-choice" (locus ()) ["choice",str written] :: repeated','                located_only "undeclared-choice" (locus ()) ["choice",str written] :: repeated'))
f('cause-branch-range','another word for branch-number-out-of-range',('                 then Some (at "branch-number-out-of-range" (position, alternative)) else None)','                 then Some (at "case-number-out-of-range" (position, alternative)) else None)'))
f('locus-empty-rules','an empty rule list is reported at a rule head',('located_only "empty-rule-definition" ["definition", str d.name; "kind", str "definition"] []','located_only "empty-rule-definition" ["definition", str d.name; "kind", str "rule-head"; "rule", i 0] []'))
f('locus-builtin','a reserved root is reported as an input',('walk true (obj ["kind",str "builtin"; "reference",str r]) r)','walk true (obj ["kind",str "input"; "reference",str r]) r)'))
f('locus-rule-selection','a missing rule-selection row is reported as an occurrence',('[missing "rule-selection" ["kind",str "definition"; "definition",str d.name]]','[missing "rule-selection" ["kind",str "occurrence"; "definition",str d.name; "occurrence",str "entry"]]'))
f('literal-unused','literals of definitions other than the entry are not walked',('        | _ -> ()) d.sites) s.definitions;\n      steps := 0;','        | _ -> ()) d.sites) (List.filter (fun d -> d.name = s.entry) s.definitions);\n      steps := 0;'))
f('select-structural','a let or an analysis can be selected',("              | Some (Let _ | Case_of _ | For _) -> `Structural\n              | Some _ -> `Priced in","              | Some (Let _ | Case_of _ | For _) -> if s.intervention = None then `Priced else `Structural\n              | Some _ -> `Priced in"))
f('select-definition','an unknown selected definition counts as structural',("      | [] -> None, `Missing\n      | d :: rest when d.name <> name","      | [] -> None, (if s.intervention = None then `Structural else `Missing)\n      | d :: rest when d.name <> name"))
f('builtin-truth','truth may be declared again',('          if (has_key "ground-declaration-builtin" choice builtins)','          if choice <> "truth" && (has_key "ground-declaration-builtin" choice builtins)') if 0 else ('((if (has_key "ground-declaration-builtin" choice builtins) then','((if choice <> "truth" && (has_key "ground-declaration-builtin" choice builtins) then'))
# ---- operand
f('live-length','the operand of length is not looked at',('            | _, Length x -> check x; None','            | _, Length _ -> None'))
f('live-get-subject','the subject of get is not looked at',('            | _, (Primitive (_, (l,r)) | Get (l,r) | Sum','            | _, Get (_,r) -> check r; None\n            | _, (Primitive (_, (l,r)) | Sum'))
f('live-compare-second','the second operand of compare is not looked at',('            | _, (Primitive (_, (l,r)) | Get (l,r) | Sum','            | _, Primitive (_, (l,_)) -> check l; None\n            | _, (Get (l,r) | Sum'))
f('live-sub-second','the second operand of sub is not looked at',(' | Get (l,r) | Sum (l,r) | Subtract (l,r)) ->\n                check l; check r; None',' | Get (l,r) | Sum (l,r)) ->\n                check l; check r; None\n            | _, Subtract (l,_) -> check l; None'))
f('live-add-first','the first operand of add is not looked at',(' | Get (l,r) | Sum (l,r) | Subtract (l,r)) ->\n                check l; check r; None',' | Get (l,r) | Subtract (l,r)) ->\n                check l; check r; None\n            | _, Sum (_,r) -> check r; None'))
# ---- cuts and stops
w1='        let _, check, quoted, view = prepare_check false in\n        refuse "work" check quoted view'
for k,t in (('entry','top entry'),('local','local read'),('literal','literal read'),('get','get'),('length','length'),('case','case')):
    f('cut-work-'+k,'a cut by work at a %s names construction as its axis'%t,(w1,w1.replace('refuse "work"','refuse (if kind="%s" then "construction" else "work")'%k)))
c1='        else refuse "construction" check quoted view'
for k in ('tuple','length'): f('cut-construction-'+k,'a cut by construction at %s names work'%k,(c1,c1.replace('"construction"','(if kind="%s" then "work" else "construction")'%k)))
b1='refuse phase (if affordable then "construction" else "work") (Some (deficit c))'
f('cut-work-wrong-kind','a cut by work of a wrong-kind add, sub or compare has the phase PairCheck',(b1,'refuse "PairCheck" (if affordable then "construction" else "work") (Some (deficit c))'))
f('cut-construction-compare','a cut by construction at compare names work',(b1,'refuse phase "work" (Some (deficit c))'))
f('stop-quote-access','no stop before the quote of get or length',('    match s.intervention with\n    | Some { target = (d, o, v); before_quote = true; cause; _ }\n      when (((d) = (definition))) &&','    match s.intervention with\n    | Some { target = (d, o, v); before_quote = true; cause; _ }\n      when kind <> "get" && kind <> "length" && (((d) = (definition))) &&'))
f('stop-quote-compare','no stop before the quote of compare',('    if e3 s.profile then before_quote ~definition ~occurrence ~kind ~visit\n','    if false then before_quote ~definition ~occurrence ~kind ~visit\n'))
f('stop-hold-wrong-kind','a stop at the hold of a wrong-kind add, sub or compare is not taken',('    Core.reserve view hold c;\n    take_hold view ready;','    Core.reserve view hold c;\n    (match plan.route with B8.Wrong_kind -> () | _ -> take_hold view ready);'))
f('stop-commit-compare','a stop at the commit of compare or a wrong kind keeps the stop out of the terminal',('      let terminal = ["commit",where] @ (match stopped with None -> [] | Some (_,stop) -> ["stop",stop]) in\n      publish_paid view hold site paid q stopped\n        (make_record "Commit" primitive Nat.zero (Some Nat.zero) (Some q) terminal)','      let terminal = ["commit",where] in\n      publish_paid view hold site paid q stopped\n        (make_record "Commit" primitive Nat.zero (Some Nat.zero) (Some q) terminal)'))
sc='        if (((d) = (definition))) &&\n           (((o) = (occurrence))) &&\n           (((v) = (Nat.of_int visit))) then Some timer.cause else None'
f('stop-hold-ruled-matcher','a stop at the commit of a ruled call writes a matcher line',('      with Stopped (_, _, visit) as stop ->','      with Boundary _ as stop when (match callee.shape,s.intervention with Ruled _,Some t -> t.after_commit | _ -> false) ->\n        selection 1 ["phase", str "WorkCheck"; "selection", str "unreached"]; raise stop\n      | Stopped (_, _, visit) as stop ->'))
f('stop-unreached-refused','a run whose stop is never reached ends as an internal fault',('       | Some reference -> Returned reference','       | Some _ when s.intervention <> None -> failwith "scheduled stop not reached"\n       | Some reference -> Returned reference'))
f('stop-refused-event','a stop at the hold of a refused event is taken in place of the cut',(w1,'''        let _, check, quoted, view = prepare_check false in
        (match scheduled definition occurrence visit false with Some cause -> raise (Boundary (cause,host_stop definition occurrence visit false cause)) | None -> ());
        refuse "work" check quoted view'''))
f('failure-through-let','a failure in the initializer of a let, in an argument or a payload is written as a cut',('    | Failed (definition, arguments) ->\n      propagate "failure"','    | Failed (_, _) when s.definitions |> List.exists (fun d -> d.name = s.entry && List.exists (fun (_,n) -> match n with Let _ -> true | _ -> false) d.sites) -> Cut "work"\n    | Failed (definition, arguments) ->\n      propagate "failure"'))
if __name__=='__main__':
    src,suite,scratch,mydocs,myans,ownbuild,out=sys.argv[1:8]; only=set(sys.argv[8:])
    old={r['name']:r for r in map(json.loads,open(myans))}
    done={r['fault']:{k:r[k] for k in ('set_failed','set_exit')} for r in map(json.loads,open(out)) if 'set_failed' in r} if os.path.exists(out) else {}
    out+='.new'
    here=os.path.dirname(os.path.abspath(__file__))
    def one(x):
        i,title,edits=x; d=os.path.join(scratch,i); r=dict(fault=i,title=title)
        shutil.rmtree(d,ignore_errors=True); shutil.copytree(src,d)
        for n,a,b in edits:
            p=os.path.join(d,n); s=open(p).read()
            if s.count(a)!=1: r['error']='old text %d times: %s'%(s.count(a),a[:60]); return r
            open(p,'w').write(s.replace(a,b))
        os.remove(os.path.join(d,'ref'))
        b=subprocess.run(['bash',ownbuild,d],capture_output=True,text=True)
        if not os.path.exists(d+'/ref'): r['error']='build: '+(b.stderr+b.stdout)[-400:]; return r
        if i in done: r.update(done[i])
        else:
          t=subprocess.run([sys.executable,'-B',suite+'/run.py','evaluator',d+'/ref','-','decided'],capture_output=True,text=True)
          r['set_failed']=sorted(set(re.findall(r'^FAILED (\S+), ',t.stdout,re.M))); r['set_exit']=t.returncode
        a=d+'/answers.jsonl'; q=subprocess.run([sys.executable,'-B',here+'/ask.py',d+'/ref',mydocs,a],capture_output=True,text=True)
        if q.returncode: r['error']=q.stderr[-200:]; return r
        seen=[]
        for m in map(json.loads,open(a)):
            for o in ('ordinary','linked-exact'):
                if m[o]!=old[m['name']][o]: seen.append((m['name'],m[o]['ending'])); break
        r['mine']=seen; shutil.rmtree(d); return r
    todo=[x for x in F if not only or x[0] in only]
    with cf.ThreadPoolExecutor(4) as p, open(out,'a') as g:
        for r in p.map(one,todo):
            g.write(json.dumps(r,ensure_ascii=False)+'\n'); g.flush()
            print(r['fault'],'|',r.get('error') or 'SET sees: %d %s | MINE: %d %s'%(len(r['set_failed']),r['set_failed'][:3],len(r['mine']),r['mine'][:4]),flush=True)
