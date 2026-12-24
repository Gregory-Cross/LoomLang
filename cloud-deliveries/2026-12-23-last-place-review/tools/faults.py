"""faults.py [NUMBER...]: the reader's own faults, each planted in a copy of the patched tree, then the kept tests of the repository on that copy.
KEPT, the folder of the author's on_linux.py and rest.py, only starts tests of the repository on Linux. A second column has a run of the reader's
own programs (drawn.py 1 60). `noticed`: a kept test ended with another exit than on the right tree, where all end with 0.
The two slow ones, a1_jumps and a1_rules, run only if no other kept test notices the fault."""
import concurrent.futures as cf, json, os, re, shutil, subprocess, sys
from pathlib import Path
S = Path(os.environ["WORK"]).parent
TREE, KEPT = Path(os.environ["TREE"]), Path(os.environ["KEPT"])
R, H, REC, C, A, B, I = ("compiler/m2/" + x for x in ("runtime/a1_runtime.c", "runtime/a1.h", "runtime/a1_records.c", "machine/calls.py", "machine/arms.py", "machine/a1_bundle.py", "machine/check_image.py"))
PAY = "    t->payer=t->activation;\n#endif\n    t->holder=dest;"
FAULTS = [
    ("the argument of a call handed over names the new activation as its payer", [(R, PAY, "    t->payer=f->bound>f->origin.ordinal?f->number:t->activation;\n#endif\n    t->holder=dest;")]),
    ("the waiting call's visit is read anew at the hand over", [(R, "    r->waiting=f->origin;\n", "    r->waiting=f->origin; r->waiting.visit=r->im->visits[f->origin.site];\n")]),
    ("each hand over counts as one more level", [(R, "f->origin=r->waiting;", "{ f->origin=r->waiting; f->level+=1; }")]),
    ("the mark that a call took this argument goes at the hand over", [(R, "        r->im->tickets[from->index].holder=pass+j;\n", "        r->im->tickets[from->index].holder=pass+j; r->im->tickets[from->index].assigned=false;\n")]),
    ("an argument names the call as its payment", [(R, "        r->im->tickets[from->index].holder=pass+j;\n", "        r->im->tickets[from->index].holder=pass+j; r->im->tickets[from->index].ordinal=r->prefix;\n")]),
    ("the handed site stays set after the receipt", [(R, "        r->handed=0;\n", "")]),
    ("the open frames of a record go by the last call", [(REC, "at=nodes+A1_WAITING(frame);", "at=nodes+frame->call;")]),
    ("the value goes to the place of the last call", [(R, "    const node *s=r->im->nodes+A1_WAITING(f);", "    const node *s=r->im->nodes+f->call;")]),
    ("the hand over writes all but the last argument", [(R, "    for (size_t j=0;j<s->arity;++j) {\n        cell *from=argument(r,f,s,j);\n        pass[j]", "    for (size_t j=0;j+(s->arity>3)<s->arity;++j) {\n        cell *from=argument(r,f,s,j);\n        pass[j]")]),
    ("the else of an analysis isn't seen as last place", [(A, "            pending.extend(paths(nodes[i]))\n        elif nodes[i].op == \"call\" and nodes[i].callee != f:", "            pending.extend(paths(nodes[i])[:len(nodes[i].binders)] if nodes[i].op == OP else paths(nodes[i]))\n        elif nodes[i].op == \"call\" and nodes[i].callee != f:")]),
    ("the array of the waiting caller has the room of the narrowest call", [(A, "max(len(nodes[i].args) for i, _ in ways)", "min(len(nodes[i].args) for i, _ in ways)")]),
    ("the array has room for the first call alone", [(A, "max(len(nodes[i].args) for i, _ in ways)", "len(nodes[ways[0][0]].args)")]),
    ("the tables count a frame with its first definition's needs", [(C, "        after.append(tuple(sorted(met)))", "        after.append((k,))")]),
    ("the tables go on for one hand over only", [(C, "            met |= more\n            new.extend(more)\n", "            met |= more\n")]),
    ("open subjects are counted as without hand over", [(C, "    return longest(weights + weights[:1] * last, *frames(definitions, nodes, last))[0][0]", "    return longest(weights + weights[:1] * last, frames(definitions, nodes, last)[0])[0][0]")]),
    ("the stack bound leaves the driver's frame out", [(B, "    total.update({g:frames[g]+total[f] for g,f in member.items()})", "    total.update({g:total[f] for g,f in member.items()})")]),
    ("the stack bound takes the smallest member of a group", [(B, "member={g:max(called[g],key=lambda f:total[f])", "member={g:min(called[g],key=lambda f:total[f])")]),
    ("a group's driver has no way for calls that wait", [(A, "(i in handed or given[node.callee])", "(i in handed)")]),
    ("the image check takes a driver's call after any comparison", [(I, 'require(met is not None and met[0] == site, "way of a driver"', 'require(met is not None, "way of a driver"')]),
    ("the image check doesn't ask what a definition says after a hand over", [(I, 'silent_end(body, yes, where, "call after a call is handed over", 1)', 'silent_end(body, yes, where, "call after a call is handed over")')]),
    ("the image check forgets the releases before a hand over", [(I, "                moved.add(site)\n                freed.add((site, cells))\n                yes, no", "                moved.add(site)\n                yes, no")]),
    ("a program whose entry is called in last place alone has no function for it", [(C, "    return any(node.callee == 0 and i not in again for i, node in enumerate(nodes))\n\n\ndef check_choices", "    return any(node.callee == 0 and i not in again and not last_place(nodes, i) for i, node in enumerate(nodes))\n\n\ndef check_choices")]),
    ("the check of the frame for left values is gone", [(R, "        if (left!=s->arity) return fail(r,\"a frame handed over with a value\");)", "        (void)left;)")]),
    ("the hand over leaves the call's set of arguments closed", [(R, "    r->waiting=f->origin;\n", "    pop_set(r,false); r->waiting=f->origin;\n")]),
]
NAMES = ("hand-starts", "hand-twins", "plan_runs", "call_shapes", "arm_shapes", "rule_shapes", "bundle_files", "a1_frames", "a1_compared", "a1_jumps", "a1_rules")


def ran(tree, name, out):
    d, py = tree / "compiler/m2/development", [sys.executable, "-B"]
    command = {"hand-starts": [KEPT / "on_linux.py", d / "a1_hand.py", out / name, "--starts"], "hand-twins": [KEPT / "rest.py", tree, out / name, "a1_hand", "1/1"],
               "a1_jumps": [KEPT / "on_linux.py", d / "a1_jumps.py", out / name, "--starts"], "a1_rules": [KEPT / "on_linux.py", d / "a1_rules.py", out / name, "--starts"],
               "a1_frames": [d / "a1_frames.py", out / name], "bundle_files": [KEPT / "on_linux.py", d / "bundle_files.py", out / name], "a1_compared": [KEPT / "on_linux.py", d / "a1_compared.py", out / name]}.get(name, [d / (name + ".py")])
    env = dict(os.environ, LOOM_EVALUATOR=os.environ["EVAL"], LOOM_TREE=str(tree), TMPDIR=str(out))
    try:
        p = subprocess.run([*py, *map(str, command)], capture_output=True, text=True, env=env, cwd=out, timeout=400)
        return p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired:
        return "timeout", ""


def why(text):
    found = re.findall(r"(?:Error|SystemExit|refused|FAILED|Fault)[^\n]{0,160}|\"failed\": \[?[^\]\n]{0,200}|\"stderr\": \[[^\]]{0,160}\]", text)
    return (found[-1] if found else text[-160:]).replace("\n", " ")[:220]


def one(n):
    name, edits = FAULTS[n] if n >= 0 else ("none: the right tree", [])
    out = S / ("f%d" % n); shutil.rmtree(out, ignore_errors=True); out.mkdir()
    tree = out / "tree"
    shutil.copytree(TREE, tree, ignore=shutil.ignore_patterns(".git", "lean", "contrib", "playground"))
    for path, old, new in edits:
        text = (tree / path).read_bytes().decode()
        assert text.count(old) == 1, (n, path, text.count(old), old)
        (tree / path).write_bytes(text.replace(old, new).encode())
    row = {}
    for t in NAMES:
        if t in ("a1_jumps", "a1_rules") and (row or n < 0):    # these two take minutes: only for a fault that no other kept test sees
            continue
        code, text = ran(tree, t, out)
        if code:
            row[t] = [code, why(text)]
    env = dict(os.environ, TREE=str(tree), WORK=str(out / "w")); (out / "w").mkdir()
    p = subprocess.run([sys.executable, "-B", str(Path(__file__).parent / "drawn.py"), "1", "60", "--jobs", "1"], capture_output=True, text=True, env=env)
    own = json.loads(p.stdout)["verdicts"] if p.stdout else p.stderr[-200:]
    shutil.rmtree(out)
    return n, name, row, own


if __name__ == "__main__":
    jobs = [int(x) for x in sys.argv[1:]] or [-1, *range(len(FAULTS))]
    with cf.ThreadPoolExecutor(3) as pool:
        for done in cf.as_completed([pool.submit(one, n) for n in jobs]):
            n, name, row, own = done.result()
            print(json.dumps(dict(fault=n + 1, name=name, noticed=sorted(row), how=row, own_programs=own)), flush=True)
