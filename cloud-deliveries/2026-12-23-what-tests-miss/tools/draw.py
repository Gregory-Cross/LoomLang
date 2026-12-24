"""Draws small faults by a fixed rule (../RULE.md).   python3 draw.py ocaml|c|emitter N-PER-CLASS SKIP.json > faults.jsonl
One row for each candidate in the order of the draw: class, file, line, the edit. What doesn't compile is left out by the bank, not here."""
import hashlib, json, os, re, sys
from pathlib import Path
SEED = "Loom 98, 2026-12-23"
IDENT = r"[A-Za-z_][A-Za-z0-9_']*"
KEY = {"ocaml": set("let rec and in if then else match with fun function begin end when type of module struct sig open exception raise mutable while do done for to downto try not true false mod land lor lxor lsl lsr ref None Some incr decr val as assert".split()),
       "c": set("if else for while do return static const void bool size_t unsigned int uint64_t uint32_t char struct sizeof switch case break continue typedef true false NULL goto default extern long short enum union".split()),
       "emitter": set("def return if else elif for in while not and or is None True False lambda import from as with try except raise yield assert pass break continue class print len str int".split())}


def mask(t, lang):
    """comments become spaces, the inside of a string becomes \\x01, so that all places stay"""
    out, i, n = list(t), 0, len(t)
    def blank(a, b, c=" "):
        for k in range(a, b):
            if out[k] != "\n": out[k] = c
    while i < n:
        if lang == "ocaml" and t.startswith("(*", i):
            d, j = 1, i + 2
            while d:
                if t.startswith("(*", j): d += 1; j += 2
                elif t.startswith("*)", j): d -= 1; j += 2
                else: j += 1
            blank(i, j); i = j
        elif lang == "c" and t.startswith("/*", i): j = t.index("*/", i) + 2; blank(i, j); i = j
        elif lang == "c" and t.startswith("//", i) or lang == "emitter" and t[i] == "#": j = t.find("\n", i); j = n if j < 0 else j; blank(i, j); i = j
        elif lang == "emitter" and t[i:i + 3] in ('"""', "'''"): j = t.index(t[i:i + 3], i + 3) + 3; blank(i + 1, j - 1, "\x01"); i = j
        elif t[i] == '"' or lang == "emitter" and t[i] == "'":
            j = i + 1
            while t[j] != t[i]: j += 2 if t[j] == "\\" else 1
            blank(i + 1, j, "\x01"); i = j + 1
        elif t[i] == "'" and (m := re.match(r"'(\\.[^']*|[^\\'])'", t[i:i + 8])): blank(i + 1, i + m.end() - 1, "\x01"); i += m.end()
        else: i += 1
    return "".join(out)


OPEN, CLOSE = "([{", ")]}"
def atom(m, i, lang):
    """the end of the simple expression that begins at i, or None"""
    try: return simple(m, i, lang)
    except ValueError: return None          # a bracket of more than 4,000 characters is no simple expression


def simple(m, i, lang):
    if i >= len(m): return None
    if m[i] in "!-" and lang != "ocaml" or m[i] == "!": return atom(m, i + 1, lang)
    if m[i] in OPEN: return past(m, i)
    if m[i] == '"':
        j = i + 1
        while m[j] == "\x01": j += 1
        return j + 1
    q = re.compile(r"[0-9]+|" + IDENT + r"(?:(?:\.|->)" + IDENT + ")*").match(m, i)
    if not q or q.group() in KEY[lang]: return None
    j = q.end()
    if lang != "ocaml":
        while j < len(m) and m[j] in "([": j = past(m, j)
    return j


def past(m, i):
    d = 0
    for j in range(i, min(len(m), i + 4000)):
        d += (m[j] in OPEN) - (m[j] in CLOSE)
        if d == 0: return j + 1
    raise ValueError


def items(m, i):
    """the pieces between the separators ; or , of the bracket that opens at i, if the whole stands within six lines"""
    e = past(m, i); body = m[i + 1:e - 1]
    if body.count("\n") > 6: return []
    for sep in ";,":
        out, d, a = [], 0, i + 1
        for j in range(i + 1, e - 1):
            d += (m[j] in OPEN) - (m[j] in CLOSE)
            if m[j] == sep and d == 0: out.append((a, j)); a = j + 1
        if out: return out + [(a, e - 1)]
    return []


def strip(m, a, b):
    while a < b and m[a].isspace(): a += 1
    while b > a and m[b - 1].isspace(): b -= 1
    return a, b


def candidates(t, lang):
    """(class, start, end, new text)"""
    m = mask(t, lang); lines = [0] + [q.end() for q in re.finditer("\n", m)]
    ws = lambda j: re.compile(r"[ \t]*").match(m, j).end()
    # ORDER: two arguments of one call or two neighbours of one list change places; a list isn't turned round; two sides of an append change places
    if lang == "ocaml":
        for q in re.finditer(r"\b(?:[A-Z]\w*\.)?" + IDENT + r" +(?=[\w(!\[\"])", m):
            w = q.group().strip()
            if w.split(".")[-1] in KEY[lang] or (q.start() and m[q.start() - 1] in ".'"): continue
            a = q.end(); b = atom(m, a, lang)
            if not b: continue
            c = ws(b); d = atom(m, c, lang) if c > b else None
            if d and t[a:b] != t[c:d]: yield "order", a, d, t[c:d] + t[b:c] + t[a:b]
        for q in re.finditer(r"List\.rev ", m): yield "order", q.start(), q.end(), "(fun x -> x) "
        for q in re.finditer(r"([\w)\]]) @ ", m):
            a = q.start() + 1
            while a and (m[a - 1].isalnum() or m[a - 1] in "_'."): a -= 1
            b = atom(m, q.end(), lang)
            if b and a <= q.start(): yield "order", a, b, t[q.end():b] + " @ " + t[a:q.start() + 1]
    for q in re.finditer(r"[(\[{]", m):
        try: its = items(m, q.start())
        except ValueError: continue
        if lang != "ocaml" and m[q.start()] == "{" and "=" in m[q.start():past(m, q.start())]: continue
        for (a, b), (c, d) in zip(its, its[1:]):
            a, b = strip(m, a, b); c, d = strip(m, c, d); x, y = t[a:b], t[c:d]
            if x and y and x != y and not re.match(r'"[^"]*" *,', x) and not re.match(r"(let|if|match|fun)\b|" + IDENT + " *=", x): yield "order", a, d, y + t[b:c] + x
    # BOUND: a comparison takes or leaves its edge; a number is one off
    for q in re.finditer(r"(?<![<>=\-!|&:+*/])(<=|>=|<|>)(?![<>=\-\]}|&])", m):
        if lang == "c" and m[lines[line_of(lines, q.start())]:].lstrip().startswith("#"): continue
        o = q.group(); yield "bound", q.start(), q.end(), o[0] if len(o) == 2 else o + "="
    for q in re.finditer(r"(?<![\w.\"])([0-9]{1,4})(?![\w.]| *->)", m):
        yield "bound", q.start(), q.end(), str(int(q.group()) + 1)
    if lang == "ocaml":
        for q in re.finditer(r"\bNat\.(one|zero)\b", m): yield "bound", q.start(), q.end(), "Nat.zero" if q.group(1) == "one" else "Nat.one"
    # FIELD: one member of a record line isn't written, or one assignment isn't made
    if lang == "ocaml":
        for q in re.finditer(r"\[", m):
            try: its = items(m, q.start())
            except ValueError: continue
            for k, (a, b) in enumerate(its):
                if re.match(r'\s*"\x01+" *,', m[a:b]): yield ("field", a, b + 1, "") if k + 1 < len(its) else ("field", its[k - 1][1] if k else a, b, "")
        for q in re.finditer(r"[\w.!()]+ (:=|<-) ", m):
            b = atom(m, q.end(), lang)
            if b and re.match(r" *(;|\n| end| in|\))", m[b:]): yield "field", q.start(), b, "()"
    if lang == "c":
        for q in re.finditer(r"(?<=[;{}\s)])[*]?[A-Za-z_][\w>.\[\]-]*(?:\+\+|--| *[+\-|]?=(?!=)[^;{}\n]*);", m):
            if not re.search(r"\bfor *\([^)]*$", m[lines[line_of(lines, q.start())]:q.start()]): yield "field", q.start(), q.end(), ";"
        for q in re.finditer(r"(?<![\w>.])(P|N|S|D|name|text)\([^;\n]*?\);", m): yield "field", q.start(), q.end(), ";"
        for q in re.finditer(r"(?<=[{,])\.\w+=", m):
            j, d = q.end(), 0
            while d or m[j] not in ",}": d += (m[j] in OPEN) - (m[j] in CLOSE); j += 1
            yield "field", q.start(), j + (m[j] == ","), ""
    if lang == "emitter":
        for q in re.finditer(r"(?<=[;\s:])[\w.\[\]\"\x01]+ *(?:\+=|\.append\(|=(?!=))[^;\n]*", m):
            if m[q.start():q.end()].count("(") == m[q.start():q.end()].count(")"): yield "field", q.start(), q.end(), "pass"
    # NAME: the next other name of the same line stands in place of a name; the next other text of the same line in place of a text
    for k, a0 in enumerate(lines):
        e = lines[k + 1] - 1 if k + 1 < len(lines) else len(m); part = m[a0:e]
        if lang == "c" and part.lstrip().startswith("#"): continue
        ids = [(a0 + q.start(), a0 + q.end()) for q in re.finditer(r"(?<![\w.'~?>])" + ("[a-z_]" if lang == "ocaml" else "[A-Za-z_]") + r"[A-Za-z0-9_']*(?![\w'(.]| *:|\x01)", part) if q.group() not in KEY[lang]]
        for i, (a, b) in enumerate(ids):
            other = next((t[c:d] for c, d in ids[i + 1:] + ids[:i] if t[c:d] != t[a:b]), None)
            if other: yield "name", a, b, other
        tx = [(a0 + q.start(), a0 + q.end()) for q in re.finditer(r'"\x01+"', part)]
        for i, (a, b) in enumerate(tx):
            other = next((t[c:d] for c, d in tx[i + 1:] + tx[:i] if t[c:d] != t[a:b]), None)
            if other: yield "name", a, b, other
    # PRICE: a sum or a product loses one term
    if lang == "ocaml":
        for q in re.finditer(r"\b(?:Nat\.add|Nat\.sub_trunc|Nat\.mul|scale|B8\.scale) ", m):
            a = q.end(); b = atom(m, a, lang)
            if not b: continue
            c = ws(b); d = atom(m, c, lang)
            if d:
                if "scale" not in q.group(): yield "price", q.start(), d, t[a:b]
                if "sub" not in q.group(): yield "price", q.start(), d, t[c:d]
    for q in re.finditer(r"[+*-]", m):
        i = q.start()
        if m[i + 1] in "+-=>)" or m[i - 1] in "+-(,[=*&|<>?:" or m[i - 1:i + 2] in ("(*)",): continue
        a = i
        while m[a - 1] == " ": a -= 1
        b0 = ws(i + 1); b = atom(m, b0, lang)
        if not b or not (m[a - 1].isalnum() or m[a - 1] in ")]_'") or (lang == "c" and re.search(r"\b(char|void|size_t|uint\d+_t|const|event|run|line|frame|block|image|name|bool)\s*$", m[max(0, i - 12):i])): continue
        yield "price", a, b, ""
    # CASE: the two ways of a test change places; one half of a condition isn't asked; an arm loses its guard; the last arm comes one earlier
    if lang == "ocaml":
        for q in re.finditer(r"\bif\b(?=[ (])(?P<c>[^\n]*?)\bthen\b", m): a, b = strip(m, q.start("c"), q.end("c")); yield "case", a, b, "not (" + t[a:b] + ")"
        for q in re.finditer(r"\bwhen\b(?P<c>[^\n]*?) ->", m): yield "case", q.start(), q.end("c"), ""
        for q in re.finditer(r"^([ \t]*\| )([^\n|]*->[^\n|]*)\n\1([^\n|]*->[^\n|]*)$", m, re.M): yield "case", q.start(2), q.end(3), t[q.start(3):q.end(3)] + t[q.end(2):q.start(3)] + t[q.start(2):q.end(2)]
    else:
        for q in re.finditer(r"\bif *(?=\()" if lang == "c" else r"(?<!\w)(?:if|elif) (?P<c>[^\n]*?)(?=:|\belse\b)", m):
            if lang == "c": a, b = q.end(), past(m, q.end()); yield "case", a, b, "(!" + t[a:b] + ")"
            else: a, b = strip(m, q.start("c"), q.end("c")); yield "case", a, b, "not (" + t[a:b] + ")"
        if lang == "c":
            for q in re.finditer(r"\?", m):
                b = atom(m, ws(q.end()), lang)
                if b and m[b] == ":" and (d := atom(m, ws(b + 1), lang)): yield "case", q.end(), d, t[b + 1:d] + ":" + t[q.end():b]
    for q in re.finditer(r"&&|\|\|" if lang != "emitter" else r"\b(?:and|or)\b", m):
        a = ws(q.end()); j, d = a, 0
        while d or not re.match(r"&&|\|\||\)|\]|;|,|\n|\?|:|\bthen\b|\band\b|\bor\b|\belse\b|->", m[j:j + 5]): d += (m[j] in OPEN) - (m[j] in CLOSE); j += 1
        a2, b = strip(m, a, j)
        if b > a2: yield "case", q.start(), b, ""


def line_of(lines, p):
    import bisect
    return bisect.bisect_right(lines, p) - 1


CLASSES = ("order", "bound", "field", "name", "price", "case")
def rank(*x): return hashlib.sha256("\t".join(map(str, (SEED, *x))).encode()).hexdigest()


def draw(texts, lang):
    """every candidate of all files, by class, in the order of the draw"""
    rows = {c: {} for c in CLASSES}
    for f, t in texts.items():
        starts = [0] + [q.end() for q in re.finditer("\n", t)]
        for c, a, b, new in candidates(t, lang):
            if t[a:b] != new: rows[c][f, a, b, new] = dict(cls=c, file=f, line=line_of(starts, a) + 1, start=a, end=b, old=t[a:b], new=new)
    return {c: sorted(r.values(), key=lambda x: rank(lang, c, x["file"], x["line"], x["old"], x["new"])) for c, r in rows.items()}
