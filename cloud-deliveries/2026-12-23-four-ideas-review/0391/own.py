"""Own writer and own reader of the table, from EDITION-PROPOSAL.md only (answer.py is not imported).

A store maps a name to ("n", digits) | ("t", [names]) | ("c", choice, ordinal, name).
"""
import re

def rows_of(store, roots, look=None):
    """Post-order, first completion. Two passes per body on an explicit stack."""
    rows, tags, row_no, tag_no, done = [], [], {}, {}, {}
    for root in roots:
        todo = [(root, False)]
        while todo:
            name, back = todo.pop()
            if name in done:
                continue
            body = store[name]
            if look is not None: look(name, back)
            kids = [] if body[0] == "n" else body[1] if body[0] == "t" else [body[3]]
            if not back:
                todo.append((name, True))
                todo.extend((k, False) for k in reversed(kids))
                continue
            nums = tuple(done[k] for k in kids)
            if body[0] == "c":
                tag = (body[1], body[2])
                if tag not in tag_no:
                    tag_no[tag] = len(tags); tags.append(tag)
                key = ("c", tag_no[tag]) + nums
            else:
                key = ("n", body[1]) if body[0] == "n" else ("t",) + nums
            if key not in row_no:
                row_no[key] = len(rows); rows.append(key)
            done[name] = row_no[key]
    return tags, rows, [done[r] for r in roots]

def text(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

def write(tags, rows, roots):
    j = lambda xs: "[" + ",".join(map(str, xs)) + "]"
    def row(r):
        if r[0] == "n": return '["n",%s]' % text(r[1])
        if r[0] == "t": return '["t",%s]' % j(r[1:])
        return '["c",%d,%d]' % r[1:]
    return ('["A1",%s,%s,%s]\n' % (j("[%s,%s]" % (text(n), text(o)) for n, o in tags),
                                   j(map(row, rows)), j(roots))).encode()

def table(store, roots):
    return write(*rows_of(store, roots))

NUM = r"(?:0|[1-9][0-9]*)"
STR = r'"(?:[^"\\\x00-\x1f]|\\["\\])*"'
TAG = re.compile(r'\[(%s),"(%s)"\]' % (STR, NUM))
ROW = re.compile(r'\["n","(%s)"\]|\["t",\[((?:%s(?:,%s)*)?)\]\]|\["c",(%s),(%s)\]' % ((NUM,) * 5))
IDS = re.compile(r'%s(?:,%s)*' % (NUM, NUM))

class Refused(Exception): pass

def read(raw, declared=None, roots_wanted=None):
    """Closed grammar by position, then the four conditions of one form. Never re-encodes."""
    try: s = raw.decode("utf-8")
    except UnicodeDecodeError: raise Refused("utf-8")
    at = 0
    def lit(x):
        nonlocal at
        if not s.startswith(x, at): raise Refused("grammar at %d" % at)
        at += len(x)
    def many(pattern):
        nonlocal at
        out = []
        while not s.startswith("]", at):
            if out: lit(",")
            m = pattern.match(s, at)
            if not m: raise Refused("grammar at %d" % at)
            out.append(m); at = m.end()
        return out
    lit('["A1",['); tags = [(re.sub(r"\\(.)", r"\1", m[1][1:-1]), m[2]) for m in many(TAG)]
    lit("],["); got = many(ROW)
    lit("],["); m = IDS.match(s, at); at = m.end() if m else at
    roots = [int(x) for x in m[0].split(",")] if m else []
    lit("]]\n")
    if at != len(s): raise Refused("trailing")
    for name, o in tags:
        if set(name) & set(".(),⟨⟩"): raise Refused("name")
        if declared is not None and (name not in declared or int(o) >= declared[name]): raise Refused("undeclared")
    if not roots or roots_wanted not in (None, len(roots)): raise Refused("roots")
    rows = []
    for i, m in enumerate(got):
        if m[1] is not None: row = ("n", m[1])
        elif m[2] is not None: row = ("t",) + tuple(int(x) for x in m[2].split(",") if x)
        else: row = ("c", int(m[3]), int(m[4]))
        refs = () if row[0] == "n" else row[1:] if row[0] == "t" else row[2:]
        if any(r >= i for r in refs): raise Refused("not backward")
        if row[0] == "c" and row[1] >= len(tags): raise Refused("tag number")
        rows.append(row)
    if any(r >= len(rows) for r in roots): raise Refused("root number")
    if len(set(rows)) != len(rows) or len(set(tags)) != len(tags): raise Refused("twice")
    seen, nxt, nxt_tag = set(), 0, 0
    for root in roots:                       # first finishes must be 0,1,2,...
        todo = [(root, 0)]
        while todo:
            r, back = todo.pop()
            if r in seen: continue
            row = rows[r]
            refs = () if row[0] == "n" else row[1:] if row[0] == "t" else row[2:]
            if not back:
                todo.append((r, 1)); todo.extend((k, 0) for k in reversed(refs)); continue
            if r != nxt: raise Refused("order")
            seen.add(r); nxt += 1
            if row[0] == "c":
                if row[1] > nxt_tag: raise Refused("tag order")
                nxt_tag += row[1] == nxt_tag
    if nxt != len(rows) or nxt_tag != len(tags): raise Refused("unused")
    return tags, rows, roots

def unfold(tags, rows, roots):
    out = []
    for r in rows:
        out.append(r if r[0] == "n" else ("t", tuple(out[k] for k in r[1:])) if r[0] == "t"
                   else ("c",) + tuple(tags[r[1]]) + (out[r[2]],))
    return [out[r] for r in roots]

def printed(tags, rows, roots):
    out = []
    for r in rows:
        out.append(r[1] if r[0] == "n" else "⟨" + ",".join(out[k] for k in r[1:]) + "⟩" if r[0] == "t"
                   else "%s.%s(%s)" % (tags[r[1]] + (out[r[2]],)))
    return [out[r] for r in roots]
