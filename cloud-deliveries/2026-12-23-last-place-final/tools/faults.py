"""faults.py [NAME...]: faults planted one at a time in a copy of the final tree, then the kept tests that belong to this change, then 60 of draw.py's
programs. KEPT is the folder of the first author's on_linux.py and rest.py, which only start kept tests on Linux; BIN16 has WINGCC as x86_64-w64-mingw32-gcc."""
import concurrent.futures as cf, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
TREE, KEPT, HERE = Path(os.environ["TREE"]), Path(os.environ["KEPT"]), Path(__file__).parent
R, H, REC, C, A, B, I = ("compiler/m2/" + x for x in ("runtime/a1_runtime.c", "runtime/a1.h", "runtime/a1_records.c", "machine/calls.py", "machine/arms.py", "machine/a1_bundle.py", "machine/check_image.py"))
ROOM = "max(len(nodes[i].args) for i, _ in ways)"
COUNT = "        room = max(len(node.args) for i, node"
MOVE = "        pass[j]=*from;\n        r->im->tickets[from->index].holder=pass+j;\n"
CHECKS = "    A1_GUARD(frame_empty,size_t left=0;"
FAULTS = {
    "none": [],
    # the five that no kept test had noticed, and each a second way
    "11a narrowest room": [(A, ROOM, ROOM.replace("max", "min"))],
    "11b the same, and the check counts so too": [(A, ROOM, ROOM.replace("max", "min")), (C, COUNT, COUNT.replace("max", "min"))],
    "12a room of the first call": [(A, ROOM, "len(nodes[ways[0][0]].args)")],
    "12b the array has one place less than its carry": [(C, "cell pass[{1}];\\n", "cell pass[{2}];\\n"), (C, ".format(number, room).split", ".format(number, room, max(room - 1, 1)).split")],
    "12c array and carry are one place short": [(C, ".format(number, room).split", ".format(number, max(room - 1, 1)).split")],
    "14a tables follow one hand over": [(C, "            met |= more\n            new.extend(more)\n", "            met |= more\n")],
    "14b a frame counts for two members": [(C, "        after.append(tuple(sorted(met)))", "        after.append(tuple(sorted(met))[:2])")],
    "16a bound without the driver": [(B, "{g:frames[g]+total[f] for g,f in member.items()}", "{g:total[f] for g,f in member.items()}")],
    "16b the driver counted in the first layer only": [(B, "        step.update(through(longer,frames,called))", "        step.update(through(longer,{g:0 for g in frames},called))")],
    "17a bound of the smallest member": [(B, "member={g:max(called[g],key=lambda f:total[f])", "member={g:min(called[g],key=lambda f:total[f])")],
    "17b the member with the largest frame of its own": [(B, "member={g:max(called[g],key=lambda f:total[f])", "member={g:max(called[g],key=lambda f:frames[f])")],
    # my own, in the moves
    "m1 each argument is written over the first": [(R, MOVE, MOVE.replace("pass[j]=", "pass[0]="))],
    "m2 the second argument is written before the first is read": [(R, "    for (size_t j=0;j<s->arity;++j) {\n        cell *from=argument(r,f,s,j);\n        pass[j]", "    if (s->arity>1) *argument(r,f,s,0)=*argument(r,f,s,1);\n    for (size_t j=0;j<s->arity;++j) {\n        cell *from=argument(r,f,s,j);\n        pass[j]")],
    "m3 an argument is let go and handed over": [(R, "    r->waiting=f->origin;\n    r->handed=i;", "    if (!drop(r,r->im->tickets[pass[0].index].box)) return false;\n    r->waiting=f->origin;\n    r->handed=i;")],
    "m4 the last release before a hand over is forgotten": [(R, "bool a1_release(run *r,activation *f,size_t i,bool cleanup) {\n", "static bool planted;\nbool a1_release(run *r,activation *f,size_t i,bool cleanup) {\n    if (planted && !cleanup && !i) { planted=false; return true; }\n"),
        (R, "{ return event_step(r,f,i,true); }", "{ planted=f->caller && r->im->nodes[i].formals!=r->im->nodes[f->call].formals; return event_step(r,f,i,true); }")],
    "m5 the arguments keep the caller's activation": [(R, "    t->holder=dest;\n    t->activation=f->number;\n    return true;", "    t->holder=dest;\n    if (!r->waiting.site) t->activation=f->number;\n    return true;")],
    "m6 the payer is the new activation": [(R, "    t->payer=t->activation;\n#endif\n    t->holder=dest;", "    t->payer=r->waiting.site?f->number:t->activation;\n#endif\n    t->holder=dest;")],
    "m7 the supplier has visit 1": [(R, "    t->visit=f->origin.visit;", "    t->visit=1;")],
    "m8 the supplier is the call one level up": [(R, "    r->waiting=f->origin;\n    r->handed=i;", "    r->waiting=f->caller->caller?f->caller->origin:f->origin;\n    r->handed=i;")],
    "m9 the value goes one cell too far": [(R, "*dst=f->caller->cells+s->dest;\n    ticket *t=owner(r,f,src,i,\"return\");", "*dst=f->caller->cells+s->dest+(f->call!=f->origin.site && s->dest>1?-1:0);\n    ticket *t=owner(r,f,src,i,\"return\");")],
    "m10 a way goes to the neighbour": [(A, "ways = tuple((i, node.callee) for i, node", "ways = tuple((i, node.callee if i not in handed else members[members.index(node.callee)-1]) for i, node")],
    "m11 the same, and nobody checks the text": [(A, "ways = tuple((i, node.callee) for i, node", "ways = tuple((i, node.callee if i not in handed else members[members.index(node.callee)-1]) for i, node"), (C, '        require(ways == due, "Print ways of a driver")', "")],
    "m12 a stop after the first move": [(R, MOVE, MOVE + "        if (!j && s->arity>1 && r->prefix>20) { *from=(cell){0}; return false; }\n")],
    "m13 a value passed twice is handed over once": [(R, MOVE, MOVE + "        if (j && r->im->tickets[from->index].box==r->im->tickets[pass[j-1].index].box) pass[j]=pass[j-1];\n")],
    "m14 the ordinal of the bindings is one call old": [(C, ".call=call,.bound=r->prefix,.level=caller->level+1};\"]", ".call=call,.bound=r->prefix-1,.level=caller->level+1};\"]"), (C, ".call=call,.bound=r->prefix,.level=caller->level+1};\"))", ".call=call,.bound=r->prefix-1,.level=caller->level+1};\"))")],
    # what is new in this delivery
    "n1 the carry leaves out the last argument": [(R, "pass[j]=j<r->im->nodes[call].arity?", "pass[j]=j+1<r->im->nodes[call].arity?")],
    "n2 an array of zeros in place of a filled one": [(C, "cell pass[{1}];\\n", "cell pass[{1}]={{{2}}};\\n"), (C, ".format(number, room).split", ".format(number, room, \",\".join([\"{NULL,0,0}\"] * room)).split")],
    "n3 the manifest names the first call of each definition only": [(B, "for name,row in rows.items() for i in row[\"hands\"]]", "for name,row in rows.items() for i in row[\"hands\"][:1]]")],
    "n4 the manifest names no call": [(B, "        meta[\"hands\"]=handed(raw)\n", "        meta[\"hands\"]=[]\n")],
    "n5 the list of the manifest isn't compared": [(I, "            agree(manifest.get(\"hands\", []), handed(checked_file(plan[\"a1\"][\"source\"])), \"planned calls handed over\")\n", "")],
    "n6 edition 3 gets the list too": [(B, "    if decode(raw)[\"context\"][\"descriptors\"][\"profile\"] in E4_PROFILES:\n        meta[\"hands\"]", "    if decode(raw)[\"context\"][\"descriptors\"][\"profile\"] in E3_PROFILES:\n        meta[\"hands\"]")],
}


def one(name):
    out = Path(tempfile.mkdtemp(prefix="f-", dir=os.environ["WORK"])); tree = out / "t"
    shutil.copytree(TREE / "compiler", tree / "compiler", ignore=shutil.ignore_patterns("*.pyc", "documents", "*.xz"))
    try:
        for path, old, new in FAULTS[name]:
            text = (tree / path).read_bytes().decode()
            if text.count(old) != 1:
                return name, "NOT PLANTED: %d times: %s" % (text.count(old), old[:70]), None
            (tree / path).write_bytes(text.replace(old, new).encode())
        d, py = tree / "compiler/m2/development", [sys.executable, "-B"]
        env = dict(os.environ, LOOM_EVALUATOR=os.environ["EVAL"], TMPDIR=str(out), PATH=os.environ["BIN16"] + ":" + os.environ["PATH"])
        noticed = {}
        for label, command in {"a1_hand starts": [KEPT / "on_linux.py", d / "a1_hand.py", out / "s", "--starts"], "a1_hand twins and texts": [KEPT / "rest.py", tree, out / "w", "a1_hand", "1/1"],
                               "a1_frames": [d / "a1_frames.py", out / "fr"], "plan_runs": [d / "plan_runs.py"]}.items():
            p = subprocess.run([*py, *map(str, command)], capture_output=True, text=True, env=env, cwd=out, timeout=600)
            if p.returncode:
                text = p.stdout + p.stderr
                found = re.findall(r"BAD [^\n]{0,170}|(?:Error|Fault|refused|SystemExit)[^\n]{0,150}|\"[^\"\n]*\": \"?FAIL[^\n]*", text)
                noticed[label] = (found[0] if found else text[-160:]).replace("\n", " ")
        p = subprocess.run([*py, str(HERE / "compare.py"), "1", "60", "--jobs", "1"], capture_output=True, text=True, env=dict(env, TREE=str(tree), WORK=str(out)))
        try:
            v = json.loads(p.stdout)["verdicts"]; own = "%d of %d runs" % (sum(n for k, n in v.items() if not k.endswith(": equal")), sum(v.values()))
        except ValueError:
            own = p.stderr[-150:]
        return name, noticed, own
    finally:
        shutil.rmtree(out)


if __name__ == "__main__":
    names = [n for n in FAULTS if not sys.argv[1:] or any(n.startswith(a) for a in sys.argv[1:])]
    with cf.ThreadPoolExecutor(4) as pool:
        for name, noticed, own in pool.map(one, names):
            print(json.dumps({"fault": name, "noticed by": noticed, "of my programs differ": own}, ensure_ascii=False), flush=True)
