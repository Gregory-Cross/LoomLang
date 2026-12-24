import hashlib, json, subprocess, sys
from pathlib import Path
T=Path(sys.argv[1]); EV=sys.argv[2]; D=T/"compiler/m2/development"; p=D/"a4_ends.py"; s=p.read_bytes().decode()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
sub('''with the start's own schedule in the lines.
''','''with the start's own schedule in the lines.
LATE has two more images of calls, in which the output or the storage fails once the limit's line is out. Exit 3 stays, and the reason must be that failure, not `stack guard`.
''')
sub('''# name, the left operand, exit, lines''','''RECORDS, PROJECT, FAULT = "m1_records.c", "    A1_WATCH(l,r,4);\\n", '        r.fault=r.transport_stop?"record transport":r.resource;\\n'
LATE = [
    ("the output fails after the limit's line", "record transport", [(RECORDS, "bool a1_transport(run *r,line *l) {\\n", "static bool closed;\\nbool a1_transport(run *r,line *l) {\\n"),
                                                                     (RECORDS, "BOOL ok=WriteFile(", "BOOL ok=!closed && WriteFile("), (RECORDS, PROJECT, PROJECT + "    closed=true;\\n")]),
    ("no storage after the limit's line", "record storage", [(RECORDS, PROJECT, PROJECT + "    l->failed=true;\\n")]),
]
HIDES = ("m1_runtime.c", FAULT, FAULT.replace("r.fault=", "r.fault=r.cause==stack_guard?stack_guard:"))  # the twin of both

# name, the left operand, exit, lines''')
sub('''        name, (document, limit), mode, observer, edits = job
''','''        name, (document, limit), mode, observer, edits, *late = job
''')
sub('''mode, [*edits, SMALL] if document["start"].startswith("account-") else edits)
''','''mode, [*edits, SMALL] if document["start"].startswith("account-") else [*edits, *(late[0] if late else [])])
''')
sub('''        due = KEPT[document["start"]][observer]
''','''        due = KEPT["calls-broken" if late else document["start"]][observer]
''')
sub('''for m in ("production", "development") for o in ("ordinary", "linked-exact")]
    twins =''','''for m in ("production", "development") for o in ("ordinary", "linked-exact")]
    calls = next(d for d, _ in STARTS if d["start"] == "calls")
    jobs += [(what, (calls, words), m, o, [], broken) for what, words, broken in LATE for m in ("production", "development") for o in ("ordinary", "linked-exact")]
    twins =''')
sub('''for name, edit, where in TWINS]
''','''for name, edit, where in TWINS]
    twins += [("twin: the limit hides that " + what, (calls, words), "production", "ordinary", [HIDES], broken) for what, words, broken in LATE]
''')
p.write_bytes(s.encode())
# the evaluator's own stream for a stop ordered at that call, less its last line, with the start's own schedule in the lines
sys.path[:0]=[str(D),str(D.parent/"machine"),str(D.parent)]; sys.dont_write_bytecode=True
import a4_ends, a1_offer
doc=lambda n: next(d for d,_ in a4_ends.STARTS if d["start"]==n)
row={}
for o in ("ordinary","linked-exact"):
    d=json.loads(json.dumps(doc("calls-ordered"))); d["start"]="calls"; d["context"]["program"]="P-calls"; w=a1_offer.raw(d)
    r=subprocess.run([EV,"ENDS/calls",o,"program-stdin",str(len(w))],input=w,capture_output=True); assert r.returncode==0,r.stderr
    t=r.stdout.replace(json.dumps(d["context"]["schedule"],separators=(",",":"),sort_keys=True).encode(),b'"no-external-interruption"')
    k=json.loads((D/"a4_ends.json").read_text())["calls"][o]; assert [t.count(b"\n"),hashlib.sha256(t).hexdigest()]==k[1:],"the whole stream isn't the kept one"
    h=b"".join(t.splitlines(True)[:-1]); row[o]=[3,h.count(b"\n"),hashlib.sha256(h).hexdigest()]
j=D/"a4_ends.json"; x=j.read_bytes().decode(); a='"calls-ordered":'; assert x.count(a)==1
j.write_bytes(x.replace(a,'"calls-broken":'+json.dumps(row,separators=(",",":"))+",\n"+a).encode()); print(row)
