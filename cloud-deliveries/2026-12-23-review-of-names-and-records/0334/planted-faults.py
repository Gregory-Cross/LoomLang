"""The faults of FAULTS.tsv: name -> [(text of program.ml, text put instead)]. This file only holds the edits.
The base is reference/ocaml/src with the decided names. Each text occurs once."""
import os; S=os.environ['SCRATCH']  # folder that holds new55/


SRC=open(S+'/new55/program.ml').read()
A='    before_quote ~definition ~occurrence ~kind ~visit ~activation ~source ~pending_arguments ~pending_construction;\n    let quote ='
def price(kind,w,c): return [(A,f'    let q = if kind="{kind}" then (Nat.add (fst q) (Nat.of_int {w}), Nat.add (snd q) (Nat.of_int {c})) else q in\n'+A)]
WD='Nat.sub_trunc qw bw'; CD='Nat.sub_trunc qc bc'
cap=lambda x,cond='true': f'(let d = {x} in if ({cond}) && Nat.compare d Nat.one > 0 then Nat.one else d)'
NOREUSE='let hit,result = if mixed then false,fresh () else Index.intern index (key,slots) ~fresh in'
FORM='if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name'
HS='"outstanding_at_stop",pair q]'
F={
# prices
**{f'price {k} work +1':price(k,1,0) for k in ('entry','local','literal','call','tuple','case','get','length')},
'price tuple construction +1':price('tuple',0,1),'price case construction +1':price('case',0,1),
'price add work +1':[('    let work = price.Difference.work in','    let work = if adding then Nat.add price.Difference.work Nat.one else price.Difference.work in')],
'price sub work +1':[('    let work = price.Difference.work in','    let work = if adding then price.Difference.work else Nat.add price.Difference.work Nat.one in')],
'price compare equal widths: one scan':[('then Nat.add Nat.one (scale 2 (Nat.of_int a)) else Nat.one in\n        make Order','then Nat.add Nat.one (Nat.of_int a) else Nat.one in\n        make Order')],
'price compare unequal widths pays the scan':[('let gamma = if (((a) = (b)))','let gamma = if true')],
'price compare construction 1':[('make Order (Some 2) 3','make Order (Some 1) 3')],
'price wrong kind work +1':[('make Wrong_kind (Some 0) 0 Nat.zero Nat.one','make Wrong_kind (Some 0) 0 Nat.one Nat.one')],
# deficits
'deficit work at most 1 (reads, calls, formation, get, length)':[(WD,cap(WD))],
'deficit construction at most 1 (formation, length)':[(CD,cap(CD))],
'deficit work at most 1 (add, sub)':[('let work_short = Nat.sub_trunc work available_work in','let work_short = '+cap('Nat.sub_trunc work available_work')+' in')],
'deficit construction at most 1 (add, sub)':[('let construction_short c = Nat.sub_trunc c available_construction in','let construction_short c = '+cap('Nat.sub_trunc c available_construction')+' in')],
'deficit work at most 1 (compare)':[('let insufficient = Nat.sub_trunc work (fst before) in','let insufficient = '+cap('Nat.sub_trunc work (fst before)')+' in')],
'deficit construction at most 1 (compare)':[('let deficit c = Nat.sub_trunc c (snd before) in','let deficit c = '+cap('Nat.sub_trunc c (snd before)')+' in')],
**{f'deficit work at most 1 ({k} only)':[(WD,cap(WD,f'kind="{k}"'))] for k in ('tuple','case','get','length')},
**{f'deficit construction at most 1 ({k} only)':[(CD,cap(CD,f'kind="{k}"'))] for k in ('tuple','case','length')},
'deficit construction hidden when work is short':[(CD,'if Nat.compare qw bw > 0 then Nat.zero else '+CD)],
'axis construction when both fail':[('        refuse "work" check quoted view','        refuse (if pair_check && Nat.compare qc bc > 0 then "construction" else "work") check quoted view')],
'add, left wider: one width only':[('then Either (m + 1, m + 1) else Either (m, m + 1)','then Either (m + 1, m + 1) else if a > b then Either (m, m) else Either (m, m + 1)')],
'add, right wider: one width only':[('then Either (m + 1, m + 1) else Either (m, m + 1)','then Either (m + 1, m + 1) else if a < b then Either (m, m) else Either (m, m + 1)')],
'add, equal widths: two widths':[('then Either (m + 1, m + 1) else Either (m, m + 1)','then Either (m, m + 1) else Either (m, m + 1)')],
'sub, left wider by 2: one width only':[('else Either (a - 1, a)','else Either (a, a)')],
'add, left wider: size refusal asks one more':[('      let short = construction_short construction in\n','      let construction = if adding && left_width > right_width then Nat.add construction Nat.one else construction in\n      let short = construction_short construction in\n')],
# visits
'visit always 1 (reads, calls, formation, get, length)':[('    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in\n    Hashtbl.replace visits site visit;\n    before_quote ~definition ~occurrence ~kind ~visit ~activation ~source','    let visit = 1 in\n    Hashtbl.replace visits site visit;\n    before_quote ~definition ~occurrence ~kind ~visit ~activation ~source')],
'visit always 1 (add, sub)':[('    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in\n    Hashtbl.replace visits site visit;\n    before_quote ~definition ~occurrence ~kind:operation','    let visit = 1 in\n    Hashtbl.replace visits site visit;\n    before_quote ~definition ~occurrence ~kind:operation')],
# names, decided rule
'name compare reuses an equal value':[(NOREUSE,'let hit,result = Index.intern index (key,slots) ~fresh in')],
'name tuple and case reuse an equal value':[(FORM,'Index.intern index key ~fresh:fresh_name')],
'name case reuses an equal value':[(FORM,'if mixed && kind="tuple" then false,fresh_name () else Index.intern index key ~fresh:fresh_name')],
'name add and sub reuse an equal value':[('let found = if mixed then None else identify naturals key in','let found = identify naturals key in')],
'name length reuses an equal value':[('(if mixed then None else identify numbers key)','(identify numbers key)')],
'name numbers start at 2':[('w.number <- w.number+1; Formed w.number','w.number <- w.number+1; Formed (w.number+1)')],
# scheduled stops
'stop before quote counts one commit more':[('let stop = obj (let _loom_ord5_209934_0 = ("committed_prefix", i (prefix ())) in','let stop = obj (let _loom_ord5_209934_0 = ("committed_prefix", i (1 + prefix ())) in')],
'stop under hold reports nothing outstanding':[(HS+' in\n      let bytes','"outstanding_at_stop",pair zero] in\n      let bytes')],
'stop after commit omits its own payment':[('"committed_prefix",i paid.p_ordinal;"committed_pair",pair (plus (Core.committed a) q)','"committed_prefix",i paid.p_ordinal;"committed_pair",pair (Core.committed a)')],
'stop after commit is called hold':[('"after",str "commit";\n        "scheduled_stage",str "after_commit"','"after",str "hold";\n        "scheduled_stage",str "after_commit"')],
'scheduled stop ignores the visit':[('(((v) = (Nat.of_int visit))) then Some timer.cause','(ignore v; true) then Some timer.cause')],
'stop cause is a fixed word':[('let cause = Option.value target ~default:"timer" in','let cause = Option.value (Option.map (fun _ -> "timer") target) ~default:"timer" in')],
# pre-entry
'ground missing grant looks at work only':[('if (has_key "grant-presence" "W" s.grant) && (has_key "grant-presence" "C" s.grant) then []','if (has_key "grant-presence" "W" s.grant) then []')],
'ground visit-zero has the old word':[('| "selection-visit-out-of-range" -> "visit-zero"','| "selection-visit-out-of-range" -> "selection-visit-out-of-range"')],
'ground unadmitted-handle category':[('located = Some (located "admission" "unadmitted-handle"','located = Some (located "configuration" "unadmitted-handle"')],
# samples, ending, value
'sample taken at the end':[('match (if mixed then (current ()).selected else !sample) with Some x -> x','match (if mixed then (current ()).selected else !sample) with Some (x,_) -> x, Core.available a')],
'public axis is always work':[('| Cut axis -> ["stop", obj ["axis", str axis]]','| Cut _ -> ["stop", obj ["axis", str "work"]]')],
'latest debit zero at a refusal':[('pair (if paid then q else Core.last a)','pair (if paid then q else zero)')],
'less and greater exchanged at equal widths':[('(if (((left) < (right))) then 0 else 2)','(if (((left) < (right))) then 2 else 0)')],
'equal compared as less':[('if (((j) < (0))) then 1,Json.Null','if (((j) < (0))) then 0,Json.Null')],
'get position counted from one in the record':[('"reference",reference_json first;"index",i n;"obtained_reference"','"reference",reference_json first;"index",i (n+1);"obtained_reference"')],
'length counts one less when over 3':[('let size = Nat.bits (Nat.of_int arity) in','let size = Nat.bits (Nat.of_int (if arity>3 then 3 else arity)) in')],
}
# five more, run after the first sixty
F.update({
'compare: construction refusal says 1':[('let deficit c = Nat.sub_trunc c (snd before) in','let deficit c = (let d = Nat.sub_trunc c (snd before) in if Nat.compare work (fst before) <= 0 && Nat.compare d Nat.one > 0 then Nat.one else d) in')],
'sub: construction refusal says 1':[('      let short = construction_short construction in\n','      let short = construction_short construction in let short = if not adding && Nat.compare short Nat.one > 0 then Nat.one else short in\n')],
'add: construction refusal says 1':[('      let short = construction_short construction in\n','      let short = construction_short construction in let short = if adding && Nat.compare short Nat.one > 0 then Nat.one else short in\n')],
'sub, left wider: work refusal states a width':[('else Either (a - 1, a)','else Either (a - 1, a - 1)')],
'tuple: construction refusal says 1':[(CD,cap(CD,'kind="tuple" && Nat.compare qw bw <= 0'))],
})
