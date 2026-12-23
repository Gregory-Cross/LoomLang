"""python3 planted.py OUT.json STARTS.json [NUMBER ...]     faults of logic in a copy of compiler/m2; does the comparison see each?
STARTS.json: a list of starts. One observer (linked-exact) and one build mode, since each fault is in what both share."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
R, C, A = "runtime/a1_rules.h", "runtime/a1_runtime.c", "runtime/a1_analysis.h"
PLANTS = [  # name, file, old text (stands there once), new text
    ("a head that fits is passed over in every fifth activation", R, "        if (j==n) break;\n    }\n    if (k==s->alternative)", "        if (j==n && (k+1==s->alternative || f->number%5)) break;\n    }\n    if (k==s->alternative)"),
    ("the choice's name is asked at the inner tags only", R, "if (b->tag.choice!=asked->choice ||", "if ((*depth && b->tag.choice!=asked->choice) ||"),
    ("a tuple of one field passes for the empty one", R, "return (*at)->kind==A1_TUPLE && !(*at)->arity?FITS:NOT_EMPTY;", "return (*at)->kind==A1_TUPLE && (*at)->arity<2?FITS:NOT_EMPTY;"),
    ("a failure in argument 4 or later is told as in 3", R, "N(j+1); P(\",\\\"failure\\\":{\");", "N(j+1>3?3:j+1); P(\",\\\"failure\\\":{\");"),
    ("the last binding given up isn't told", R, "bindings(l,r,f,s,k,j); P(\"],\\\"failing_position", "bindings(l,r,f,s,k,j?j-1:0); P(\"],\\\"failing_position"),
    ("the tag that was asked for is always the outer one", R, "whole_tag(l,r,head[j].tags[depth]); P(\",\\\"observed", "whole_tag(l,r,head[j].tags[0]); P(\",\\\"observed"),
    ("a failure at depth 3 is told as at depth 2", R, "P(\"\\\"payload_depth\\\":\"); N(depth); P(\",\\\"reason", "P(\"\\\"payload_depth\\\":\"); N(depth>2?2:depth); P(\",\\\"reason"),
    ("a variable at depth 3 gets the whole argument", R, "        while (im->tickets[at].box) ++at;\n        cell *to=", "        if (head[j].depth>2) b=f->cells[j].box;\n        while (im->tickets[at].box) ++at;\n        cell *to="),
    ("a variable inside a bare none forgets its origin", R, "if (t->origin.site) { P(\",\\\"argument_origin", "if (t->origin.site && !p->depth) { P(\",\\\"argument_origin"),
    ("the variables of rule 3 and later are bound one Commit early", R, "P(\",\\\"bound_at_prefix\\\":\"); N(f->bound); P(\",\\\"parameter_position", "P(\",\\\"bound_at_prefix\\\":\"); N(f->bound-(k>2)); P(\",\\\"parameter_position"),
    ("rule numbers begin again at 32", R, "    P(\",\\\"rule\\\":\"); N(k);\n    if", "    P(\",\\\"rule\\\":\"); N(k%32);\n    if"),
    ("no line that no rule was tried, if the call has two arguments", C, "!ruled(r,s->callee) || a1_unreached", "s->arity==2 || !ruled(r,s->callee) || a1_unreached"),
    ("an analysis takes alternative 0 of any choice", A, "b->kind==A1_CASE && b->tag.choice==s->choice", "b->kind==A1_CASE && (b->tag.choice==s->choice || (!b->tag.number && s->alternative && !s->arms[0].number))"),
    ("rules after the head of variables count as live", "machine/arms.py", "        if always(head):\n            break\n", ""),
    ("the names of rules 10, 11, ... are those of rules 0, 1, ...", "machine/arms.py", 'return f"{definition}.r{r}.{x}"', 'return f"{definition}.r{r % 10}.{x}"'),
    ("only the first place is asked whether rules may all fail", "machine/choices.py", "any(tags for tags, _ in head) for head in rules", "any(tags for tags, _ in head[:1]) for head in rules"),
    ("the last two rules change places when they are read", "machine/calls.py", "            rules = tables.heads[name]\n", "            rules = tables.heads[name]\n            rules = (*rules[:-2], *rules[:-3:-1])\n"),
    ("a shared operand counts its second visit as its first", C, None, None),
    ("a self-call in an else is no jump", "machine/arms.py", "        if nodes[i].op in CARRIERS:\n            pending.extend(paths(nodes[i]))\n        elif nodes[i].op == \"call\" and nodes[i].callee == f:",
     "        if nodes[i].op in CARRIERS:\n            pending.extend(paths(nodes[i])[:len(nodes[i].binders) or None] if nodes[i].op == OP else paths(nodes[i]))\n        elif nodes[i].op == \"call\" and nodes[i].callee == f:"),
    ("the numbers of wide cases are compared as doubles", R, "b->tag.number!=asked->number", "(double)b->tag.number!=(double)asked->number"),
    ("a jump exchanges arguments 2 and 3 of three", C, "cell *from=argument(r,f,s,j),*to=f->cells+j;", "cell *from=argument(r,f,s,j),*to=f->cells+(s->arity==3 && j?3-j:j);"),
    # Three more, since the compiler's own checks caught 15, 17 and 19 before any image was made:
    ("a variable is told under the name that rule 0 has in its place", R, "P(\",\\\"binder\\\":\"); S(p->name);", "P(\",\\\"binder\\\":\"); S(s->heads[j].name?s->heads[j].name:p->name);"),
    ("open subjects are cut from the outside in", A, "for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+n,", "for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+(r->open-1-n),"),
    ("after a jump the first rule isn't tried", R, "    for (;k<s->alternative;++k,head+=n) {\n", "    if (f->number>1 && s->alternative>1 && r->called && im->nodes[r->called].callee && !strcmp(im->nodes[r->called].definition,s->definition)) { ++k; head+=n; }\n    for (;k<s->alternative;++k,head+=n) {\n"),
]
SHARED = "    r->im->visits[i]=*v; /* so that"


def text_of(k, body):
    name, _, old, new = PLANTS[k]
    if old is None:
        old, new = SHARED, "    r->im->visits[i]=v==r->im->visits+i?*v:1; /* so that"
    if body.count(old) != 1:
        raise SystemExit(f"plant {k + 1}, {name}: the text stands there {body.count(old)} times")
    return body.replace(old, new)


def worker(path):
    import rig
    import multiprocessing as mp
    starts = json.loads(Path(path).read_bytes())
    with mp.Pool(3) as p:
        print(json.dumps(p.map(look, starts, chunksize=2)))


def look(d):
    import rig
    data = rig.raw(d)
    offers = [("development", "linked-exact")]
    try:
        f, _ = rig.compare(data, modes=[offers[0][0]], observers=[offers[0][1]])
    except Exception as e:
        return "the compiler fails: " + repr(e)[:120]
    return f[0][2] if f else None


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(sys.argv[2]); sys.exit()
    sys.path.insert(0, str(HERE))
    import rig
    out = json.loads(Path(sys.argv[1]).read_bytes()) if os.path.exists(sys.argv[1]) else {}
    for k in [int(x) - 1 for x in sys.argv[3:]] or range(-1, len(PLANTS)):
        name = "nothing planted" if k < 0 else PLANTS[k][0]
        copy = rig.WORK / "planted" / f"p{k + 1}" / "compiler" / "m2"
        shutil.rmtree(copy, ignore_errors=True)
        shutil.copytree(rig.REPO / "compiler/m2", copy, ignore=shutil.ignore_patterns("frozen", "__pycache__", "development"))
        if k >= 0:
            f = copy / PLANTS[k][1]; body = f.read_bytes().decode(); f.write_bytes(text_of(k, body).encode())
        t = time.time()
        p = subprocess.run([sys.executable, __file__, "--worker", sys.argv[2]], env=dict(os.environ, LOOM_M2=str(copy)), capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        seen = json.loads(p.stdout)
        if k < 0:
            Path(sys.argv[1] + ".base").write_text(json.dumps(seen))
        base = json.loads(Path(sys.argv[1] + ".base").read_bytes())  # what the comparison says without a plant: None, or the word of a limit
        seen = [None if s == b else s or "no word any more" for s, b in zip(seen, base)] if k >= 0 else seen
        hit = [s for s in seen if s]
        how = {w: sum((("compiler's own check" if x.startswith(("Print", "Form", "Lower", "Source", "Name", "Shared", "Price")) else "image refuses" if "/2, line 0" in x else "image stops, exit 2 or 3" if "/2," in x or "/3," in x else "another record" if "line" in x else x[:60]) == w) for x in hit)
               for w in {"compiler's own check", "image refuses", "image stops, exit 2 or 3", "another record"}}
        out[name] = dict(number=k + 1, starts=len(seen), seen=len(hit), how={a: b for a, b in how.items() if b}, example=hit[0][:200] if hit else None, by=[i for i, s in enumerate(seen) if s])
        print(k + 1, name, "| seen by", len(hit), "of", len(seen), out[name]["how"], round(time.time() - t), "s", flush=True)
        Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
