"""Frozen single-rule source mutations.
Each generated executable has one constant selector. Most alternatives mutate canonical output evidence only;
direct mutations change computation. Names below are replacements when not exact original hypothesis.
"""
DIRECT={
1:('let cell = left + right + !carry in','let cell = if Fault.which = 1 then (left lor right) + !carry else left + right + !carry in','Add uses bitwise OR for paired input column (value alternative to M01)'),
2:('borrow := if (((cell) < (0))) then 1 else 0;','borrow := if Fault.which = 2 then 0 else if (((cell) < (0))) then 1 else 0;','Sub forgets borrow (value alternative to M02)'),
19:('~q:one ~quote:[] ~pair_check:false\n        ~stage:(fun _ ->','~q:(if Fault.which = 19 && kind = "literal" then zero else if Fault.which = 20 && kind = "local" then zero else one) ~quote:[] ~pair_check:false\n        ~stage:(fun _ ->','literal read price zero'),
20:None,
26:('let t = B8.scale 4 p in\n    { m; p; t; work','let t = B8.scale (if Fault.which = 26 then 3 else 4) p in\n    { m; p; t; work','arithmetic overhead 3p not 4p (M26 alternative)'),
29:('(Nat.add total (Nat.of_int (j + 1)))','(Nat.add total (Nat.of_int (if Fault.which = 29 then j else j + 1)))','tuple work omits new header (M29 alternative)'),
42:('let work = price.Difference.work in','let work = if Fault.which = 42 then Nat.add price.Difference.work Nat.one else price.Difference.work in','arith work quote off by one (replacement; eager size unsafe due funding guard)'),
}
# Record-only replacements: key of record/object and optional condition, target field, transform.
# These change emitted canonical evidence, not values or execution control.
# remove, increment numeric, zero pair, reverse array, string, null, false, true, empty, missing field add marker.
FIELDS={
3:('kind','case','alternative','zero','order tag displays less'),
4:('method','width','ordinal','zero','width compare witness ordinal zero'),
5:('access','construction-slot','position','inc','slot index displayed one too high'),
6:('phase','PositionCheck','in_range','true','outside range evidence falsely in range'),
7:('route','tuple','arity','inc','length reports wrong arity'),
8:('route','wrong-kind','result_source','null','wrong-kind result origin missing'),
9:('event','sub','event_debit','zero_pair','sub event debit evidence zero'),
10:('event','compare','event_debit','zero_pair','compare event debit evidence zero'),
11:('event','get','event_debit','zero_pair','get event debit evidence zero'),
12:('event','length','event_debit','zero_pair','length event debit evidence zero'),
13:('kind','tuple','slots','reverse','tuple slot order reversed'),
14:('kind','case','slots','empty','case omits its single slot'),
15:('transition','let-extension','bound_at_prefix','inc','let binding prefix off by one'),
16:('event','sub','source','remove','ordered primitive origin omitted'),
17:('event','literal','visit','zero','literal occurrence visits zero'),
18:('event','call','pending_arguments','empty','pending call evidence omitted'),
21:('event','call','requested','zero_pair','call quote evidence zero'),
22:('event','call','event_debit','zero_pair','call debit evidence zero'),
23:('event','entry','event_debit','zero_pair','entry debit evidence zero'),
24:('event','add','requested','zero_pair','add quote reports zero'),
25:('event','sub','requested','zero_pair','sub quote reports zero'),
27:('event','compare','requested','zero_pair','compare quote reports zero'),
28:('phase','Quote','operand_headers','reverse','quote operands reversed'),
30:('access','operand-header','contribution','inc','operand contribution evidence off by one'),
31:('event','length','event_debit','remove','length debit omitted'),
32:('phase','Stage','reference','null','fresh Stage reference lost'),
33:('phase','ConstructionCheck','deficit','zero','construction short reports zero deficit'),
34:('route','in-range','reference','null','get result reference lost'),
35:(None,None,'canonical_zero','remove','seeded zero omitted'),
36:(None,None,'formed','zero','formed evidence zero if numeric'),
37:('kind','private-event','visit','one','site visits reset to one'),
38:('event','entry','activation','one','top event activation one'),
39:('event','call','activation','zero','caller activation wrong'),
40:('phase','PairCheck','construction_affordable','remove','pair check construction field missing'),
41:('phase','WorkCheck','width_evidence','remove','work refusal width evidence absent'),
43:('phase','ConstructionCheck','affordable','true','construction refusal claims affordable'),
44:('phase','FullHold','phase','str:Hold','legacy Hold in E3'),
45:('phase','PairCheck','work_affordable','remove','pair check work afford missing'),
46:('after','before-quote','after','str:hold','before quote stop phase false'),
47:('after','hold','scheduled_stage','str:after_commit','hold stop reports postcommit'),
48:('after','commit','committed_pair','zero_pair','postcommit stop reports no debit'),
49:('kind','public-projection','private_projection_accesses','empty','projection access evidence absent'),
50:(None,None,'selected_debit','zero_pair','linked selected debit always zero'),
51:('access','construction-slot','obtained_reference','null','projection slot loses obtained ref'),
52:('selection','matched','selected','remove','matched head evidence lost'),
53:('selection','unmatched','failure','remove','unmatched failure evidence lost'),
54:('transition','analysis-select','selection','remove','analysis selection evidence absent'),
55:('transition','rule-selection','ready_arguments','reverse','rule head arguments reversed'),
56:('kind','pre-entry','report','remove','preentry report missing'),
57:(None,None,'declaration_position','inc','declaration positions shifted'),
58:('kind','pre-entry','start_context','remove','preentry context missing'),
59:('kind','pre-entry','report','null','single report erased (refusal field alternative)'),
60:('kind','public-projection','projection','remove','terminal projection missing'),
61:('kind','case','contribution','inc','case contribution evidence +1'),
62:('event','local','visit','one','local reads share visit one'),
63:('phase','Quote','requested','zero_pair','quote request zero'),
64:('phase','PairCheck','construction_affordable','false','construction affordability always false'),
65:('phase','Stage','reference','remove','Stage loses formation identity'),
66:(None,None,'argument_paid_event','remove','rule binding loses argument producer'),
67:('transition','analysis-enter','visit','one','analysis visits reset'),
68:('transition','analysis-select','subject_origin','remove','analysis supplier origin lost'),
69:('transition','rule-selection','selected','null','first selected rule evidence null'),
70:('after','commit','outstanding_at_stop','zero_pair','postcommit outstanding always zero (invariant no-op control)')
}
# 49 original was ordinary gets sample: actual proposal implement direct conditional, alternative below is noted.
# Convert records with structural recursion. For mutation to be a wrong rule, only matching fields changed; absent target unchanged.
def code():
 import json
 branches=[]
 for n,(k,v,target,op,desc) in FIELDS.items():
  test='true' if k is None else f'List.assoc_opt {json.dumps(k)} xs = Some (Json.Str {json.dumps(v)})'
  field=json.dumps(target)
  fn={'remove':'fun _ -> None','inc':'function Json.Num n -> Some (Json.Num (Nat.add n Nat.one)) | x -> Some x','zero':'fun _ -> Some (Json.Num Nat.zero)','one':'fun _ -> Some (Json.Num Nat.one)','zero_pair':'fun _ -> Some (Json.Arr [Json.Num Nat.zero;Json.Num Nat.zero])','reverse':'function Json.Arr ys -> Some (Json.Arr (List.rev ys)) | x -> Some x','null':'fun _ -> Some Json.Null','false':'fun _ -> Some (Json.Bool false)','true':'fun _ -> Some (Json.Bool true)','empty':'fun _ -> Some (Json.Arr [])'}.get(op)
  if op.startswith('str:'):fn='fun _ -> Some (Json.Str '+json.dumps(op[4:])+')'
  branches.append(f'| {n} when {test} -> edit {field} ({fn}) xs')
 return '''let edit target f xs = List.filter_map (fun (k,v) -> if k=target then Option.map (fun x -> k,x) (f v) else Some (k,v)) xs
let rec mutate_tree which = function
 | Json.Arr xs -> Json.Arr (List.map (mutate_tree which) xs)
 | Json.Dict xs ->
   let xs = List.map (fun (k,v) -> k,mutate_tree which v) xs in
   Json.Dict (match which with
'''+ '\n'.join(branches)+'''
 | _ -> xs)
 | x -> x
let apply x = if which=0 then x else mutate_tree which x
'''
if __name__=='__main__':
 import pathlib,json,hashlib
 out=pathlib.Path(__file__).parent; rows=[]
 for n in range(1,71):
  if n==20:rows.append(dict(id=n,kind='semantic',rule='local read price zero'))
  elif n in DIRECT:rows.append(dict(id=n,kind='semantic',rule=DIRECT[n][2],old=DIRECT[n][0],new=DIRECT[n][1]))
  elif n in FIELDS: rows.append(dict(id=n,kind='record-evidence replacement',rule=FIELDS[n][-1],predicate=FIELDS[n][:2],field=FIELDS[n][2],change=FIELDS[n][3]))
  else:raise ValueError(n)
 (out/'MUTATION-CATALOG.json').write_text(json.dumps(rows,indent=2)+'\n')
