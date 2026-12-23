"""Do the images of the editions 1 to 3 stay what they were?   python3 older_text.py OLD NEW [PLANT]
OLD and NEW are copies of the repository before and after the patch. For each stored start of an older edition, in both build modes, the seven units are
printed by both. The C compiler's preprocessor then takes out what stands behind a flag of edition 4. If the text that is left is the same, the compiler
gets the same input, so the image is the same. The offers and the words of a refusal are compared too. PLANT changes a shared line of NEW (a control)."""
import collections, glob, hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent


def starts(root):
    found = []
    names = (glob.glob(f"{root}/compiler/m2/**/*.json", recursive=True) + glob.glob(f"{root}/reference/ocaml/*.json"))
    whole = lambda x: isinstance(x, dict) and {"program", "context", "pool"} <= set(x)
    for name in sorted(names):
        try:
            d = json.load(open(name, encoding="utf-8"))
        except (ValueError, UnicodeError):
            continue
        if "/E4/" in name:
            continue
        at, waiting = [], [([], d)]
        while waiting:
            path, x = waiting.pop()
            if whole(x):
                at.append(path)
            elif isinstance(x, (list, dict)) and len(path) < 3:
                waiting += [([*path, k], y) for k, y in (x.items() if isinstance(x, dict) else enumerate(x)) if isinstance(y, (list, dict))]
        found += [(str(pathlib.Path(name).relative_to(root)), path) for path in at]
    return found


def preprocessed(folder, name):
    p = subprocess.run(["gcc", "-std=c11", "-E", "-P", "-I", folder, "-I", HERE / "shim", f"{folder}/{name}"], capture_output=True, check=True)
    return hashlib.sha256(re.sub(rb"\s*([^\w\s])\s*", rb"\1", b" ".join(p.stdout.split()))).hexdigest()  # without the spaces beside a sign


def worker(root, rows, out):
    sys.path.insert(0, root + "/compiler/m2/machine")
    sys.setrecursionlimit(100000)
    import a1_bundle, a1_emit
    known, got = {}, []
    for name, path in json.load(open(rows)):
        d = json.load(open(f"{root}/{name}", encoding="utf-8"))
        for k in path:
            d = d[k]
        for mode in ("production", "development"):
            try:
                raw = a1_emit.written(d)
                units, meta = a1_bundle.bundle(raw, mode, None, 1 if mode == "development" else 0)
                offers = [a1_emit.prepare(raw, o)[1] for o in ("ordinary", "linked-exact")]
            except Exception as why:  # a refusal, or the writer's own error: the words must stay
                got.append(["refused", type(why).__name__ + " " + str(why).replace(root, "")[:300]])
                continue
            program = units.pop("program.c")
            key = hashlib.sha256(repr(sorted(units.items())).encode()).hexdigest()
            if key not in known:
                with tempfile.TemporaryDirectory() as t:
                    for n, b in units.items():
                        (pathlib.Path(t) / n).write_bytes(b)
                    (pathlib.Path(t) / "headers.c").write_bytes(program[:program.index(b'#include "a1.h"')] + b'#include "a1.h"\n')
                    known[key] = [preprocessed(t, n) for n in sorted(u for u in units if u.endswith(".c"))] + [preprocessed(t, "headers.c")]
            got.append([meta["flags"][-1], known[key], hashlib.sha256(program).hexdigest(), meta["flags"], meta["descriptor"], [hashlib.sha256(o).hexdigest() for o in offers]])
    json.dump(got, open(out, "w"))


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(*sys.argv[2:])
        sys.exit()
    old, new = (str(pathlib.Path(x).resolve()) for x in sys.argv[1:3])
    with tempfile.TemporaryDirectory() as t:
        if len(sys.argv) > 3:
            shutil.copytree(new + "/compiler", t + "/new/compiler"); shutil.copytree(new + "/reference", t + "/new/reference")
            new, p = t + "/new", pathlib.Path(t + "/new/compiler/m2/runtime/a1_records.c")
            text = p.read_text(); assert text.count('"tuple","get"') == 1
            p.write_text(text.replace('"tuple","get"', '"tuple","gets"'))
        rows, n, running = starts(old), 3, []
        for i in range(n):
            json.dump(rows[i::n], open(f"{t}/{i}", "w"))
        for side, root in (("a", old), ("b", new)):
            running = [subprocess.Popen([sys.executable, "-B", __file__, "worker", root, f"{t}/{i}", f"{t}/{side}{i}"]) for i in range(n)]
            assert not any(p.wait() for p in running), "a worker broke off"
        count, first = collections.Counter(), None
        for i in range(n):
            for k, (x, y) in enumerate(zip(json.load(open(f"{t}/a{i}")), json.load(open(f"{t}/b{i}")), strict=True)):
                count[x[0], "the same" if x == y else "DIFFERENT"] += 1
                first = first or (x != y and (rows[i::n][k // 2], str(x)[:300], str(y)[:300]))
    print(len(rows), "stored starts, two build modes each")
    for (kind, how), m in sorted(count.items()):
        print(f"{m:6} {kind:12} {how}")
    if first:
        print("first difference:", *first, sep="\n  ")
