"""M2's sized reader against the M1 reader it replaces (machine/sized_read.py). No build, no decoder, no image.

Run: python -B compiler/m2/development/a1_sized.py NEW_DIR
NEW_DIR is a fresh absolute path. Windows only, like the launcher.

Parts:
  sizes      file sizes against limits: the same bytes, or the same refusal record
  changes    a file that grows or shrinks between the size and the read
  absent     a missing file and a folder: the same exception
  requests   what each reader asks for; the sized one never asks for the full limit of a file that stays still
  weakened   two wrong readers, made from the sized reader's own text: each must differ
  processes  which reader each module holds, in fresh processes, for M2's programs and for M1's own
Exit 0 when every part gives its expected result, 1 otherwise."""
import contextlib
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

M2 = Path(__file__).resolve().parents[1]
M1 = M2.parent / "m1"
sys.path[:0] = [str(M2 / "machine"), str(M1 / "machine")]
import image
from image import GateError

M1_READER = image.blob
import sized_read

SIZED = sized_read.blob
SOURCE = M2 / "machine" / "sized_read.py"
SIZES = (0, 1, 23, 24, 25, 4096, 70000)
LIMITS = (0, 1, 24, 4096, 70000, None)
# size when measured, size when read, limit
CHANGES = ((0, 1, 24), (0, 24, 24), (0, 25, 24), (23, 24, 24), (23, 25, 24), (24, 25, 24), (24, 70000, 24), (1, 4096, 4096),
           (1, 4097, 4096), (4096, 70000, 70000), (4096, 70001, 70000), (10, 70000, None), (0, 70000, None),
           (70000, 4096, None), (4096, 1, 4096), (25, 24, 24), (24, 0, 24), (1, 0, 1))


def data(size):
    return (bytes(range(251)) * (size // 251 + 1))[:size]


def outcome(reader, path, limit):
    """The bytes, the refusal's whole record, or the exception."""
    try:
        return reader(path) if limit is None else reader(path, limit)
    except GateError as error:
        return dict(error.record)
    except OSError as error:
        return type(error).__name__, error.errno, error.winerror, str(error)


@contextlib.contextmanager
def after_size(path, act):
    """Call act once, right after the reader has taken this file's size."""
    real, left = Path.stat, [act]

    def stat(self, **options):
        result = real(self, **options)
        if left and str(self) == str(path):
            left.pop()()
        return result
    Path.stat = stat
    try:
        yield
    finally:
        Path.stat = real
    if left:
        raise AssertionError("the reader took no size")


def changed(reader, path, before, after, limit):
    path.write_bytes(data(before))

    def act():
        with path.open("r+b") as f:
            f.write(data(after))
            f.truncate()
    with after_size(path, act):
        return outcome(reader, path, limit)


def requested(reader, path):
    """The sizes that the reader asks of the open file."""
    real, asked = Path.open, []

    class File:
        def __init__(self, inner):
            self.inner = inner
        def __enter__(self):
            return self
        def __exit__(self, *error):
            self.inner.close()
        def read(self, size=-1):
            asked.append(size)
            return self.inner.read(size)
    Path.open = lambda self, *a, **k: File(real(self, *a, **k))
    try:
        reader(path)
    finally:
        Path.open = real
    return asked


def altered(old, new):
    """The sized reader with one change, without its replacement of image.blob."""
    text = SOURCE.read_text(encoding="utf-8").split("\n# m2_run.py")[0]
    if text.count(old) != 1:
        raise AssertionError("anchor " + old)
    loaded = ModuleType("weakened")
    exec(compile(text.replace(old, new), str(SOURCE), "exec"), loaded.__dict__)
    return loaded.blob


def compared(reader, root):
    """Every size and every change, for one reader against M1's: the names of the cases that differ."""
    path, differ = root / "file", []
    for size in SIZES:
        path.write_bytes(data(size))
        for limit in LIMITS:
            if outcome(reader, path, limit) != outcome(M1_READER, path, limit):
                differ.append("sizes/%d of %s" % (size, limit))
    for before, after, limit in CHANGES:
        if changed(reader, path, before, after, limit) != changed(M1_READER, path, before, after, limit):
            differ.append("changes/%d to %d of %s" % (before, after, limit))
    return differ


PROBE = r"""
import json, sys
sys.path[:0] = json.loads(sys.argv[1])
for name in json.loads(sys.argv[2]):
    __import__(name)
held = {n: "M1" if m.blob.__module__ == "image" else m.blob.__module__
        for n, m in sorted(sys.modules.items()) if callable(getattr(m, "__dict__", {}).get("blob"))}
print(json.dumps(dict(held=held, checked_file=sys.modules["image"].checked_file.__globals__["blob"].__module__,
                      sized_loaded="sized_read" in sys.modules, machine=sys.modules["machine"].__file__)))
"""


def held(paths, names):
    done = subprocess.run([sys.executable, "-B", "-c", PROBE, json.dumps([str(p) for p in paths]), json.dumps(names)],
                          capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise AssertionError(done.stderr[-800:])
    return json.loads(done.stdout)


def main(argv):
    if len(argv) != 1:
        raise SystemExit(__doc__)
    root = Path(argv[0])
    if not root.is_absolute() or root.exists():
        raise SystemExit("NEW_DIR must be a fresh absolute path")
    root.mkdir(parents=True)
    result = dict(failed=[])

    def check(part, case, ok, **details):
        result.setdefault(part, []).append(dict(case=case, result="pass" if ok else "FAIL", **details))
        if not ok:
            result["failed"].append(part + "/" + case)

    path = root / "file"
    check("sizes", "two readers", M1_READER is not SIZED and M1_READER.__module__ == "image")
    for size in SIZES:
        path.write_bytes(data(size))
        for limit in LIMITS:
            one, two = outcome(M1_READER, path, limit), outcome(SIZED, path, limit)
            expected = isinstance(one, bytes) == (limit is None or size <= limit)
            check("sizes", "%d of %s" % (size, limit), one == two and expected,
                  saw="bytes" if isinstance(two, bytes) else two["check"].split(":")[0])
    for before, after, limit in CHANGES:
        one, two = (changed(reader, path, before, after, limit) for reader in (M1_READER, SIZED))
        refusal = None if limit is None else "file size" if before > limit else "file read" if after > limit else None
        expected = one == data(after) if refusal is None else isinstance(one, dict) and one["check"].split(":")[0] == refusal
        check("changes", "%d to %d of %s" % (before, after, limit), one == two and expected,
              saw="bytes" if isinstance(two, bytes) else two["check"])
    for name, target in (("missing file", root / "missing"), ("folder", root)):
        one, two = outcome(M1_READER, target, None), outcome(SIZED, target, None)
        check("absent", name, one == two and isinstance(one, tuple), saw=list(two))
    for size in (0, 1, 70000):
        path.write_bytes(data(size))
        one, two = requested(M1_READER, path), requested(SIZED, path)
        check("requests", str(size), (one, two) == ([image.MAX_FILE + 1], [size + 1]), M1=one, sized=two)
    for name, old, new, part in (
            ("stops at the first size", "if len(result) > size:", "if False:", "changes/"),
            ("no second limit check", '    image.bound(len(result), maximum, "file read")\n', "", "changes/")):
        differ = compared(altered(old, new), root)
        check("weakened", name, bool(differ) and all(x.startswith(part) for x in differ), caught_by=differ)
    check("weakened", "the reader as it is", compared(altered("size + 1", "size + 1"), root) == [])

    m2 = [M2 / "machine", M1 / "machine", M2 / "integration", M1 / "integration"]
    m1 = [M1 / "machine", M1 / "integration"]
    for name, paths, names, sized in (
            ("check_image.py", m2, ["check_image"], True), ("launcher.py alone", m2, ["launcher"], True),
            ("m2_run.py, then launcher.py", m2, ["m2_run", "launcher"], True),
            ("M1's launcher.py", m1, ["launcher"], False), ("M1's machine.py", m1, ["machine"], False),
            ("M1's m1_run.py", m1, ["m1_run"], False)):
        seen = held(paths, names)
        want = "sized_read" if sized else "M1"
        ok = (seen["sized_loaded"] is sized and set(seen["held"].values()) == {want} and {"image", "machine"} <= set(seen["held"])
              and seen["checked_file"] == ("sized_read" if sized else "image"))
        check("processes", name, ok, held=seen["held"])
    result["counts"] = {k: len(v) for k, v in result.items() if isinstance(v, list) and k != "failed"}
    print(json.dumps(result, indent=1))
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
