"""Build the private M1 graph-to-form command against the installed OCaml toolchain."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
M1 = HERE.parent
COMPILER = M1.parent
NATIVE_ROOT = Path("C:/LoomBuild/codex")
RUNTIME_PINS = {
    "INTERFACE.md": "e342bdded6715e2592cad51d189e4946fdd7979e9e78ff6bb4ef0fadbd1f8f28",
    "m1_runtime.h": "6f80c10824bed58e88c660dd205a83fe29b84346685f53158cfeef846123fbd9",
}
MODULES = ["sha256", "m1_data", "m1_packet", "m1_graph", "m1_lower_runtime_id",
           "m1_lower_graph", "m1_lower_input", "m1_lower"]
FLAGS = ["-w", "+a-4-40-42-70", "-warn-error", "+a-4-40-42-70"]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sources():
    return {"sha256": COMPILER / "src/sha256.ml",
            **{name: M1 / (name + ".ml") for name in ("m1_data", "m1_packet", "m1_graph")},
            **{name: HERE / (name + ".ml") for name in ("m1_lower_graph", "m1_lower_input", "m1_lower")}}


def runtime_bindings():
    bindings = {}
    for name, expected in RUNTIME_PINS.items():
        path = M1 / "runtime" / name
        observed = digest(path)
        if observed != expected:
            raise ValueError("runtime contract changed: " + name)
        bindings[name] = {"path": "compiler/m1/runtime/" + name, "bytes": path.stat().st_size, "sha256": observed}
    return bindings


def runtime_module(bindings):
    lines = ["open M1_data"]
    for label, name in (("interface_binding", "INTERFACE.md"), ("header_binding", "m1_runtime.h")):
        item = bindings[name]
        lines.append(f'let {label} = Obj ["path", Str "{item["path"]}"; '
                     f'"bytes", nat {item["bytes"]}; "sha256", Str "{item["sha256"]}"]')
    return ("\n".join(lines) + "\n").encode("ascii")


def build(directory, wait):
    directory = directory.resolve()
    if directory == NATIVE_ROOT.resolve() or not directory.is_relative_to(NATIVE_ROOT.resolve()):
        raise ValueError("expected a fresh directory underneath C:/LoomBuild/codex")
    if directory.exists():
        raise ValueError("build directory already exists")
    spec = importlib.util.spec_from_file_location("loom_build_bootstrap", COMPILER / "build.py")
    host = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(host)
    host.HOLDER = "m1-lowerer-" + str(os.getpid()) + "-" + uuid.uuid4().hex[:8]
    source_paths = sources()
    identities = {name: digest(path) for name, path in source_paths.items()}
    runtime = runtime_bindings()
    generated = runtime_module(runtime)
    journal = []
    results = dict(format="M1-lowerer-build-1", start_utc=host.utc(), sources=identities,
                   generated_binding_module_sha256=hashlib.sha256(generated).hexdigest(),
                   runtime=runtime, bootstrap_sha256=digest(COMPILER / "build.py"),
                   builder_sha256=digest(Path(__file__)), ocamlopt_sha256=digest(host.OCAMLOPT),
                   modules=MODULES, jobs=1, jobs_reason="One ocamlopt invocation compiles the dependency-ordered modules and links the command.")
    start = time.monotonic()
    owned = False
    status = 2
    try:
        while True:
            leased = False
            try:
                with host.slots(("build", "run"), journal):
                    leased = True
                    directory.mkdir(parents=True, exist_ok=False)
                    owned = True
                    env = host.private_environment(directory)
                    for name, path in source_paths.items():
                        content = path.read_bytes()
                        if hashlib.sha256(content).hexdigest() != identities[name]:
                            raise ValueError("source changed during staging: " + name)
                        (directory / (name + ".ml")).write_bytes(content)
                    (directory / "m1_lower_runtime_id.ml").write_bytes(generated)
                    version = host.launch([host.OCAMLOPT, "-version"], directory, env, journal)
                    if version["exit_code"]:
                        raise RuntimeError(version["stderr"] or "no OCaml version")
                    results["ocaml_version"] = version["stdout"].strip()
                    build_args = [host.OCAMLOPT, *FLAGS, *[m + ".ml" for m in MODULES], "-o", "m1-lower.exe"]
                    run = host.launch(build_args, directory, env, journal)
                    if run["exit_code"]:
                        raise RuntimeError(run["stderr"] or run["stdout"] or "OCaml build failed")
                    if identities != {name: digest(path) for name, path in source_paths.items()} or runtime_bindings() != runtime:
                        raise ValueError("a source or contract changed during the build")
                    results["executable_sha256"] = digest(directory / "m1-lower.exe")
                status = 0
                break
            except RuntimeError as exc:
                if leased or "BUSY" not in str(exc):
                    raise
                if time.monotonic() - start >= wait:
                    raise RuntimeError("shared slot busy at the wait bound") from exc
                time.sleep(min(3, wait))
    except (OSError, ValueError, RuntimeError) as exc:
        results["error"] = str(exc)
    finally:
        results.update(exit_code=status, end_utc=host.utc(), journal=journal, wall_seconds=time.monotonic() - start)
        samples = [r for r in journal if "physical_available_min" in r]
        if samples:
            for key in ("physical_available_min", "commit_headroom_min"):
                results[key] = min(r[key] for r in samples)
        if owned:
            with (directory / "M1-LOWER-BUILD.json").open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(results, stream, indent=2)
                stream.write("\n")
    if status:
        print(results.get("error", "lowerer build failed"), file=sys.stderr)
    else:
        print("Built", directory / "m1-lower.exe")
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--wait-seconds", type=int, default=0)
    args = parser.parse_args()
    if args.wait_seconds < 0:
        parser.error("wait duration must be nonnegative")
    sys.exit(build(args.directory, args.wait_seconds))
