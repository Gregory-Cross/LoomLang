"""python3 -B always_miss.py COPY/program.ml     edits a scratch copy of the staged evaluator (never the repository's file).
On the two E3 names no formation looks its content up: it takes the next number, and `interned` is not written. Other profiles keep their code.
Then, in the copy: ocamlopt -c compat.ml; ocamlopt -w -a -open Compat -o newref compat.cmx nat.mli nat.ml json.mli json.ml json_in.mli json_in.ml probe_switch.ml
core.mli core.ml resolved_graph.mli resolved_graph.ml arithmetic.mli arithmetic.ml program.mli program.ml admission.mli admission.ml driver.ml"""
import sys
p=sys.argv[1]; t=open(p,encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
r('let hit,result = Index.intern index (key,slots) ~fresh in','let hit,result = if mixed then false,fresh () else Index.intern index (key,slots) ~fresh in')
r('''["header",header;(_loom_ord5_231324_0);"interned",Json.Bool hit;''','''["header",header;(_loom_ord5_231324_0)] @ (if mixed then [] else ["interned",Json.Bool hit]) @ [''')
r('let found = identify naturals key in','let found = if mixed then None else identify naturals key in')
r('''"interned",Json.Bool (Option.is_some found);"natural",Json.Num_ref key;(_loom_ord5_247553_2);''','''"natural",Json.Num_ref key;(_loom_ord5_247553_2);''')
r('''(_loom_ord5_247553_3)]) in
    fragment "Stage" publication;''','''(_loom_ord5_247553_3)] @ (if mixed then [] else ["interned",Json.Bool (Option.is_some found)])) in
    fragment "Stage" publication;''')
r('let hit, reference = match identify numbers key with','let hit, reference = match (if mixed then None else identify numbers key) with')
r('''["interned",Json.Bool hit;"arity",i arity;''','''((if mixed then [] else ["interned",Json.Bool hit]) @ ["arity",i arity;''')
r('"width",Json.Num size]))','"width",Json.Num size])))')
r('Index.intern index key ~fresh:fresh_name','if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name')
r('"interned", Json.Bool interned;\n','')
r('"slots", slot_json ], reference','"slots", slot_json ] @ (if mixed then [] else ["interned", Json.Bool interned]), reference')
open(p,'w',encoding='utf-8').write(t)
