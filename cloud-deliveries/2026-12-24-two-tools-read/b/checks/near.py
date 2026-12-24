"""near.py HERE A CHECKER : three or more neighbours of each of the 25 kinds of hole. Wanted: NO, or FINE where nothing changes for the run.
Environment as lab.py. The evaluator isn't asked (NOT RUN)."""
import sys; sys.path.insert(0, sys.argv[1])
from look import *
from collections import Counter
A = Path(sys.argv[2]); ck = load(sys.argv[3] if len(sys.argv) > 3 else A / "checker.py")
T = {n: (A / "bases" / (n + ".c")).read_text() for n in "add two-arms arm-else t-entry t-shared t-tail t-three bank".split()}
D = {n: (A / "bases" / (n + ".json")).read_bytes() for n in T}
def sub(n, *e, count=1):
    t = T[n]
    for a, b in e: assert t.count(a) >= 1, (n, a); t = t.replace(a, b, count)
    return n, t.encode()
def rows(n, *e):
    """(row, column, value): changes columns of `nodes`."""
    t = T[n]; h, r = t.split("node nodes[]={\n"); r, z = r.split("\n};\n", 1); r = r.split("\n")
    for i, c, v in e:
        x = r[i][1:-2].split(","); assert len(x) == 20, r[i]; x[c] = v; r[i] = "{" + ",".join(x) + "},"
    return n, (h + "node nodes[]={\n" + "\n".join(r) + "\n};\n" + z).encode()
def both(a, *e):
    n, t = a; t = t.decode()
    for x, y in e: assert x in t, x; t = t.replace(x, y)
    return n, t.encode()
P = "#define LOOM_A1 1\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define A1_FILL 0\n#define A1_DEPTH 64\n"
INC = '#include "a1.h"\n'
N = [
 ("01 02 arms", "one arm, the row says 0", rows("arm-else", (4, 17, "0"))), ("01 02 arms", "the row says 2 of an arm and an else", rows("arm-else", (4, 17, "2"))),
 ("01 02 arms", "no arms and an else, the row says 1", rows("t-shared", (22, 17, "1"))), ("01 02 arms", "a third arm in the table, row as before", sub("two-arms", ('"d.r.b1"}}', '"d.r.b1"},{1,1,"d.r.b2"}}'))),
 ("03 04 05 C freedoms", "form feed between # and define", ("add", (P.replace("# ", "#").replace("#define LOOM_A1", "#\fdefine LOOM_A1") + T["add"]).encode())),
 ("03 04 05 C freedoms", "vertical tab before a line end", sub("add", (INC, '#include "a1.h"\v\n'))), ("03 04 05 C freedoms", "digraph for {", sub("add", ("args_3[]={1,2};", "args_3[]=<%1,2%>;"))),
 ("03 04 05 C freedoms", "?? in a string", sub("add", ('"full destination root"', '"full destination ?" "?/"'))), ("03 04 05 C freedoms", "a string in two pieces", sub("add", ('"d.a"', '"d." "a"'))),
 ("03 04 05 C freedoms", "u8 string", sub("add", ('"d.a"', 'u8"d.a"'))), ("03 04 05 C freedoms", "backslash, form feed", sub("add", ("args_3[]", "args_3\\\f\n[]"))),
 ("03 04 05 C freedoms", "octal number", sub("add", ("nodes,4,5,", "nodes,04,5,"))), ("03 04 05 C freedoms", "a line end inside the include", sub("add", (INC, '#include\n"a1.h"\n'))),
 ("03 04 05 C freedoms", "no line end at the end", ("add", T["add"].rstrip().encode())), ("03 04 05 C freedoms", "two tokens glued", sub("add", ("static const size_t args_3", "static const size_targs_3"))),
 ("06 prefix", "none", ("add", T["add"].encode())), ("06 prefix", "all, in another order", ("add", ("".join(reversed(P.splitlines(True))) + T["add"]).encode())),
 ("06 prefix", "five, one twice", ("add", (P.replace("LOOM_A2", "LOOM_A1") + T["add"]).encode())), ("06 prefix", "depth 65", ("add", (P.replace("64", "65") + T["add"]).encode())),
 ("06 prefix", "a sixth, for the development build", ("add", (P + "#define A1_DEVELOPMENT 1\n" + T["add"]).encode())), ("06 prefix", "after the include", ("add", (INC + P + T["add"][len(INC):]).encode())),
 ("07 08 09 entry row", "a literal", rows("add", (0, 2, '"two"'))), ("07 08 09 entry row", "a choice", rows("add", (0, 16, "3"))), ("07 08 09 entry row", "a position", rows("add", (0, 7, "1"))),
 ("07 08 09 entry row", "a binding", rows("add", (0, 11, "1"))), ("07 08 09 entry row", "cell 1 and the binder's reads there", rows("add", (0, 12, "1"))), ("07 08 09 entry row", "formals", rows("t-entry", (0, 14, "formals_0"))),
 ("07 08 09 entry row", "an alternative", rows("add", (0, 17, "1"))), ("07 08 09 entry row", "a callee", rows("t-entry", (0, 9, '"d"'))),
 ("10 12 binder, binding", "a sum names a binder", rows("arm-else", (1, 15, "4"))), ("10 12 binder, binding", "a call names a binder", rows("t-entry", (8, 15, "6"))),
 ("10 12 binder, binding", "a let names itself", rows("t-entry", (6, 15, "6"))), ("10 12 binder, binding", "a parameter read names the analysis", rows("arm-else", (3, 15, "4"))),
 ("10 12 binder, binding", "a let binds cell 0, the reads agree", both(rows("t-entry", (6, 11, "0"), (4, 11, "0")), ("a1_release(r,&f,1,false)", "a1_release(r,&f,0,false)"))),
 ("10 12 binder, binding", "an analysis has a binding", rows("arm-else", (4, 11, "1"))),
 ("11 choice", "a tuple names a choice", rows("t-shared", (19, 16, "1"))), ("11 choice", "a comparison names order", rows("t-entry", (3, 16, "1"))), ("11 choice", "a let has an alternative", rows("t-entry", (6, 17, "1"))),
 ("11 choice", "an analysis of another choice with as many", rows("two-arms", (4, 16, "2"))),
 ("13 order", "roots change places in `written`", sub("t-entry", ("written[]={10,1,0}", "written[]={1,10,0}"))), ("13 order", "the arguments of a call", sub("t-shared", ("args_19[]={14,18}", "args_19[]={18,14}"))),
 ("13 order", "`first` names the later copy", sub("t-entry", ("first[]={0,1,1,", "first[]={0,2,2,"))), ("13 order", "positions change with the arguments", both(rows("add", (1, 7, "2"), (2, 7, "1")), ("args_3[]={1,2}", "args_3[]={2,1}"))),
 ("14 15 empty", "`written` empty", sub("two-arms", ("written[]={0}", "written[]={}"))), ("14 15 empty", "arms NULL, arms 0", rows("two-arms", (4, 18, "NULL"), (4, 17, "0"))), ("14 15 empty", "`first` empty", sub("t-entry", ("first[]={0,1,1,3,4,5,6,7,8,9,10}", "first[]={}"))),
 ("14 15 empty", "subjects given with 0", both(sub("add", ("cell loom_a1_projection={0};", "cell loom_a1_projection={0};\nopen_subject loom_a1_subjects[1]={0};")), ("spoiled,0,{NULL,NULL},NULL,NULL,0", "spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,0"))),
 ("16 arm cell", "an arm that isn't taken: the result's cell", None), ("16 arm cell", "an arm that isn't taken: the subject's cell", None), ("16 arm cell", "the arm that is taken: the subject's cell", None),
 ("17 let", "binds into its own result cell", None), ("17 let", "the first part lies in the result cell", None), ("17 let", "binds a cell of its own, one more", None),
 ("18 19 result cells", "the first arm only", rows("arm-else", (2, 12, "2"))), ("18 19 result cells", "the else only", rows("arm-else", (3, 12, "1"))), ("18 19 result cells", "the body of the let", rows("t-tail", (19, 12, "8"))),
 ("18 19 result cells", "a jump's own result cell", None),
 ("20 order of tables", "nodes before arms", None), ("20 order of tables", "the image before nodes", None), ("20 order of tables", "a table nobody names", sub("add", ("static const size_t written", "static const size_t args_2[]={1};\nstatic const size_t written"))),
 ("20 order of tables", "formals twice", sub("t-entry", ('formals_0[]={"d.p"};', 'formals_0[]={"d.p"};\nstatic const char *const formals_0[]={"d.p"};'))),
 ("21 bodies", "a prototype without a body", None), ("21 bodies", "two bodies of one name", None), ("21 bodies", "root before the definition, no prototype", None),
 ("22 switch", "in a1_empty", sub("add", ("const char *a1_empty(size_t i,bool read) {\n", "const char *a1_empty(size_t i,bool read) {\nif(i==SIZE_MAX) return a1_empty(i,read); switch(i){} "))),
 ("22 switch", "a case for a row that is no call", None), ("22 switch", "a1_full asks itself without end", sub("add", ('return "full destination projection"; }', "return a1_full(i); }"))),
 ("22 switch", "a case twice", None), ("22 switch", "the string for a cell is shorter than what the record adds", sub("add", ('"full destination t1"', '"full"'))), ("22 switch", "the string ends right behind that", sub("add", ('"full destination t1"', '"full destination "'))),
 ("23 frame", "one cell more than needed", sub("add", ("frame[4]", "frame[5]"), ("i=4;i-->0", "i=5;i-->0"))), ("23 frame", "one less", sub("add", ("frame[4]", "frame[3]"), ("i=4;i-->0", "i=3;i-->0"))),
]
def make(k, what):
    t = T["two-arms"]
    if k.startswith("16"):   # x = case a 1: arm 1 is taken
        a, b = (("{0,1,", 0), ("{1,1,", 1))[what.startswith("the arm that is")], "3" if "result" in what else "2"
        n = both(rows("two-arms", ((2, 3)[a[1]], 11, b)), (a[0], a[0][:3] + b + ","))[1].decode().split("\n")
        at = [i for i, x in enumerate(n) if x == "if(!a1_release(r,&f,1,false)) return M1_INVALID;"][a[1]]; n[at] = n[at].replace(",1,", ",%s," % b); return "two-arms", "\n".join(n).encode()
    if k.startswith("17"):
        r = {"binds into its own result cell": ((6, 11, "6"), (4, 11, "6")), "the first part lies in the result cell": ((3, 12, "6"),), "binds a cell of its own, one more": ((6, 11, "10"), (4, 11, "10"))}[what]
        n, t = rows("t-entry", *r); t = t.decode()
        if "first" in what: return n, t.encode()
        c = r[0][2]; t = t.replace("a1_release(r,&f,1,false)", "a1_release(r,&f,%s,false)" % c)
        return n, (t.replace("frame[10]", "frame[11]").replace("i=10;i-->0", "i=11;i-->0") if c == "10" else t).encode()
    if k.startswith("18"): return rows("t-tail", (19, 12, "3"), (20, 12, "3"))
    if what == "nodes before arms":
        l = next(x for x in t.split("\n") if x.startswith("static const arm")); t = t.replace(l + "\n", ""); return "two-arms", t.replace("static const image program", l + "\nstatic const image program").encode()
    if what == "the image before nodes":
        l = next(x for x in t.split("\n") if x.startswith("static const image")); t = t.replace(l + "\n", ""); return "two-arms", t.replace("static const node nodes", l + "\nstatic const node nodes").encode()
    t = T["t-tail"]; proto = "static bool definition_1(run *,activation *,size_t,cell *);"
    if what == "a prototype without a body": return "t-tail", t.replace(proto, proto + "\nstatic bool definition_0(run *,activation *,size_t,cell *);").encode()
    a = t.index("static __attribute__((noinline,unused)) bool definition_1"); b = t.index("static __attribute__((noinline)) m1_status root"); c = t.index("m1_status a1_root")
    if what == "two bodies of one name": return "t-tail", (t[:b] + t[a:b] + t[b:]).encode()
    if k.startswith("21"): return "t-tail", (t[:a].replace(proto + "\n", "") + t[b:c] + t[a:b] + t[c:]).encode()
    e = T["t-entry"]; i = e.index("const char *a1_cell_name"); j = e.index("switch(call) {", i)
    x = "\ncase 1: if(i==0) return read?\"empty read source z\":\"empty z\"; break;" if "no call" in what else "\ncase 8: break; case 8: break;"
    return "t-entry", (e[:j + 14] + x + e[j + 14:]).encode()
n = Counter(); kinds = Counter()
for k, what, c in N:
    base, text = c or make(k, what)
    r = look(ck, D[base], text); v = "/".join(sorted({x[0] for x in r.values()})); n[v] += 1; kinds[k] += 1
    print("%-5s %-22s %s%s" % (v, k, what, "" if v != "HOLE" and "HOLE" not in v else "   " + str(r)[:400]) + ("   [%s]" % r["ordinary"][1][:90] if v == "NO" else ""), flush=True)
print(dict(n), len(kinds), "groups"); 
