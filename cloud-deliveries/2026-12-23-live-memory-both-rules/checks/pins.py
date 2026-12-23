"""Renews, in place, the pins that merely follow from changed sources of the reference evaluator.
pins.py TREE [OLD_TREE]      OLD_TREE is the consistent tree TREE was patched from (default: this repository's checkout).

A site of a table moves with its text. Its new place is looked up by the text together with bytes before it, after it and on both
sides, each window being the shortest that occurs once in the old source; each window that is found must occur once in the new
source, and all of them must give one place; if they give several, the one whose innermost brackets hold the same text. The order and nesting of all sites must survive. Otherwise the tool stops.
Every pin found in TREE must hold the old value or the right new one, else the tool stops. Nothing is written before all is computed.
Not touched: digests of Windows images, of records and of diagnostics. No site is added for new code: that is said, not checked."""
import ast, hashlib, json, re, sys
from pathlib import Path
from types import ModuleType
sys.dont_write_bytecode = True

SRC, RUN = "reference/ocaml/src/", "reference/ocaml/run.py"
def sha(b): return hashlib.sha256(b).hexdigest()
def stop(text): raise SystemExit("REFUSED: " + text)
def pair(b): return (len(b), sha(b))

# ---------------------------------------------------------------- places
STEPS = (0, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096)

def times(text, part):
    """0, 1 or 2 (= more than once), overlaps counted, and the first place."""
    p = text.find(part)
    return (0, -1) if p < 0 else (1, p) if text.find(part, p + 1) < 0 else (2, p)

def group(text, s, e):
    """What stands around text[s:e] in its innermost brackets: (before, after), or None. Brackets in strings only lead to a refusal."""
    p, depth = s, 0
    while depth >= 0:
        p -= 1
        if p < max(0, s - 4000): return None
        depth += (text[p] in b")]}") - (text[p] in b"([{")
    q, depth = e, 0
    while depth >= 0:
        if q >= min(len(text), e + 4000): return None
        depth += (text[q] in b"([{") - (text[q] in b")]}"); q += 1
    return text[p:s], text[e:q]

def place(a, b, s, e, what):
    """The place in b of a[s:e], or None if its text with its context isn't there."""
    found = set()
    for left, right in ((1, 1), (1, 0), (0, 1)):
        for n in STEPS:
            p, q = max(0, s - n * left), min(len(a), e + n * right)
            if times(a, a[p:q])[0] != 1: continue
            count, at = times(b, a[p:q])
            if count == 1: found.add(at + s - p)
            if count < 2: break              # a longer window can't be found either; with two places a longer one may decide
    if len(found) > 1:                       # new text beside the site repeats it: the place in the same bracketed expression counts
        mine = group(a, s, e)
        same = {f for f in found if mine and group(b, f, f + e - s) == mine}
        if len(same) == 1: found = same
    if len(found) > 1: stop("%s has more than one candidate place: %s  %r" % (what, sorted(found), a[s:e][:80]))
    return found.pop() if found else None

def span(a, b, s, e, what):
    """New start and end. If text inside a long site changed, its two ends are looked up, each with 24 bytes of the inside."""
    at = place(a, b, s, e, what)
    if at is not None: return at, at + e - s, False
    if e - s >= 48:
        p, q = place(a, b, s, s + 24, what), place(a, b, e - 24, e, what)
        if p is not None and q is not None and p < q: return p, q + 24, True
    stop("%s has no place in the new source: %r" % (what, a[s:e][:160]))

def same_shape(old, new, what):
    """Order of all starts and ends, ties included."""
    def shape(rows):
        points = sorted((v, i, k) for i, r in enumerate(rows) for k, v in enumerate(r))
        rank, out, last = -1, {}, None
        for v, i, k in points:
            if v != last: rank += 1; last = v
            out[i, k] = rank
        return out
    x, y = shape(old), shape(new)
    for key in x:
        if x[key] != y[key]: stop("%s: the order of the sites changed at row %d" % (what, key[0] + 1))

def renumber(text, pattern, rows, what):
    """Puts numbers into the JSON text and leaves every other byte alone."""
    rows, n = iter(rows), [0]
    def one(m):
        n[0] += 1; out, last = b"", m.start()
        for k, v in enumerate(next(rows), 1): out += text[last:m.start(k)] + str(v).encode(); last = m.end(k)
        return out + text[last:m.end()]
    text2 = re.sub(pattern, one, text)
    if next(rows, None) is not None: stop(what + ": rows not found in the text")
    return text2

def once(text, was, now, what):
    if text.count(was) != 1: stop("%s: %d places for %s" % (what, text.count(was), was.decode()))
    return text.replace(was, now)

# ---------------------------------------------------------------- run.py
def pins(raw):
    """{(constant, key): (value, first byte, end)} for the pins of sources in run.py"""
    starts = [0]
    for line in raw.split(b"\n"): starts.append(starts[-1] + len(line) + 1)
    where = lambda n: (starts[n.lineno - 1] + n.col_offset, starts[n.end_lineno - 1] + n.end_col_offset)
    out = {}
    for node in ast.parse(raw).body:
        if not isinstance(node, ast.Assign) or not isinstance(node.targets[0], ast.Name): continue
        name, v = node.targets[0].id, node.value
        if name in ("READ_REGIONS", "REGULAR_SOURCES", "PROBE_SOURCES", "SITE_TABLES"):
            for k, x in zip(v.keys, v.values): out[name, k.value] = (ast.literal_eval(x), *where(x))
        elif name == "GUARD_SITES": out[name, ""] = (ast.literal_eval(v), *where(v))
        elif name in ("SOURCE_LOCK", "SWITCH_LOCKS"):
            parts = [("", v)] if name == "SOURCE_LOCK" else [(k.value + " ", x) for k, x in zip(v.keys, v.values)]
            for tag, x in parts:
                s, e = where(x)
                for m in re.finditer(rb"([0-9a-f]{64}) (\d+)(?= ([a-z_]+\.mli?)\b)", raw[s:e]):
                    out[name, tag + m[3].decode()] = ((int(m[2]), m[1].decode()), s + m.start(), s + m.end())
    return out

def text_of(key, value):
    if key[0] in ("SOURCE_LOCK", "SWITCH_LOCKS"): return b"%s %d" % (value[1].encode(), value[0])
    return str(value).encode() if key[0] == "READ_REGIONS" else ("(%d, '%s')" % value).encode()

def load(path):
    m = ModuleType("runner_" + str(abs(hash(str(path))))); m.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec"), vars(m)); return m

# ---------------------------------------------------------------- the tree
SKIP = {".git", "cloud-deliveries", "__pycache__"}
def files(root):
    for p in sorted(root.iterdir()):
        if p.name in SKIP or p.is_symlink(): continue
        if p.is_dir(): yield from files(p)
        else: yield p
HEX = re.compile(rb"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")

def main():
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    tree = Path(sys.argv[1]).resolve()
    old = Path(sys.argv[2]).resolve() if len(sys.argv) == 3 else Path(__file__).resolve().parents[3]
    say, notes, out = [], [], {}                         # out: relative path -> new bytes
    o = lambda p: (old / p).read_bytes()
    t = lambda p: out[p] if p in out else (tree / p).read_bytes()
    runner = load(old / RUN); mine = load(tree / RUN)
    was, has = pins(o(RUN)), pins(t(RUN))

    # 0. OLD_TREE must be consistent, else nothing can be said about TREE
    def staged(root, module, regions, tables, guards, probe):
        """The staged bytes of every source, by the functions of TREE's run.py"""
        res = {}
        module.READ_REGIONS = regions
        for name in sorted([m + ".ml" for m in module.MODULES] + [m + ".mli" for m in module.INTERFACES]):
            file = ("probe_switch_probe.ml" if probe else "probe_switch_regular.ml") if name == "probe_switch.ml" else name
            data = root(SRC + file)
            if name in regions: data = module.program_profile(data, probe, {"bytes": len(data), "sha256": sha(data)}, name)
            if probe and name[:-3] in tables: data = module.instrument_sites(data, tables[name[:-3]], name[:-3])
            res[name, "read"] = data
            if probe and name in guards: data = module.instrument_guard_sites(data, guards[name])
            res[name] = module.guard_profile(data, probe)
        return res
    def expected(root, module, table_bytes, guard_bytes):
        """Every source pin of run.py as it follows from the bytes"""
        names = [m + ".ml" for m in module.MODULES if m != "probe_switch"] + [m + ".mli" for m in module.INTERFACES]
        regions = {n: root(SRC + n).count(b"(* probe only *)") for n in module.READ_REGIONS}
        tables = {m: json.loads(b) for m, b in table_bytes.items()}; guards = json.loads(guard_bytes)["modules"]
        regular = staged(root, module, regions, tables, guards, False); probe = staged(root, module, regions, tables, guards, True)
        want = {("SOURCE_LOCK", n): pair(root(SRC + n)) for n in names}
        want.update({("SWITCH_LOCKS", k + " probe_switch.ml"): pair(root(SRC + "probe_switch_%s.ml" % k)) for k in ("regular", "probe")})
        want.update({("READ_REGIONS", n): v for n, v in regions.items()})
        want.update({("SITE_TABLES", m): pair(b) for m, b in table_bytes.items()}); want["GUARD_SITES", ""] = pair(guard_bytes)
        want.update({("REGULAR_SOURCES", n): pair(regular[n]) for n in module.REGULAR_SOURCES})
        want.update({("PROBE_SOURCES", n): pair(probe[n]) for n in module.PROBE_SOURCES})
        for n in names:                                  # what build() compares with the lock of the unstaged source
            for kind, res in (("REGULAR_SOURCES", regular), ("PROBE_SOURCES", probe)):
                if (kind, n) not in want and pair(res[n]) != want["SOURCE_LOCK", n]: stop("%s has no row for %s, which staging changes" % (kind, n))
        return want
    mods = list(runner.SITE_TABLES)
    tables = {m: o(SRC + m + "-sites.json") for m in mods}; guard = o(SRC + "guard-sites.json")
    right = expected(o, runner, tables, guard)
    bad = [k for k in right if was.get(k, (None,))[0] != right[k]]
    if bad or set(was) != set(right): stop("OLD_TREE %s isn't consistent: %s" % (old, bad or set(was) ^ set(right)))
    for m, b in tables.items():
        found = json.loads(t(SRC + m + "-sites.json"))["source_sha256"]
        if found not in (sha(o(SRC + m + ".ml")), sha(t(SRC + m + ".ml"))): stop("%s-sites.json of TREE belongs to neither OLD_TREE's source nor its own" % m)

    # 1. read sites, on the sources
    new_tables = {}
    for m, raw in tables.items():
        a, b, table = o(SRC + m + ".ml"), t(SRC + m + ".ml"), json.loads(raw)
        if a != b:
            rows, inside = [], []
            for s in table["sites"]:
                p, q, changed = span(a, b, s["start"], s["end"], "%s site %d" % (m, s["id"])); rows.append((p, q))
                if changed:
                    if s["form"] != "arm": stop("%s site %d (%s) has new text inside: %r -> %r" % (m, s["id"], s["form"], a[s["start"]:s["end"]], b[p:q]))
                    inside.append(s["id"])
            same_shape([(s["start"], s["end"]) for s in table["sites"]], rows, m + "-sites.json")
            raw = renumber(raw, rb'"start": ?(\d+),\s*"end": ?(\d+)', rows, m + "-sites.json")
            raw = once(raw, sha(a).encode(), sha(b).encode(), m + "-sites.json")
            moved = sum((s["start"], s["end"]) != r for s, r in zip(table["sites"], rows))
            for s, r in zip(table["sites"], rows): s["start"], s["end"] = r
            table["source_sha256"] = sha(b)
            if json.loads(raw) != table: stop(m + "-sites.json: the rewritten text says something else")
            say.append("%s-sites.json: %d of %d sites moved%s" % (m, moved, len(rows), "; new text inside arms %s" % inside if inside else ""))
        new_tables[m] = raw

    # 2. guard sites, on the sources with the read sites in them
    spec = json.loads(guard); new_guard = guard
    old_stage = staged(o, runner, dict(runner.READ_REGIONS), {m: json.loads(b) for m, b in tables.items()}, {}, True)
    regions = {n: t(SRC + n).count(b"(* probe only *)") for n in mine.READ_REGIONS}
    new_stage = staged(t, mine, regions, {m: json.loads(b) for m, b in new_tables.items()}, {}, True)
    for name, module in spec["modules"].items():
        a, b = old_stage[name, "read"], new_stage[name, "read"]
        if a == b: continue
        rows, was_rows = [], [s["range"] for s in module["sites"]]
        for s in module["sites"]:
            p, op, end, q = s["range"]; p2, q2, changed = span(a, b, p, q, "guard " + s["site"])
            if changed: stop("guard %s has new text inside: %r" % (s["site"], b[p2:q2]))
            rows.append([p2, p2 + op - p, p2 + end - p, q2])
        same_shape(was_rows, rows, "guard-sites.json " + name)
        head = new_guard.index(b'"%s"' % name.encode()); tail = new_guard.find(b'"source_sha256"', new_guard.index(b'"source_sha256"', head) + 1)
        if tail < 0: tail = len(new_guard)
        part = renumber(new_guard[head:tail], rb'"range": ?\[\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)', rows, "guard-sites.json " + name)
        part = once(part, sha(a).encode(), sha(b).encode(), "guard-sites.json " + name)
        new_guard = new_guard[:head] + part + new_guard[tail:]
        module["source_sha256"] = sha(b)
        for s, r in zip(module["sites"], rows): s["range"] = r
        if json.loads(new_guard) != spec: stop("guard-sites.json: the rewritten text says something else")
        say.append("guard-sites.json: %d of %d sites of %s moved" % (sum(x != y for x, y in zip(was_rows, rows)), len(rows), name))
    for file, before, after in [(m + "-sites.json", tables[m], new_tables[m]) for m in mods] + [("guard-sites.json", guard, new_guard)]:
        found = (tree / SRC / file).read_bytes()
        if found not in (before, after): stop("%s of TREE is neither OLD_TREE's nor the moved one" % file)
        if found != after: out[SRC + file] = after

    # 3. run.py
    want = expected(t, mine, new_tables, new_guard); raw = t(RUN); edits = []
    if set(has) != set(want): stop("run.py pins other names than expected: %s" % (set(has) ^ set(want)))
    for key, value in want.items():
        found, s, e = has[key]
        if found == value: continue
        if found != was[key][0]: stop("run.py %s %s holds %s, neither OLD_TREE's value nor the right one %s" % (*key, found, value))
        edits.append((s, e, text_of(key, value))); say.append("run.py %s %s: %s -> %s" % (*key, found, value))
    for s, e, new in sorted(edits, reverse=True): raw = raw[:s] + new + raw[e:]
    if edits: out[RUN] = raw

    # 4. any other file that names the digest of a changed file, until nothing changes
    texts = {}
    for p in files(tree):
        rel = p.relative_to(tree).as_posix(); found = {m.decode() for m in HEX.findall(p.read_bytes())}
        if found: texts[rel] = found
    done, todo = set(), sorted({p.relative_to(tree).as_posix() for p in files(tree) if (old / p.relative_to(tree)).is_file()
                               and p.read_bytes() != (old / p.relative_to(tree)).read_bytes()} | set(out))
    changed_files = {}
    while todo:
        rel = todo.pop(0)
        if (old / rel).read_bytes() == t(rel): continue
        if rel in done: stop("the pins of %s go in a circle" % rel)
        done.add(rel); x, y = o(rel), t(rel); changed_files[rel] = (x, y)
        for holder, found in texts.items():
            if sha(x) not in found or holder in (rel, RUN) or holder.startswith(SRC): continue
            if "/frozen/" in "/" + holder or holder.endswith(".md"):
                notes.append("%s names the old digest of %s (a record or prose, left alone)" % (holder, rel)); continue
            data = t(holder); pieces, last = [], 0
            for m in re.finditer(sha(x).encode(), data):
                pieces.append(data[last:m.start()] + sha(y).encode()); last = m.end()
            new = b"".join(pieces) + data[last:]
            at = new.find(sha(y).encode()); lo, hi = max(0, at - 120), at + 184; near = new[lo:hi]
            size = re.compile(rb"(?<!\d)%d(?!\d)" % len(x))
            sized = len(size.findall(near)) == 1
            if sized: new = new[:lo] + size.sub(str(len(y)).encode(), near) + new[hi:]
            say.append("%s: digest of %s %s -> %s%s" % (holder, rel, sha(x), sha(y), " and its size" if sized else ""))
            out[holder] = new
            if holder in done: stop("the pins of %s go in a circle" % holder)
            if holder not in todo: todo.append(holder)
    # a pin that OLD_TREE has must be there in TREE, with the right value: this finds a pin with a wrong byte
    core = [RUN] + [SRC + p.name for p in (old / SRC).iterdir()]
    digests = {sha(o(p)): p for p in core if (tree / p).is_file()}
    outside = []
    for p in files(old):
        rel = p.relative_to(old).as_posix()
        for d in {m.decode() for m in HEX.findall(p.read_bytes())} & set(digests):
            target = digests[d]
            if not (tree / rel).is_file():
                if o(target) != t(target): outside.append((rel, target))
            elif sha(t(target)).encode() not in t(rel) and not ("/frozen/" in "/" + rel or rel.endswith(".md")):
                stop("%s should pin %s and doesn't hold its digest, old or new" % (rel, target))
    for rel, target in outside: notes.append("%s, not in TREE, pins %s and needs the new digest %s" % (rel, target, sha(t(target))))

    # 5. write, then say what stays
    for rel, data in out.items(): (tree / rel).write_bytes(data)
    for line in say: print("changed", line)
    print("files written: %s" % (", ".join(sorted(out)) or "none"))
    sources = [r for r in changed_files if r.startswith(SRC) and r.endswith((".ml", ".mli"))]
    if sources:
        sizes = {len(changed_files[r][0]): r for r in [*sources, RUN] if r in changed_files}
        for p in files(tree):
            if p.suffix not in (".py", ".md", ".ml", ".mli"): continue
            body = p.read_bytes()
            for n, r in sizes.items():
                if re.search(rb"(?<![\w.])%d(?![\w])" % n, body): notes.append("%s has the number %d, the old size of %s" % (p.relative_to(tree), n, r))
        for profile, (n, d) in mine.REFERENCE_IMAGES.items(): notes.append("run.py REFERENCE_IMAGES %s (%d, %s…): needs a Windows build" % (profile, n, d[:12]))
        rules = json.loads(t("reference/ocaml/tools/source-gate/scope-rules.json"))["rules"]
        for r in rules:
            for n, d in r["whole_file_dependencies"].items():
                if SRC + n in sources: notes.append("scope-rules.json rule %s depends on staged %s %s…: %s" % (r["rule"], n, d[:12],
                    "was right before" if d == right.get(("PROBE_SOURCES", n), (0, ""))[1] else "was stale already in OLD_TREE"))
        notes.append("records and diagnostics bound in run.py: not touched; suites.py compares them")
        notes.append("new code in %s has no sites of its own: a new read or comparison isn't observed by the probe image" % ", ".join(s[len(SRC):] for s in sources))
    for line in notes: print("stays  ", line)
main()
