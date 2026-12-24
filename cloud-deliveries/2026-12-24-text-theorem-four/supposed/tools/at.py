"""`Machine.line`, `Machine.At`, `behind`, `branch`, `later`, `bodyOf` of Assumed.lean, in Python, with any machine. A line is a tuple."""
import re
E = re.escape
SIMPLE = [(k, re.compile(E(p).replace("@", r"(\d+)"))) for k, p in dict(
    step="a1_step(r,&f,@)", bind="a1_bind(r,&f,@)", release="a1_release(r,&f,@,false)", clean="a1_release(r,&f,@,true)", give="a1_release(r,&f,SIZE_MAX,false)", tidy="a1_release(r,&f,SIZE_MAX,true)",
    move="a1_move(r,&f,@)", project="a1_project(r)", enter="a1_enter(r,&f,@)", open="a1_open(r,&f,@)", tail="a1_tail(r,&f,@)", jump="a1_jump(r,&f,@)", **{"return": "a1_return(r,&f,@)"}).items()]
def call(s):
    m = re.fullmatch(r"a1_receive\(r,&f,(\d+),pass\+(\d+)\)", s)
    if m and m[1] == m[2]: return "receive", int(m[1])
    for k, p in SIMPLE:
        if m := p.fullmatch(s): return k, int(m[1]) if m.groups() else 0
    raise ValueError(s)
def body(lines, root):
    failed = "M1_INVALID" if root else "false"; out = []; lines = iter(lines)
    for l in lines:
        if m := re.fullmatch(r"if\(!(a1_\w+\(.*?\))\) goto stop;", l): out.append(("orStop", call(m[1])))
        elif m := re.fullmatch(r"if\(!(a1_\w+\(.*?\))\) return (\w+);", l): assert m[2] == failed; out.append(("orInvalid", call(m[1])))
        elif l == "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }": out.append(("projectOrStop",))
        elif l == "return M1_DONE;": out.append(("returnDone",))
        elif l == "stop:": out.append(("label",))
        elif l == "if(r->fault) return %s;" % failed: out.append(("ifFault",))
        elif m := re.fullmatch(r"for\(size_t i=(\d+);i-->0;\) if\(!a1_release\(r,&f,i,true\)\) return (\w+);", l): assert m[2] == failed; out.append(("sweep", int(m[1])))
        elif l == "a1_abandon(r,&f);": out.append(("abandon",))
        elif l == "if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }": out.append(("ifShort",))
        elif l == "return a1_project(r)?M1_DONE:M1_INCOMPLETE;": out.append(("returnProject",))
        elif m := re.fullmatch(r"b=a1_select\(r,&f,(\d+)\); if\(b<0\) goto stop;", l): out.append(("select", int(m[1])))
        elif l == "if(b==0) {": out.append(("path", 0))
        elif m := re.fullmatch(r"\} else if\(b==(\d+)\) \{", l): out.append(("path", int(m[1])))
        elif l == "}": out.append(("join",))
        elif m := re.fullmatch(r"\{ cell pass\[(\d+)\]=\{(.*)\};", l):
            items = re.findall(r"frame\[\d+\]|\{NULL,0,0\}", m[2]); assert ",".join(items) == m[2] and len(items) == int(m[1])
            spare = items[-1] == "{NULL,0,0}"; cells = [int(x[6:-1]) for x in items[:len(items) - spare]]
            for c in cells: assert next(lines) == "frame[%d]=%s;" % (c, "pass[%d]" % len(cells) if spare else "(cell){0}")
            assert next(lines) == "A1_GUARD(stack_call,fill();)"
            q = re.fullmatch(r"if\(!definition_(\d+)\(r,&f,(\d+),pass\)\) goto stop; \}", next(lines)); out.append(("call", int(q[1]), int(q[2]), tuple(cells), spare))
        elif l == "a1_close(r,&f);": out.append(("close",))
        elif l == "body:": out.append(("body",))
        elif l == "goto body;": out.append(("goBody",))
        elif l == "return true;": out.append(("returnTrue",))
        elif l == "return false;": out.append(("returnFalse",))
        else: raise ValueError(l)
    return out
def functions(text):
    """{None: (frame, body) of root, N: of definition_N}; the body as a linked list, so that `where am I` is an identity"""
    out = {}
    for m in re.finditer(r"^static __attribute__\(\(noinline(?:,unused)?\)\) (?:m1_status (root)\(run \*r\)|bool definition_(\d+)\(run \*r,activation \*caller,size_t call,cell \*pass\)) \{\n(.*?)\n\}\n(?=static|m1_status a1_root)", text, re.M | re.S):
        lines = m[3].split("\n"); root = bool(m[1])
        size = int(re.match(r"cell frame\[(\d+)\]=\{0\};", lines[0])[1])
        assert lines[0].endswith("activation f={.cells=frame};") if root else lines[1] == "activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};"
        lines = lines[1 if root else 2:]
        if lines[0] == "int b;": lines = lines[1:]
        out[None if root else int(m[2])] = (size, body(lines, root))
    return out
# lists of lines are Python lists, shared by position: (function, index) would do, but a sweep changes its first line, so real lists are kept
def behind(l):
    for k, x in enumerate(l):
        if x[0] == "label": return l[k + 1:]
    return []
def bodyOf(l):
    for k, x in enumerate(l):
        if x[0] == "body": return l[k + 1:]
    return []
def later(b, d, l):
    i = 0
    while i < len(l):
        x = l[i]
        if x[0] == "path":
            if x[1] == 0: d += 1
            elif d == 0 and b is not None and b == x[1]: return l[i + 1:]
        elif x[0] == "join":
            if d == 0: return l[i + 1:]
            d -= 1
        i += 1
    return []
def branch(b, l):
    if l and l[0] == ("path", 0): return l[1:] if b == 0 else later(b, 0, l[1:])
    return l
def line(M, g, l, s):
    """("on", lines, state), ("back", state, status) or None"""
    if not l: return None
    x, l = l[0], l[1:]; k = x[0]
    if k == "orStop": s, yes = M.call(x[1], s); return ("on", l if yes else behind(g), s)
    if k == "orInvalid": s, yes = M.call(x[1], s); return ("on", l, s) if yes else ("back", s, "invalid")
    if k == "projectOrStop":
        s, yes = M.call(("project", 0), s)
        return ("on", l, s) if yes else ("on", behind(g), s) if M.short(s) else ("back", s, "invalid")
    if k == "returnDone": return "back", s, "done"
    if k in ("label", "join", "body"): return "on", l, s
    if k == "ifFault": return ("back", s, "invalid") if M.fault(s) else ("on", l, s)
    if k == "sweep":
        if x[1] == 0: return "on", l, s
        s, yes = M.call(("clean", x[1] - 1), s); return ("on", [("sweep", x[1] - 1)] + l, s) if yes else ("back", s, "invalid")
    if k == "abandon": return "on", l, M.abandon(s)
    if k == "ifShort":
        if not M.short(s): return "on", l, s     # the Lean line calls it too, but keeps nothing of it
        s, yes = M.call(("tidy", 0), s); return "back", s, "incomplete" if yes else "invalid"
    if k == "returnProject": s, yes = M.call(("project", 0), s); return "back", s, "done" if yes else "incomplete"
    if k == "select": s, b = M.select(x[1], s); return ("on", branch(b, l), s) if b is not None else ("on", behind(g), s)
    if k == "path": return None if x[1] == 0 else ("on", later(None, 0, l), s)
    if k == "close": return "on", l, M.close(s)
    if k == "goBody": return "on", bodyOf(g), s
    if k == "returnTrue": return "back", s, "done"
    if k == "returnFalse": return "back", s, "incomplete"
    return None
def run(M, funs, s, most):
    """At, from `start` to a return of root: (state, status); status None if `most` lines weren't enough, "stuck" if no line is given"""
    g = funs[None][1]; stack = [(g, g)]
    for _ in range(most):
        g, l = stack[-1]
        if l and l[0][0] == "call":
            _, F, i, cs, _ = l[0]; h = funs[F][1]; s = M.enter(i, cs, s, F); stack.append((h, h)); continue
        r = line(M, g, l, s)
        if r is None: return s, "stuck"
        if r[0] == "on": s = r[2]; stack[-1] = (g, r[1]); continue
        s = r[1]
        if len(stack) == 1: return s, r[2]
        s = M.leave(s); stack.pop(); g, l = stack[-1]; stack[-1] = (g, l[1:] if r[2] == "done" else behind(g))
    return s, None
