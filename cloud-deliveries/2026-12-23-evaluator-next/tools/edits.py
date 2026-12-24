"""The four changes as exact replacements.   python3 -B edits.py TREE STEP     STEP is 1, 2, 3 or 4
Each old text must occur once, so the same edits go on main and on the seven operations. After each step repin.py makes the pins."""
import difflib, hashlib, json, re, sys
from pathlib import Path

SRC, GATE = "reference/ocaml/src/", "reference/ocaml/tools/source-gate/"
README = """
## The kept test

`python -I -B reference/ocaml/tests/kept.py EVALUATOR` ends with `PASS` in a few seconds, on Windows and on Linux. EVALUATOR is the regular image. It asks for what the sealed set of edition 3 and the 13 suites let pass: a slot far into a tuple, names that are nearly equal, letters that a record has to escape, numbers around the ends of a limb, and a loop that may not need more memory when it runs ten times as long. Each program there names its own answer. Run it after every change of the evaluator.
"""
LEDGER = {SRC + "core.ml": [(
"        reversed_entries = (site, record) :: before.ledger.reversed_entries\n",
"""        (* A strict account keeps its last entry alone, so a long run needs no
           more room. Nobody asks it for [prefix] or [records]. *)
        reversed_entries = (site, record) :: (if a.strict_stop then [] else before.ledger.reversed_entries)
""")]}
TEXT = {SRC + "json.ml": [(
"""let add_string b s =
  Buffer.add_char b '"';
  String.iter
    (fun c ->
      match c with
      | '"' -> Buffer.add_string b "\\\\\\""
      | '\\\\' -> Buffer.add_string b "\\\\\\\\"
      | c when Char.code c < 0x20 -> Buffer.add_string b (Printf.sprintf "\\\\u%04x" (Char.code c))
      | c -> Buffer.add_char b c)
    s;
""",
"""let add_string b s =
  (* What stands between two escapes goes in as one piece. *)
  let from = ref 0 in
  let piece upto = Buffer.add_substring b s !from (upto - !from); from := upto + 1 in
  Buffer.add_char b '"';
  String.iteri
    (fun i c ->
      match c with
      | '"' -> piece i; Buffer.add_string b "\\\\\\""
      | '\\\\' -> piece i; Buffer.add_string b "\\\\\\\\"
      | c when Char.code c < 0x20 -> piece i; Buffer.add_string b (Printf.sprintf "\\\\u%04x" (Char.code c))
      | _ -> ())
    s;
  piece (String.length s);
"""), (
"  | (k, _) :: rest -> if List.mem_assoc k rest then raise (Duplicate_name k) else check_names rest\n",
"""  | (k, _) :: rest ->
    if List.exists (fun (name, _) -> String.equal k name) rest then raise (Duplicate_name k) else check_names rest
""")], SRC + "nat.ml": [(
"""let to_decimal (x : t) =
  if Array.length x = 0 then "0"
  else begin
""",
"""let to_decimal (x : t) =
  match x with
  | [||] -> "0"
  | [|low|] -> string_of_int low
  | [|low; high|] -> string_of_int ((high lsl base_bits) lor low)  (* below 2^60 *)
  | _ -> begin
""")]}
SITES = {SRC + "program.ml": [(
"type ('b, 'c) definition = {\n",
"""(* The sites of a definition by name, for lookup alone: every walk, report and
   record goes by the list. The names are distinct, since the reader refuses a
   repeated member. *)
let index_sites sites = Hashtbl.of_seq (List.to_seq sites)

type ('b, 'c) definition = {
"""), (
"  sites : (string * ('b, 'c) node) list;\n",
"""  sites : (string * ('b, 'c) node) list;
  site_index : (string, ('b, 'c) node) Hashtbl.t;  (* [index_sites sites] *)
"""), (
"      sites = (_loom_order_42845_1) })\n",
"      sites = (_loom_order_42845_1); site_index = index_sites _loom_order_42845_1 })\n"), (
"""         let _loom_ord4_59029_1 = (d.sites) in
         List.assoc_opt (_loom_ord4_59029_0) (_loom_ord4_59029_1)) with
""",
"""         let _loom_ord4_59029_1 = (d.site_index) in
         Hashtbl.find_opt (_loom_ord4_59029_1) (_loom_ord4_59029_0)) with
"""), (
"let site_node d occurrence =\n",
"let with_sites d sites = { d with sites; site_index = index_sites sites }\n\nlet site_node d occurrence =\n"), (
"      {d with sites=List.filter (fun (site,_) -> Hashtbl.mem seen site) d.sites} in\n",
"      with_sites d (List.filter (fun (site,_) -> Hashtbl.mem seen site) d.sites) in\n"), (
"    { d with sites =\n        List.map (fun (occurrence, n) ->\n",
"    with_sites d\n        (List.map (fun (occurrence, n) ->\n"), (
"""             Case_of (subject, choice, resolution, branches, otherwise)))
          d.sites })
""",
"""             Case_of (subject, choice, resolution, branches, otherwise)))
          d.sites))
""")]}
WALK = '"the walk of the admitted roots reached its bound of %d entries" walk_bound'
FAULTS = '"the reserved roots have more than %d faults, each counted as often as it is reached" walk_bound'
WORDS = {SRC + "program.ml": [(
"""    let escape ch = match ch with '~' -> "~0" | '/' -> "~1" | _ -> String.make 1 ch in
    parent ^ "/" ^ String.concat "" (List.map escape (List.of_seq (String.to_seq key)))
""",
"""    let escaped = Buffer.create (String.length key) in
    String.iter (function
      | '~' -> Buffer.add_string escaped "~0"
      | '/' -> Buffer.add_string escaped "~1"
      | c -> Buffer.add_char escaped c) key;
    parent ^ "/" ^ Buffer.contents escaped
"""), (
"let decode document =\n",
"""(* A name of a profile that has no rows is still a start: the older routes read
   it, and a complete one gets a report. If it ends in a message, that names some
   fault of those routes, so the message also names the profile. *)
let unknown_profile = ref ""

let decode document =
"""), (
"""  let tuple_mode = tuple_profile tuple_name in
  let e3_mode = e3 tuple_name in
""",
"""  if tuple_name <> "" && rows tuple_name = [] then
    unknown_profile := Printf.sprintf "; the profile \\"%s\\" is unknown, check its spelling" tuple_name;
  let tuple_mode = tuple_profile tuple_name in
  let e3_mode = e3 tuple_name in
"""), (
"          if !reserved_total > walk_bound then excess r\n",
"          if !reserved_total > walk_bound then\n            fail (Input.path \"/pool\" r)\n              " + FAULTS + "\n"), (
"          fail (Input.path \"/pool\" r)\n            " + WALK + ";\n",
"          fail (Input.path \"/pool\" r)\n            " + FAULTS + ";\n"), (
"""    prerr_endline ("program: " ^ m);
    exit 2
""",
"""    prerr_endline ("program: " ^ m ^ !unknown_profile);
    exit 2
"""), (
"  busy := true; strict_output := false;\n",
"  busy := true; strict_output := false; unknown_profile := \"\";\n")],
"docs/start/MESSAGES.md": [(
"| `missing member fixture_key …`, `unknown B8 primitive …` | Don't add anything. Correct the spelling of `profile` in `context`: it is `a3b-pair` or `a3a-pair`. |\n",
"| `…; the profile \"a3b-pari\" is unknown, check its spelling` | Whatever stands before it, correct `profile` in `context` first: it is `a3b-pair` or `a3a-pair`. |\n| `missing member fixture_key …`, `unknown B8 primitive …` | Don't add anything. `profile` is missing in `context`, or empty. Write `a3b-pair` there. |\n"), (
"| `literal outside the pool at …` | The same, for a `literal`. |\n",
"""| `literal outside the pool at …` | The same, for a `literal`. |
| `the walk of the admitted roots reached its bound of 100000 entries at …` | The input and the literals are too large together, or what `builtin_pool` names is. Of the input and the literals an entry counts each time it is reached, so a small pool can do it too. The place is only where the count ended. |
| `the reserved roots have more than 100000 faults, …` | Cases below the entries of `builtin_pool` have a wrong choice or a number that is too large. The place is only where the count ended: look for the wrong case below it. |
""")]}


def declaration(text, name):
    """The text of a top-level value, as the compiler's location gives it: up to the last letter before the next empty line."""
    return re.search(r"(?ms)^let (?:rec )?%s\b.*?(?=\n\n|\Z)" % name, text)[0].rstrip()


def gate(tree, old):
    """The source gate knows the declarations that write a value by their exact text, and three rules in use by the lines of json.ml and nat.ml. `old`: their text before."""
    blake = lambda t: hashlib.blake2b(t.encode(), digest_size=32).hexdigest()
    sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
    new = {n: (tree / SRC / n).read_bytes().decode() for n in old}
    path = tree / GATE / "guard_tree.ml"; text = path.read_bytes().decode()
    for unit, name in (("json.ml", "add_string"), ("json.ml", "check_names"), ("nat.ml", "to_decimal")):
        was, now = (blake(declaration(t[unit], name)) for t in (old, new))
        assert text.count(was) == 1, name
        text = text.replace(was, now)
    path.write_bytes(text.encode())
    a, b = old["json.ml"].splitlines(True), new["json.ml"].splitlines(True)
    line = {}
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if tag == "equal" or j - i == l - k:
            line.update({i + n + 1: k + n + 1 for n in range(j - i)})
    line[17] = 1 + b.index("    (fun i c ->\n")                                          # the anchor "(fun c ->"
    path = tree / GATE / "scope-rules.json"; text = path.read_bytes().decode()
    for key in ("design-e-nat", "wire-serializer-scalars", "wire-serializer-identity"):   # the other nine are out of use since other files of theirs changed
        i = text.index('"%s"' % key); j = text.find('"rule":', i); j = len(text) if j < 0 else j; part = text[i:j]
        for name in old:
            part = part.replace(sha(old[name]), sha(new[name]))
        if key != "design-e-nat":
            first, last = map(int, re.search(r'"baseline_witness_lines":\s*\[\s*(\d+),\s*(\d+)', part).groups())
            part = part.replace(sha("".join(a[first - 1:last])), sha("".join(b[line[first] - 1:line[last]])))
            part = re.sub(r'("baseline_(?:witness|selected)_lines":\s*\[\s*)(\d+)(,\s*)(\d+)', lambda m: m[1] + str(line[int(m[2])]) + m[3] + str(line[int(m[4])]), part)
            part = re.sub(r'("file":\s*"json.ml",\s*"line":\s*)(\d+)', lambda m: m[1] + str(line[int(m[2])]), part)
            part = part.replace("(fun c -\\u003e", "(fun i c -\\u003e")
        text = text[:i] + part + text[j:]
    path.write_bytes(text.encode())


def kept(tree, words):
    """The kept test: step 1 brings it, step 4 the programs between "# words" and "# end of words"."""
    source, folder = Path(__file__).resolve().parents[1] / "kept", tree / "reference/ocaml/tests"; folder.mkdir(exist_ok=True)
    text, table = (source / "kept.py").read_bytes().decode(), json.loads((source / "kept.json").read_bytes())
    if not words:
        page = tree / "reference/ocaml/README.md"; page.write_bytes(page.read_bytes().rstrip(b"\n") + b"\n" + README.encode())
        text = re.sub(r"(?s)    # words\n.*?    # end of words\n", "", text); del table["a-long-name"]
    else:
        text = text.replace("    # words\n", "    # What a message says\n").replace("    # end of words\n", "")
    (folder / "kept.py").write_bytes(text.encode()); (folder / "kept.json").write_bytes((json.dumps(table, indent=1) + "\n").encode())


if __name__ == "__main__":
    tree = Path(sys.argv[1]).resolve(); step = int(sys.argv[2])
    old = {n: (tree / SRC / n).read_bytes().decode() for n in ("json.ml", "nat.ml")}
    for name, pairs in (LEDGER, TEXT, SITES, WORDS)[step - 1].items():
        data = (tree / name).read_bytes().decode()
        for was, now in pairs:
            if data.count(was) != 1:
                raise SystemExit("%s has %d times: %s" % (name, data.count(was), was[:200]))
            data = data.replace(was, now)
        (tree / name).write_bytes(data.encode())
    if step == 2:
        gate(tree, old)
    if step in (1, 4):
        kept(tree, step == 4)
