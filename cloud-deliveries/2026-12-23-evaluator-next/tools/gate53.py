"""The source gate on OCaml 5.3, a stand-in for the 5.5.2 that it asks for. python3 -B gate53.py TREE OUT STAGED [BASE]
Copies the gate of TREE to OUT, translates guard_tree.ml to the compiler library of 5.3 (names of constructors alone) and runs it."""
import collections, json, re, shutil, subprocess, sys
from pathlib import Path
tree, out, staged, *base = sys.argv[1:]
root = str(Path(__file__).resolve().parents[1] / "tc")
shutil.rmtree(out, ignore_errors=True); shutil.copytree(Path(tree) / "reference/ocaml/tools/source-gate", out)
p = Path(out) / "guard_tree.ml"; s = p.read_text(encoding="utf-8")
for a, b in [('  if Sys.ocaml_version <> "5.5.2" then failwith ("unsupported compiler " ^ Sys.ocaml_version);\n', "  ();\n"), ("Uid.Local_opaque_item _ | ", ""), ("Shape_reduce.Resolved_local_use _,_ | ", ""),
             ("(_,_,_,uid,_)", "(_,_,_,uid)"), ("(inner,_,loc,uid,_)", "(inner,_,loc,uid)"), ("(inner,_,_,_,_)", "(inner,_,_,_)"), ("Tpat_alias (q,_,_,_,_)", "Tpat_alias (q,_,_,_)"),
             ("Texp_struct_item ({str_desc=Tstr_open _;_},body)", "Texp_open (_,body)"), ("Texp_struct_item (_,body)", "Texp_open (_,body)"), ("Texp_struct_item (item,body)", "Texp_open (item,body)"), ("it.structure_item it item", "it.open_declaration it item"),
             ("Ctype.is_moregeneral env guard", "Ctype.is_moregeneral env true guard"), ("Data_types.", "Types."), (" | Texp_atomic_loc (record,_,d)", ""), ("tpt_path", "pack_path"), ("tpt_txt", "pack_txt"), ("Env_not_aliasable (previous,_) | ", ""),
             ('Longident.Ldot ({txt=Ldot ({txt=Lident "Probe_switch";_},{txt="Guard";_});_},{txt="test";_})', 'Longident.Ldot (Ldot (Lident "Probe_switch","Guard"),"test")'), ('Longident.Ldot ({txt=Lident "Probe_switch";_},{txt="Guard";_})', 'Longident.Ldot (Lident "Probe_switch","Guard")'),
             ("collect (p.txt::acc) p.txt", "collect (p::acc) p"), ("collect (collect (a.txt::f.txt::acc) f.txt) a.txt", "collect (collect (a::f::acc) f) a"), ("spells_public p.txt", "spells_public p"), ("spells_public f.txt || spells_public a.txt", "spells_public f || spells_public a"),
             ("Longident.Ldot ({txt=Longident.Lident m; loc=Location.none},{txt=v; loc=Location.none})", "Longident.Ldot (Longident.Lident m,v)"),
             ("Texp_tuple components when List.for_all (fun (l,_) -> l = None) components ->", "Texp_tuple components -> let components = List.map (fun e -> (),e) components in"), ("when List.length parts = width &&\n                    List.for_all (fun (l,_) -> l = None) parts ->", "when List.length parts = width ->"), ("(fun (_,q) -> Some q,guarded) parts", "(fun q -> Some q,guarded) parts")]:
    assert a in s, a
    s = s.replace(a, b)
s = re.sub(r"\bArg (?=[_a-z(])", "Some ", s).replace("Omitted _", "None")
p.write_text(s, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "source_gate.py", "--sources", str(Path(staged).resolve()), *(["--base", str(Path(base[0]).resolve())] if base else []), "--ocaml-root", root], cwd=out, capture_output=True, text=True)
d = json.loads(r.stdout or "{}")
print(staged, "exit", r.returncode, d.get("error", "")[:300], "| rows", len(d.get("findings", [])), "| in scope", d.get("in_scope_count"), d.get("in_scope_by_kind"), "| open", str(d.get("open_item_count"))[:300], r.stderr[-300:])
