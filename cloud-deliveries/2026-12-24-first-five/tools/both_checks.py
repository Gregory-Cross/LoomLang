"""both_checks.py REPOSITORY: the ten faults in Shelf/First.lean that edition 3's check plants, seen by edition 4's check, two at a time.
Both folders are built. A fault may stop edition 4's build (a weaker theorem can't be carried over) or move a fingerprint; both count as noticed."""
import importlib.util, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(sys.argv[1]).resolve() / "reference/lean"; sys.dont_write_bytecode = True
def load(d):
    s = importlib.util.spec_from_file_location(d.name.replace("-", ""), d / "checks/check.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
three, four = load(R / "E3-shelf"), load(R / "E4-shelf")
def one(fault):
    title, file, old, new, *more = fault
    with tempfile.TemporaryDirectory() as t:
        place = four.copy(Path(t), True); f = place.parent / "E3-shelf" / file[0]
        f.write_text(re.sub(old, new, f.read_text(encoding="utf-8")) + "".join(more), encoding="utf-8")
        said = []; code = four.check(place, lambda x: said.extend(str(x).splitlines()))
    return code, f"{'noticed' if code else 'NOT NOTICED'}: {title}: {said[-1][:110]}"
chosen = [f for f in three.FAULTS if f[1] == ["Shelf/First.lean"]]
with ThreadPoolExecutor(2) as pool: out = list(pool.map(one, chosen))
print("\n".join(x for _, x in out)); print(f"{sum(bool(c) for c, _ in out)} of {len(out)} noticed"); sys.exit(not all(c for c, _ in out))
