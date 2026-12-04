"""Build the private M1 graph entry and offer-preparation commands on the installed OCaml host."""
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
COMPILER = HERE.parent
NATIVE_ROOT = Path("C:/LoomBuild/codex")
FLAGS = ["-w", "+a-4-40-42-70", "-warn-error", "+a-4-40-42-70"]
COMMON = ["sha256", "m1_data", "m1_packet"]
GRAPH = ["m1_graph", "m1_manifest", "m1_entry"]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def build(directory, include_controls):
    directory = directory.resolve()
    if directory == NATIVE_ROOT.resolve() or not directory.is_relative_to(NATIVE_ROOT.resolve()):
        raise ValueError("choose a fresh native build directory below C:/LoomBuild/codex")
    spec = importlib.util.spec_from_file_location("loom_compiler_bootstrap", COMPILER / "build.py")
    core = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core)
    core.HOLDER = "loom-m1-" + str(os.getpid()) + "-" + uuid.uuid4().hex[:8]
    targets = {"m1-compile": [*COMMON, *GRAPH, "m1_compile"], "m1-run": [*COMMON, "m1_run"]}
    if include_controls:
        targets["m1-piece1-control"] = [*COMMON, *GRAPH, "m1_control"]
    modules = list(dict.fromkeys(m for group in targets.values() for m in group))
    sources = {name: COMPILER / "src/sha256.ml" if name == "sha256" else HERE / (name + ".ml")
               for name in modules}
    input_hashes = {name: digest(path) for name, path in sources.items()}
    journal = []
    owned = False
    code = 2
    result = {"format": "M1-tools-build-1", "start_utc": core.utc(), "sources": input_hashes,
              "bootstrap_sha256": digest(COMPILER / "build.py"), "builder_sha256": digest(Path(__file__)),
              "link_order": targets, "ocamlopt_sha256": digest(core.OCAMLOPT), "jobs": 1,
              "jobs_reason": "Serial ordered OCaml modules and image links in the one native slot."}
    start = time.perf_counter()
    try:
        with core.slots(("build", "run"), journal):
            directory.mkdir(parents=True, exist_ok=False)
            owned = True
            env = core.private_environment(directory)

            def command(argv):
                run = core.launch([core.OCAMLOPT, *argv], directory, env, journal)
                if run["exit_code"]:
                    raise RuntimeError(run["stderr"] or run["stdout"] or "OCaml command failed")
                return run["stdout"]

            result["ocaml_version"] = command(["-version"]).strip()
            for name, path in sources.items():
                b = path.read_bytes()
                if hashlib.sha256(b).hexdigest() != input_hashes[name]:
                    raise RuntimeError("source changed before compilation: " + name)
                (directory / (name + ".ml")).write_bytes(b)
            command([*FLAGS, "-c", *[name + ".ml" for name in modules]])
            for program, objects in targets.items():
                command([*[name + ".cmx" for name in objects], "-o", program + ".exe"])
            if {name: digest(path) for name, path in sources.items()} != input_hashes:
                raise RuntimeError("source changed during build")
            result["executables"] = {k: digest(directory / (k + ".exe")) for k in targets}
        code = 0
    except (OSError, RuntimeError, ValueError) as error:
        result["error"] = str(error)
    finally:
        result.update(exit_code=code, end_utc=core.utc(), wall_seconds=time.perf_counter()-start, journal=journal)
        steps = [item for item in journal if "physical_available_min" in item]
        if steps:
            result.update(physical_available_min=min(v["physical_available_min"] for v in steps),
                          commit_headroom_min=min(v["commit_headroom_min"] for v in steps))
        if owned:
            with (directory / "M1-TOOLS.json").open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(result, stream, indent=2)
                stream.write("\n")
    if code:
        print(result.get("error", "build failed"), file=sys.stderr)
    else:
        print("Built " + ", ".join(k + ".exe" for k in targets))
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--controls", action="store_true", help="also build the separate development control command")
    args = parser.parse_args()
    sys.exit(build(args.directory, args.controls))
