import pathlib,re,posixpath
root=pathlib.Path("q0343")
paths=set((root/"tree.metadata").read_text().splitlines())
def state(p):
    return "file exists" if p in paths else "directory has tracked entries" if any(x.startswith(p.rstrip("/")+"/") for x in paths) else "not tracked at base"
sources=["README.md","reference/ocaml/README.md"]
for source in sources:
    content=(root/"inputs"/source).read_text()
    print(f"## {source}")
    for n,line in enumerate(content.splitlines(),1):
        for label,url in re.findall(r'\[([^\]]+)\]\(([^)]+)\)',line):
            if "://" in url:
                print(f"{n}\t{label}\t{url}\tExternal; NOT RUN")
                continue
            target,sep,anchor=url.partition("#")
            path=posixpath.normpath(posixpath.join(posixpath.dirname(source),target))
            print(f"{n}\t{label}\t{path}\t{state(path)}\t"+("anchor NOT RUN: "+anchor if sep else "")+"\t"+("content read" if path in sources else "content NOT RUN"))
    print()
named={
"README.md":[(15,"docs/design/DESIGN.md"),(18,"compiler/m1"),(48,"reference/ocaml/b3-program-starts.json"),(69,"reference/ocaml"),(70,"reference/ocaml/run.py"),(76,"compiler"),(106,"AGENTS.md"),(106,".agents"),(106,".claude"),(106,".codex"),(110,"ARCHIVE.md"),(114,".agents/skills")],
"reference/ocaml/README.md":[(18,"reference/ocaml/run.py"),(22,"reference/ocaml/src/nat.ml"),(22,"reference/ocaml/src/json.ml"),(22,"reference/ocaml/src/json_in.ml"),(22,"reference/ocaml/src/probe_switch_probe.ml"),(22,"reference/ocaml/src/probe_switch_regular.ml"),(22,"reference/ocaml/src/core.ml"),(22,"reference/ocaml/src/resolved_graph.ml"),(22,"reference/ocaml/src/arithmetic.ml"),(22,"reference/ocaml/src/program.ml"),(22,"reference/ocaml/src/admission.ml"),(22,"reference/ocaml/src/driver.ml"),(66,"reference/ocaml/src/program.mli"),(66,"reference/ocaml/src/json_in.mli"),(66,"reference/ocaml/src/program.ml"),(66,"reference/ocaml/src/json_in.ml"),(66,"reference/ocaml/src/driver.ml"),(88,"reference/ocaml/src/driver.ml"),(88,"reference/ocaml/src/json_in.ml"),(88,"reference/ocaml/src/program.ml")]}
print("## Named tracked-file references (including inferred .ml names for link order)")
for source,items in named.items():
    for line,path in items: print(f"{source}:{line}\t{path}\t{state(path)}\tcontent NOT RUN")
for path in sorted(paths):
    if path.startswith(".agents/skills/") and path.endswith("/LICENSE-upstream.txt"):
        print("README.md:114\t"+path+"\tfile exists\tcontent NOT RUN")
print("## Generated/external names (not repository-file promises)")
for desc in ["README:66 ocaml/bin, msys64/mingw64/bin (external distribution directories)", "README:70 C:\\temp\\loom\\build (generated build directory)", "README:71 C:\\temp\\loom\\b3 (generated evidence directory)", "README:74 records.jsonl, capture.json (generated evidence)", "README:110 private provenance: explicitly not public; NOT RUN", "reference README:14–17 $work, $bin, $capture (generated directories)", "reference README:22 records.jsonl (generated)", "reference README:24 capture.json (generated)", "reference README:70,74 BUILD, FRESH_OUTPUT (placeholders)"]:
    print(desc+"; NOT RUN")
