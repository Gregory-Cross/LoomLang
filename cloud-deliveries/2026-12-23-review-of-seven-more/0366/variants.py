"""Evaluator copies, each with one name/word confusion planted. usage: variants.py BUILT_EVALUATOR_FOLDER NEW_FOLDER
Patches the staged regular source, recompiles from the changed module on (same commands as evaluator/build.sh)."""
import sys,os,shutil,subprocess
ev,out=sys.argv[1:3]
P='program.ml'; J='json.ml'
V={ # name: (file, old, new)
 'V01 label natural-zero printed as the reserved name':(P,'| Pool r -> str r','| Pool "natural-zero" -> Json.Arr [str "canonical"; str "natural-zero"]\n  | Pool r -> str r'),
 'V02 label none printed as the reserved name':(P,'| Pool r -> str r','| Pool "none" -> Json.Arr [str "builtin"; str "none"]\n  | Pool r -> str r'),
 'V03 numeral label printed as a number':(P,'| Pool r -> str r','| Pool r when r <> "" && String.for_all (fun c -> c >= \'0\' && c <= \'9\') r && Nat.of_decimal r <> None -> Json.Num (Option.get (Nat.of_decimal r))\n  | Pool r -> str r'),
 'V04 empty name refused for a choice':(P,"let has_print_mark name =\n","let has_print_mark name = name = \"\" ||\n"),
 'V05 blanks trimmed when written':(J,"let add_string b s =\n","let add_string b s = let s = if s <> \"\" && (s.[0] = ' ' || s.[String.length s - 1] = ' ') then String.trim s else s in\n"),
 'V06 DEL written as an escape':(J,"| c -> Buffer.add_char b c)","| '\\x7f' -> Buffer.add_string b \"\\\\u007f\" | c -> Buffer.add_char b c)"),
 'V07 slash written as an escape':(J,"| c -> Buffer.add_char b c)","| '/' -> Buffer.add_string b \"\\\\/\" | c -> Buffer.add_char b c)"),
 'V08 built-in names refused for a definition':(P,"let name_ok x = x <> \"\" &&","let name_ok x = x <> \"\" && not (List.mem x [\"option\";\"order\";\"truth\"]) &&"),
 'V09 entry refused as a definition name':(P,"let name_ok x = x <> \"\" &&","let name_ok x = x <> \"\" && x <> \"entry\" &&"),
 'V10 print mark found by first two bytes (U+27E8 look-alikes)':(P,"('\\xa8' | '\\xa9')","_"),
 'V11 length limit of 255 bytes on names':(P,"let name_ok x = x <> \"\" &&","let name_ok x = x <> \"\" && String.length x < 256 &&"),
 'V12 object keys sorted without case':(P,"String.compare a b) fields)","let c = String.compare (String.lowercase_ascii a) (String.lowercase_ascii b) in if c <> 0 then c else String.compare a b) fields)"),
 'V13 binder names compared without case':(P,'(_loom_ord4_76739_0) = (_loom_ord4_76739_1)','String.lowercase_ascii (_loom_ord4_76739_0) = String.lowercase_ascii (_loom_ord4_76739_1)'),
 'V14 names with a dot admitted':(P,"let name_ok x = x <> \"\" && not (String.contains x '.')","let name_ok x = x <> \"\""),
 'V15 two binders of one spelling: the inner one is taken':(P,"List.sort_uniq compare (List.filter_map (fun binder ->","(fun l -> match l with x :: _ -> [x] | [] -> []) (List.filter_map (fun binder ->"),
 'V16 a name of one scalar U+0080 to U+00BF written as a blank':(J,"let add_string b s =\n","let add_string b s = let s = if String.length s = 2 && s.[0] = '\\xc2' then \" \" else s in\n"),
}
mods='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()
os.makedirs(out)
for n,(f,a,b) in V.items():
    d=out+'/'+n[:3]; shutil.copytree(ev,d,ignore=shutil.ignore_patterns('__pycache__','evaluator','*.py'))
    s=open(d+'/'+f,encoding='latin1').read(); a,b=(x.encode().decode('latin1') for x in(a,b)); assert s.count(a)==1,(n,s.count(a)); open(d+'/'+f,'w',encoding='latin1').write(s.replace(a,b))
    o='ocamlfind ocamlopt -package zarith '; start=mods.index(f[:-3]); c=''
    for m in mods[start:]:
        if os.path.exists(f'{d}/{m}.mli'): c+=o+f'-open Compat -c {m}.mli && '
        c+=o+f'-w -a -open Compat -c {m}.ml && '
    c+=o+'-linkpkg compat.cmx '+' '.join(m+'.cmx' for m in mods)+' -o evaluator'
    r=subprocess.run(c,shell=True,cwd=d,capture_output=True,text=True); print(n,'built' if r.returncode==0 else r.stderr[-600:],flush=True)
