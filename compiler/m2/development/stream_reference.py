"""Prepare one regular OCaml program purchase for the streaming comparator."""

from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
from subprocess import list2cmdline
from types import ModuleType


COMMAND_LINE = 32767  # Windows: CreateProcessW, characters with the final NUL
RUNNER_SHA256 = "02bdd2e8bd00717d0f9a65c293f0eb67d160328c5a79f8d50e644ee98091b6f1"


def _runner(path):
    # Outside patches can point at the installed source. Use the checked
    # bytes directly, with no second file lookup or bytecode cache.
    if path is None:
        path = Path(__file__).resolve().parents[3] / "reference/ocaml/run.py"
    path = path.resolve(strict=True)
    source = path.read_bytes()
    if sha256(source).hexdigest() != RUNNER_SHA256:
        raise ValueError(f"reference runner differs from pin: {path}")
    runner = ModuleType("loom_reference_runner")
    runner.__file__ = str(path)
    exec(compile(source, str(path), "exec"), vars(runner))
    return runner, {"path": str(path), "bytes": len(source), "sha256": RUNNER_SHA256}


def _purchase_key(original):
    # Read only the routing fields. Keep large decimal operands as text and
    # send the entire original byte sequence to the evaluator unchanged.
    doc = json.loads(original.decode("utf-8"), parse_int=str)
    key = doc.get("fixture_key", doc["batch"] + "/" + doc["start"])
    return key + ("/" + doc["reading"] if "reading" in doc else "")


@contextmanager
def reference(build: Path, cwd: Path, original: bytes, observer: str, *,
              runner_path: Path | None = None):
    """Yield argv, environment and bindings. The caller owns cwd and execution."""
    runner, source = _runner(runner_path)
    if observer not in runner.PROGRAM_OBSERVERS:
        raise ValueError(f"unknown program observer: {observer}")
    build = runner.existing_directory(build)
    cwd = runner.existing_directory(cwd)
    manifest_path = build / "build.json"
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    if manifest["profile"] != "regular":
        raise ValueError("a regular evaluator build is required")
    exe = build / "evaluator.exe"
    image = runner.binding(exe, exe.name)
    expected = runner.expected_binding(exe.name, runner.REFERENCE_IMAGES["regular"])
    recorded = manifest.get("executable")
    if image != expected:
        raise ValueError("evaluator differs from the regular reference")
    if (not isinstance(recorded, dict) or type(recorded.get("bytes")) is not int
            or recorded != image):
        raise ValueError("evaluator does not match build.json")
    root = runner.existing_directory(Path(manifest["toolchain_root"]))
    if any(cwd.is_relative_to(folder) for folder in (runner.HERE, build, root)):
        raise ValueError("reference working directory overlaps protected inputs")
    dlls = {
        path: entry
        for path, entry in runner.lock_entries(runner.TOOLCHAIN_LOCK, 191).items()
        if path.parent == runner.MINGW / "bin" and path.suffix.lower() == ".dll"
    }
    runner.verify_inputs(root, dlls)
    key = _purchase_key(original)
    receipt = {
        "profile": "regular",
        "runner": source,
        "build": {"path": str(manifest_path), "bytes": len(raw),
                  "sha256": sha256(raw).hexdigest()},
        "executable": image,
        "reference_executable": expected,
        "matches_reference_executable": True,
        "toolchain_root": str(root),
        "runtime_dlls": list(dlls.values()),
        "purchase_key": key,
        "observer": observer,
        "program": {"bytes": len(original), "sha256": sha256(original).hexdigest()},
    }
    argv = [str(exe), key, observer, "program", original.hex()]
    # The evaluator takes the start as hexadecimal text on its command line.
    size = len(list2cmdline(argv))+1
    if size > COMMAND_LINE:
        raise ValueError(f"start too large for the reference's command line: {size} characters, limit {COMMAND_LINE}")
    yield argv, runner.environment(root, cwd), receipt
