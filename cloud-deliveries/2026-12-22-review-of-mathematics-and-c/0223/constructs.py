"""Census of the C constructs in printed units, by an own tokenizer and a parser that knows only the forms listed here: anything else stops it.
usage: python3 -B constructs.py <bundles>... [--plant]      counts units and occurrences for each construct"""
import re, sys, collections
from pathlib import Path
TOK = re.compile(r'\s+|(?P<pp>^\#[^\n]*$)|(?P<str>"(?:[^"\\\n]|\\.)*")|(?P<id>[A-Za-z_]\w*)|(?P<num>\d\w*)|(?P<op>->|--|\+\+|\.\.\.|==|\|\||&&|<=|[-!*&.\[\]{}(),;=+?:<>])', re.M)
class P:
    def __init__(s, text):
        s.t, i = [], 0; s.c = collections.Counter(); s.depth = s.deepest = s.chain = 0
        while i < len(text):
            m = TOK.match(text, i)
            if not m: raise SyntaxError("token at " + repr(text[i:i+40]))
            if m.lastgroup: s.t.append((m.lastgroup, m[0]))
            i = m.end()
        s.i = 0
    def n(s, k=0): return s.t[s.i+k][1] if s.i+k < len(s.t) else ""
    def kind(s): return s.t[s.i][0] if s.i < len(s.t) else ""
    def eat(s, *want):
        for w in want:
            if s.n() != w: raise SyntaxError("want %r, found %r" % (w, " ".join(x[1] for x in s.t[s.i:s.i+12])))
            s.i += 1
    def ident(s):
        if s.kind() != "id": raise SyntaxError("identifier at " + repr(" ".join(x[1] for x in s.t[s.i:s.i+12])))
        s.i += 1; return s.t[s.i-1][1]
    def unit(s):
        while s.i < len(s.t):
            if s.kind() == "pp": s.c["directive " + re.sub(r"\d+", "N", s.n().split('"')[0]) + ('"..."' if '"' in s.n() else "")] += 1; s.i += 1; continue
            if s.n() == "A1_GUARD": s.guard(s.external); continue
            s.external()
    def guard(s, inside):
        s.i += 1; s.eat("("); site = s.ident(); s.eat(","); s.c["macro A1_GUARD(%s,...)" % site] += 1
        while s.n() != ")": inside()
        s.eat(")")
    TYPES = {"ticket", "uint64_t", "cell", "argument_set", "producer", "open_subject", "size_t", "char", "node", "image", "m1_status", "void", "bool", "run",
             "activation", "m1_choice", "arm", "int", "unsigned"}
    def spec(s):
        q = []
        while s.n() in ("static", "const", "volatile", "__attribute__"):
            if s.n() == "__attribute__":
                s.eat("__attribute__", "(", "("); a = [s.ident()]
                while s.n() == ",": s.i += 1; a.append(s.ident())
                s.eat(")", ")"); q.append("__attribute__((" + ",".join(a) + "))")
            else: q.append(s.ident())
        t = s.ident()
        if t not in s.TYPES: raise SyntaxError("unknown C type name " + t)
        if t == "unsigned": s.eat("char"); t = "unsigned char"
        q.append(t)
        while s.n() in ("*", "const"): q.append(s.n()); s.i += 1
        return " ".join(q)
    def external(s):
        q = s.spec(); name = s.ident() if s.kind() == "id" else ""
        if s.n() == "(":
            s.i += 1; ps = []
            while s.n() != ")":
                p = s.spec(); ps.append(p); 
                if s.kind() == "id": s.i += 1
                if s.n() == ",": s.i += 1
            s.eat(")"); form = "%s f(%s)" % (q, ",".join(ps))
            if s.n() == ";": s.i += 1; s.c["prototype " + form] += 1; return
            s.c["function definition " + form] += 1; s.block(); return
        s.declarator("file scope", q); s.eat(";")
    def declarator(s, where, q):
        a = ""
        if s.n() == "[":
            s.i += 1; a = "[]"
            if s.n() != "]": a = "[N]" if s.kind() == "num" else "[macro]"; s.i += 1
            s.eat("]")
        init = "no initializer"
        if s.n() == "=": s.i += 1; init = "= " + s.init(True)
        s.c["declaration, %s: %s x%s %s" % (where, q, a, init)] += 1
    def init(s, top=False):
        if s.n() != "{": s.expr(); return "expression"
        s.i += 1; kinds = []; k = 0
        while s.n() != "}":
            if s.n() == ".": s.i += 1; s.ident(); s.eat("="); kinds.append(".member=" + s.init())
            else:
                zero = s.n() == "0" and s.n(1) == "}"; x = s.init(); kinds.append("constant 0" if zero else x)
            k += 1
            if s.n() == ",":
                s.i += 1
                if s.n() == "}": s.c["initializer: comma before the closing brace"] += 1
            elif s.n() != "}": raise SyntaxError("initializer")
        s.i += 1
        if not k: s.c["EMPTY INITIALIZER BRACES"] += 1
        s.c["longest initializer list"] = max(s.c["longest initializer list"], k)
        return "{" + " | ".join(sorted(set(kinds))) + "}"
    def block(s):
        s.eat("{"); s.depth += 1; s.deepest = max(s.deepest, s.depth)
        while s.n() != "}": s.statement()
        s.eat("}"); s.depth -= 1
    def statement(s):
        w, c = s.n(), s.c
        if w == "A1_GUARD": s.guard(s.statement)
        elif w == "{": c["statement: inner block"] += 1; s.block()
        elif w == ";": raise SyntaxError("empty statement")
        elif w == "if":
            s.i += 1; s.eat("("); s.expr(); s.eat(")"); c["statement: if"] += 1; s.depth += 1; s.deepest = max(s.deepest, s.depth); s.statement(); s.depth -= 1
            if s.n() == "else":
                s.i += 1; c["statement: else"] += 1; s.depth += 1; s.deepest = max(s.deepest, s.depth); s.statement(); s.depth -= 1
        elif w == "for":
            s.i += 1; s.eat("("); q = s.spec(); s.ident(); s.declarator("for", q); s.eat(";"); s.expr(); s.eat(";")
            if s.n() != ")": s.expr(); c["statement: for, with a step"] += 1
            else: c["statement: for, without a step"] += 1
            s.eat(")"); s.statement()
        elif w == "goto": s.i += 1; c["statement: goto " + s.ident()] += 1; s.eat(";")
        elif w == "return": s.i += 1; s.expr(); c["statement: return expression"] += 1; s.eat(";")
        elif w == "switch": s.i += 1; s.eat("("); s.expr(); s.eat(")"); c["statement: switch" + (" with an empty body" if s.n(1) == "}" else "")] += 1; s.block()
        elif w == "case": s.i += 1; s.expr(); s.eat(":"); c["label: case"] += 1
        elif w == "break": s.i += 1; s.eat(";"); c["statement: break"] += 1
        elif s.kind() == "id" and s.n(1) == ":": s.i += 2; c["label: " + w] += 1
        elif s.kind() == "id" and (w in s.TYPES or w in ("static", "volatile")) : q = s.spec(); s.ident(); s.declarator("block scope", q); s.eat(";")
        else:
            i = s.i; s.expr(); s.eat(";"); c["statement: expression"] += 1
    PRE = {"=": 1, "?": 2, "||": 3, "&&": 4, "==": 5, "<": 6, "<=": 6, ">": 6, "+": 7}
    def expr(s, low=1):
        s.unary()
        while s.n() in s.PRE and s.PRE[s.n()] >= low:
            o = s.n(); s.i += 1; s.c["operator: binary " + o if o != "?" else "operator: ?:"] += 1
            if o == "?": s.expr(1); s.eat(":"); s.expr(2)
            else: s.expr(s.PRE[o] + (o != "="))
    def unary(s):
        w = s.n()
        if w in ("!", "&", "++"): s.i += 1; s.c["operator: prefix " + w] += 1; s.unary(); return
        if w == "sizeof": s.i += 1; s.c["operator: sizeof"] += 1; s.unary(); return
        if w == "(" and s.n(1) in s.TYPES | {"void"} and s.n(2) == ")":
            t = s.n(1); s.i += 3
            if s.n() == "{": s.c["compound literal (%s)%s" % (t, s.init())] += 1; return
            s.c["cast (%s)" % t] += 1; s.unary(); return
        if w == "(": s.i += 1; s.expr(); s.eat(")")
        elif s.kind() == "num":
            f = "0x hexadecimal" if w.startswith("0x") else "with suffix u" if w.endswith("u") else "decimal"
            if f == "decimal" and (len(w) > 1 and w[0] == "0" or int(w) >= 2**63): raise SyntaxError("literal " + w)
            s.c["integer constant, " + f] += 1; s.i += 1
        elif s.kind() == "str":
            s.c["string literal" + (", with octal escapes" if "\\" in w else "")] += 1
            if re.search(r"\\(?![0-3][0-7]{2})", w): raise SyntaxError("escape in " + w[:60])
            s.c["longest string"] = max(s.c["longest string"], len(re.sub(r"\\...", "x", w)) - 1); s.c["longest string as written"] = max(s.c["longest string as written"], len(w)); s.i += 1
        elif s.kind() == "id":
            s.i += 1
            if w in ("SIZE_MAX", "NULL", "true", "false", "A1_FILL"): s.c["macro " + w] += 1
        else: raise SyntaxError("expression at " + " ".join(x[1] for x in s.t[s.i:s.i+12]))
        while s.n() in ("(", "[", "->", ".", "--"):
            o = s.n(); s.i += 1
            if o == "(":
                s.c["call of " + re.sub(r"\d+", "N", w)] += 1
                while s.n() != ")":
                    s.expr()
                    if s.n() == ",": s.i += 1
                s.eat(")")
            elif o == "[": s.c["operator: subscript"] += 1; s.expr(); s.eat("]")
            elif o == "--": s.c["operator: postfix --"] += 1
            else: s.c["operator: " + o] += 1; s.ident()
units, total, most, seen, failed = collections.Counter(), collections.Counter(), collections.Counter(), set(), 0
for a in [x for x in sys.argv[1:] if x != "--plant"]:
    for f in sorted(Path(a).glob("*/program.c")):
        text = f.read_text(encoding="utf-8")
        if text in seen: continue
        seen.add(text)
        if "--plant" in sys.argv: text = text.replace("goto stop;", "do goto stop; while(0);", 1)
        p = P(text)
        try: p.unit()
        except SyntaxError as e: failed += 1; failed < 4 and print("NOT PARSED", f.parent.name, e); continue
        p.c["deepest nesting"] = p.deepest
        for k, n in p.c.items():
            if k.startswith(("longest", "deepest")): most[k] = max(most[k], n)
            else: units[k] += 1; total[k] += n
print("distinct units", len(seen), "not parsed", failed)
for k in sorted(units): print("%5d units %8d times  %s" % (units[k], total[k], k))
print("largest", dict(most))
