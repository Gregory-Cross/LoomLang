"""Lexical candidate field/word inventory, exact source lines. Not OCaml reachability proof."""
import pathlib,re,json,sys
P=pathlib.Path(sys.argv[1]); S=P/'reference/ocaml/src/program.ml'
lines=S.read_text().splitlines()
# Record-construction candidate locations plus descriptor and program's shape/source objects.
ranges=[(2100,2935),(3247,3275),(3437,3653),(3803,3818),(4075,4084),(4233,6974)]
keys={};words={}
for i,line in enumerate(lines,1):
    if not any(a<=i<=b for a,b in ranges):continue
    for k in re.findall(r'"([A-Za-z_][A-Za-z_0-9-]*)"\s*,',line):
        keys.setdefault(k,[]).append(i)
    for w in re.findall(r'\bstr\s+"([^"\\]+)"',line):
        words.setdefault(w,[]).append(i)
# Other writers are possible, e.g. projection messages from evaluate. Inventory bound modules separately.
others={}
for p in sorted((P/'reference/ocaml/src').glob('*.ml')):
    if p==S:continue
    for i,l in enumerate(p.read_text().splitlines(),1):
        for k in re.findall(r'"([A-Za-z_][A-Za-z_0-9-]*)"\s*,',l):
            others.setdefault(k,[]).append(p.name+':'+str(i))
edition=(P/'compiler/m2/editions/E3/EDITION.md').read_text().splitlines()
pi=(P/'reference/ocaml/PROGRAM-INPUT.md').read_text().splitlines()
desc=json.loads((P/'compiler/m2/editions/E3/descriptor.json').read_text())
def refs(name,ls):
    return [i for i,l in enumerate(ls,1) if re.search(r'(?<![\w-])'+re.escape(name)+r'(?![\w-])',l)]
out={'program_fields':keys,'program_fixed_str_words':words,'other_module_candidates':others,'page_presence':{k:{'edition':refs(k,edition),'PI':refs(k,pi),'descriptor_contract':[a for a,v in desc.get('contract',{}).items() if re.search(r'(?<![\w-])'+re.escape(k)+r'(?![\w-])',str(v))]} for k in sorted(set(keys)|set(words))}}
pathlib.Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(len(keys),len(words))
