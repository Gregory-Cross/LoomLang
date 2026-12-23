"""Drop the ONE check a refused document names, build the evaluator, run the document. Is the drop seen by the exit code alone?
Usage: python3 -I mutants.py BASE_SOURCES WORK DOCUMENTS OUT.jsonl"""
import sys,os,json,re,subprocess,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import repairs_run as rr
BASE,W,D,OUT=sys.argv[1:5]
FILES="admission.mli nat.mli program.mli resolved_graph.mli json.mli core.mli arithmetic.mli resolved_graph.ml nat.ml json.ml core.ml arithmetic.ml probe_switch.ml json_in.mli json_in.ml admission.ml program.ml driver.ml".split()
P='program.ml';J='json_in.ml'
# name:(what is dropped, [(file, old regex, new)], [documents])
M={
'argument-count':('number of arguments',[(P,r'if \(\(\(count\) <> \(expected\)\)\) then\n(\s*)\(let _loom_ord4_77990_0',r'if false then\n\1(let _loom_ord4_77990_0')],['a-call-has-no-argument-too-few','a-wrong-arity-precedes-a-missing-grant']),
'call-target':('a call names a definition',[(P,r'let found = \(find_definition s target\) in',r'let target = if List.exists (fun d -> d.name = target) s.definitions then target else s.entry in let found = find_definition s target in'),(P,r'label = target \}, arguments\)',r'label = (if List.exists (fun d -> d.name = target) s.definitions then target else s.entry) }, arguments)')],['a-call-names-a-definition']),
'unbound-local':('a local with no binder in scope',[(P,r'\| \[\] -> \(let _loom_ord4_77099_0.*?occurrence\)\n',r'| [] -> Hashtbl.replace resolved occurrence (Parameter_of (d.name,written))\n')],['a-dead-rule-body-reads-an-unbound-local','an-unbound-local-precedes-a-missing-grant','a-rule-body-does-not-see-another-rule','a-subject-does-not-see-the-arm-binding','an-arm-does-not-see-another-arms-binding','an-initializer-does-not-see-its-own-let']),
'subject-sees-arms':('scope: the subject sees every arm binder',[(P,r'walk scope subject;',r'walk (List.map (fun (q,_,_) -> Branch_of (d.name, occurrence, q)) (Branch_map.entries branches) @ scope) subject;')],['a-subject-does-not-see-the-arm-binding']),
'arms-see-arms':('scope: each arm sees every arm binder',[(P,r'\(fun \(position, _, body\) -> walk \(Branch_of \(d\.name, occurrence, position\) :: scope\) body\)',r'(fun (_, _, body) -> walk (List.map (fun (q,_,_) -> Branch_of (d.name, occurrence, q)) (Branch_map.entries branches) @ scope) body)')],['an-arm-does-not-see-another-arms-binding']),
'initializer-sees-let':('scope: the initializer sees its let',[(P,r'(\| Let \(initializer_, body\) ->\n\s*)walk scope initializer_;(\n\s*walk \(Let_of)',r'\1walk (Let_of (d.name, occurrence) :: scope) initializer_;\2')],['an-initializer-does-not-see-its-own-let']),
'rules-see-rules':('scope: a rule body sees the variables of every rule',[(P,r'\(List\.map \(fun x -> Variable_of \(d\.name, index, x\)\) \(List\.concat_map pattern_variables rule\.patterns\)\)',r'(List.concat (List.mapi (fun q (r:rule) -> List.map (fun x -> Variable_of (d.name, q, x)) (List.concat_map pattern_variables r.patterns)) rules))')],['a-rule-body-does-not-see-another-rule']),
'utf8-overlong-3':('E0 takes 80..9F',[(J,r'if lead = 0xe0 then 0xa0 else 0x80',r'if lead = 0xe0 then 0x80 else 0x80')],['a-form-of-three-bytes-that-is-too-long']),
'utf8-overlong-2':('C0 and C1 start a scalar',[(J,r'lead < 0xc2',r'lead < 0xc0')],['reader-no-overlong-form']),
'control-byte':('bytes below 20 in strings',[(J,r'if byte < 0x20 then fail path "control byte in a string";','')],['reader-no-control-byte']),
'leading-zero':('the first test for a leading zero',[(J,r"if text\.\[start\] = '0' && !pos < n.*?\n\s*fail path \"noncanonical natural\";",'')],['reader-no-leading-zero']),
'leading-zero-both':('both tests for a leading zero',[(J,r"if text\.\[start\] = '0' && !pos < n.*?\n\s*fail path \"noncanonical natural\";",''),(J,r'\| None -> fail path "noncanonical natural"\)',r'| None -> Json.Num (Option.get (Nat.of_decimal (string_of_int (int_of_string (String.sub text start (!pos - start)))))))')],['reader-no-leading-zero']),
'trailing':('nothing after the document',[(J,r'if !pos <> n then fail \[\] "trailing bytes";','')],['reader-nothing-after-the-document']),
'grant-required':('the member grant',[(P,r'let grant = \(member "grant" doc\) in',r'let grant = (match optional_field "grant" doc with Some g -> g | None -> {path="/grant"; raw=Json.Dict []}) in'),],['a-grant-is-required']),
'literal-target':('a literal names a pool entry',[(P,r'\| Literal r -> if not \(match s\.tuple_input',r'| Literal r -> if false && not (match s.tuple_input')],['a-literal-names-an-entry','a-literal-outside-the-pool-precedes-a-missing-grant']),
'string':('strings are strings',[(P,r'\| _ -> fail j\.path "expected a string"',r'| Json.Num n -> Nat.to_decimal n | _ -> fail j.path "expected a string"')],['a-number-is-no-string']),
'natural':('naturals are numerals',[(P,r'\| _ -> fail j\.path "expected a natural"',r'| Json.Str x when Nat.of_decimal x <> None -> Option.get (Nat.of_decimal x) | _ -> fail j.path "expected a natural"')],['a-numeral-in-quotes-is-no-natural']),
'members':('other members anywhere',[(P,r'if not \(List\.mem k names\) && not \(extension k\) then begin',r'if not (extension k) && false then begin')],['a-rule-has-no-other-member','a-schedule-has-no-other-member','the-context-has-no-other-member','the-descriptors-have-no-other-member','the-grant-has-no-other-member']),
'cause':('the member cause',[(P,r'let cause = word input "cause" in',r'let cause = (match optional_field "cause" input with Some c -> text c | None -> "") in')],['a-schedule-names-its-cause']),
'pool-reference':('a slot names a pool entry',[(P,r'\| None -> fail \(edge \(\)\) "unknown pool reference %s" child',r'| None -> supply frame (-1)')],['a-slot-of-the-pool-names-an-entry']),
'stop-target':('the target of a stop is priced',[(P,r'\| Some _, _ -> fail \(at \^ "/1"\) "no priced event at %s\.%s" name occurrence\)',r'| Some _, _ -> ())')],['a-stop-names-a-written-site','a-stop-names-no-analysis']),
'node-add':('add is no node',[(P,r'\| \("get" \| "add"\) when \(e3_mode && tag = "get"\)',r'| ("get" | "add") when e3_mode')],['add-is-written-as-prim']),
'digit':('digits are 0 and 1',[(P,r'\| _ -> fail \(path payload_input\.path \(string_of_int index\)\) "expected a binary digit"',r'| _ -> true')],['binary-digits-are-0-and-1']),
'width-zero':('a width is positive',[(P,r'if \(\(\(length\) = \(0\)\)\) then\n\s*fail payload_input\.path "empty natural backing";','')],['binary-has-a-digit']),
'print-mark':('marks in a choice name',[(P,r'if has_print_mark choice then begin',r'if false then begin')],['choice-name-has-no-dot-written-as-an-object']),
'name-dot':('no dot in names',[(P,r'let name_ok x = x <> "" && not \(String\.contains x \'\.\'\)',r'let name_ok x = x <> ""')],['definition-key-has-no-dot','parameter-has-no-dot','site-key-has-no-dot']),
'name-empty':('names are not empty',[(P,r'let name_ok x = x <> "" && not \(String\.contains x \'\.\'\)',r"let name_ok x = not (String.contains x '.')")],['parameter-is-not-empty','pattern-variable-is-not-empty']),
'parameter-site':('a parameter has no name of a site',[(P,r'if not \(name_ok p\) \|\| p = "entry" \|\| \(let',r'if not (name_ok p) || p = "entry" || false && (let')],['parameter-has-not-the-name-of-a-site']),
'unique-content':('one content one entry',[(P,r'if Hashtbl\.mem contents descriptor then\n\s*fail',r'if false then\n fail')],['equal-cases-in-the-pool-are-refused']),
'cycle':('no cycle in the pool',[(P,r'if Hashtbl\.mem active child then\n\s*fail \(edge \(\)\) "pool reference %s holds itself" child;\n(\s*)\(match',r'if Hashtbl.mem active child then supply frame (-1) else\n\1(match')],['the-pool-has-no-cycle']),
'walk-bound':('100,000 visits',[(P,r'if !steps > walk_bound then begin',r'if false then begin')],['offered-and-literal-walks-share-one-bound']),
'walk-not-shared':('the bound counts each root alone',[(P,r'let walk reserved root start =',r'let walk reserved root start = if not reserved then steps := 0;')],['offered-and-literal-walks-share-one-bound']),
'ground-bound':('100,000 reserved grounds',[(P,r'if !reserved_total > walk_bound then excess r',r'()'),(P,r'reserved_total := min \(walk_bound \+ 1\) \(!reserved_total \+ n\)',r'reserved_total := !reserved_total + n')],['reserved-grounds-have-a-bound']),
'entry-ruled':('the entry has no rules',[(P,r'\| Ruled _ -> fail \(definition_path entry\.name \^ "/rules"\) "the entry must be a definition with a root, not one by rules"\)',r'| Ruled _ -> ())')],['the-entry-has-no-rules']),
'entry-arity':('the entry has one parameter',[(P,r'if \(\(\(entry_count\) <> \(1\)\)\) then reject_entry true else begin',r'if false then reject_entry true else begin')],['the-entry-has-one-parameter']),
'export':('export b',[(P,r'if context "export" <> "b" then',r'if false then')],['the-export-is-b']),
'scope':('scope serial-root',[(P,r'if \(\(\(\(s\.scope\) <> \("serial-root"\)\)\)\) then',r'if false then')],['the-scope-is-serial-root']),
'b14-left':('B14 looks at the right operand only',[(P,r'check l; check r; None',r'check r; None')],['the-first-operand-of-add-is-an-analysis']),
'b14-right':('B14 looks at the left operand only',[(P,r'check l; check r; None',r'check l; None')],['the-second-operand-of-compare-is-an-analysis','the-second-operand-of-sub-is-an-analysis']),
'b14-partly':('a head with one variable ends the live rules',[(P,r'(\(\(\(\(count\) = \(expected\)\)\)\)\n  && )List\.for_all \(function Var _ -> true \| Con _ -> false\) rule\.patterns',r'\1List.exists (function Var _ -> true | Con _ -> false) rule.patterns')],['the-screen-passes-a-head-that-is-partly-a-variable']),
'e3-members':('the list of excluded members of edition 3',[(P,r'\| "rule_mode" \| "guard_mode" \| "result_maps" -> fail \(path "" k\) "field outside %s" tuple_name\n(\s*\| _ -> \(\)\) \(dictionary doc\)\n\s*end;)',r'| "rule_mode" | "guard_mode" | "result_maps" -> ()\n\1')],['there-are-no-result-maps','there-is-no-guard-mode','there-is-no-reading','there-is-no-rule-mode','there-is-no-statement']),
'e3-members-and-older-checks':('the same list and the two older checks of reading and statement',[(P,r'\| "rule_mode" \| "guard_mode" \| "result_maps" -> fail \(path "" k\) "field outside %s" tuple_name\n(\s*\| _ -> \(\)\) \(dictionary doc\)\n\s*end;)',r'| "rule_mode" | "guard_mode" | "result_maps" -> ()\n\1'),(P,r'let is_fueled = !fueled in\n',r'let is_fueled = !fueled && not is_b8 in\n'),(P,r'if !stated && not is_fueled then',r'if false then')],['there-is-no-reading','there-is-no-statement']),
'loop':('for is no node',[(P,r'\| spelling when is_fueled && \(\(\(spelling\) = \("for"\)\)\) ->',r'| spelling when (((spelling) = ("for"))) ->')],['there-is-no-loop']),
'tree':('one parent for each site',[(P,r'if \(e3 s\.profile \|\| Option\.is_none s\.builtin_pool\) && Hashtbl\.mem seen occurrence then',r'if false then')],['two-fields-share-no-site']),
}
KEYS={'a-form-of-three-bytes-that-is-too-long':b'\xe0\x80\xaf/1',**{n:b'freeze/'+n.encode() for n in('reader-no-overlong-form','reader-no-control-byte','reader-no-leading-zero','reader-nothing-after-the-document')}}
names=[json.loads(l) for l in open('blind-answers.jsonl')]
need={a['document'] for a in names if a['kind']=='refused'}
got={d for m in M.values() for d in m[2]}
print('refused documents without a mutant:',sorted(need-got),'unknown:',sorted(got-need))
shutil.rmtree(W,ignore_errors=True)
def build(dst):
    env=dict(os.environ)
    p=subprocess.run(['ocamlopt','-w','-a','-c','compat.ml'],cwd=dst,capture_output=True)
    return subprocess.run(['ocamlopt','-w','-a','-open','Compat','-o','ref','compat.cmx']+FILES,cwd=dst,capture_output=True,text=True)
with open(OUT,'w') as out:
    for m,(what,ed,docs) in M.items():
        dst=W+'/'+m; os.makedirs(dst)
        for f in FILES+['compat.ml']: shutil.copy(BASE+'/'+f,dst)
        for f,o,n in ed:
            t=open(dst+'/'+f).read(); t2,c=re.subn(o,n,t,flags=re.S); assert c==1,(m,f,c); open(dst+'/'+f,'w').write(t2)
        b=build(dst)
        if b.returncode: print('NOT BUILT',m,b.stderr[:600]); continue
        for d in docs:
            doc=open(D+'/'+d+'.json','rb').read()[:-1]; row=dict(mutant=m,dropped=what,document=d)
            for obs in('ordinary','linked-exact'):
                was=rr.run(BASE+'/ref',doc,obs)
                try: a=rr.run(dst+'/ref',doc,obs)
                except subprocess.TimeoutExpired: a=(None,None,'timeout')
                assert was[0]==2,(d,was); k=rr.run(dst+'/ref',doc,obs,KEYS.get(d)) if d in KEYS else a
                row[obs]=dict(before=was,after=a,after_with_the_real_key=k,seen_by_exit_with_the_real_key=k[0]!=2,seen_by_exit=a[0]!=2,seen_by_words=a!=was)
            out.write(json.dumps(row,ensure_ascii=False)+'\n'); print(m,'|',d,'|',row['ordinary']['after'],('REAL KEY '+str(row['ordinary']['after_with_the_real_key'])) if d in KEYS else '','' if row['ordinary']['seen_by_exit'] else '<<< EXIT 2 STAYS')
        shutil.rmtree(dst)
