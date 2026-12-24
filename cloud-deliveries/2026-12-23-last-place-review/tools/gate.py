"""gate.py FIRST LAST: the repository's own check of an image's text (check_image.checked_sites) and the stack bound, on the reader's programs compiled with
mingw's GCC at -O0. Every right text must be taken. The bound is counted a second time here, by walking chains of at most 64 waiting frames."""
import concurrent.futures as cf, functools, json, os, re, subprocess, sys, tempfile
from pathlib import Path
import gen, rig
import a1_bundle, check_image as CI


def one(seed):
    data = rig.raw(gen.make(seed)); made = rig.units(data)
    with tempfile.TemporaryDirectory(dir=rig.WORK) as t:
        for n, b in made.items():
            if n.endswith(".h") or n == "program.c":
                Path(t, n).write_bytes(b)
        subprocess.run(["x86_64-w64-mingw32-gcc", "-std=c11", "-O0", "-fno-inline", "-fno-lto", "-fstack-usage", "-S", "program.c"], cwd=t, check=True, capture_output=True)
        lines = [x.strip() for x in Path(t, "program.s").read_text().splitlines()]
        size = {r.split("\t")[0].split(":")[-1]: int(r.split("\t")[1]) for r in Path(t, "program.su").read_text().splitlines()}
    body, name = {}, None
    for x in lines:
        if re.fullmatch(r"(root|definition_\d+|group_\d+):", x):
            name = x[:-1]; body[name] = []
        elif x == ".seh_endproc":
            name = None
        elif name:
            body[name].append(x)
    bad = []
    for f, planned in a1_bundle.call_sites(data).items():
        try:
            CI.checked_sites(f, CI.Body(body[f], dict(symbol=f)), planned)
        except CI.GateError as e:
            bad.append([seed, f, str(e.record)[:200]])
    calls = {f: {m[1] for x in b if (m := re.match(r"call\s+((?:definition|group)_\d+)$", x))} for f, b in body.items()}

    @functools.lru_cache(None)
    def deep(f, left):                                       # `left`: how many frames of definitions may still open, f's own among them
        if f.startswith("group_"):
            return size[f] + max(deep(g, left) for g in calls[f])
        return size[f] + (max((deep(g, left - 1) for g in calls[f]), default=0) if left > 1 else 0)
    for n in range(1, 65):
        want = deep("root", n) if n == 64 else [deep(f, n) for f in calls]
    frames = {f: size[f] for f in body}
    bound = a1_bundle.stack_walk(frames, a1_bundle.generated(data))[0]
    a1_bundle.finish(data, "production", None, frames, 0)
    if bound != want:
        bad.append([seed, "bound", bound, want])
    return bad, any(f.startswith("group_") for f in body), len(body)


if __name__ == "__main__":
    with cf.ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(one, range(int(sys.argv[1]), int(sys.argv[2]) + 1), chunksize=4))
    bad = [x for r in rows for x in r[0]]
    print(json.dumps(dict(programs=len(rows), with_drivers=sum(r[1] for r in rows), functions=sum(r[2] for r in rows), bad=bad[:5], bad_count=len(bad))))
    sys.exit(bool(bad))
