"""Build the independent M1 form checker in a fresh native scratch directory."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path
import sys
import uuid

HERE = Path(__file__).resolve().parent
COMPILER = HERE.parent.parent
ROOT = Path("C:/LoomBuild/codex")
RUNTIME_R1 = {
    "INTERFACE.md": "e342bdded6715e2592cad51d189e4946fdd7979e9e78ff6bb4ef0fadbd1f8f28",
    "m1_admission.c": "c9d04fb07d0741b0576309d66ebf4a4e87146b3c6913d6293d86d82389caea6a",
    "m1_dev.c": "1373bfa85b2ffbdf1bccd681c33ee5111ac3329202318d82ec5329c871e20d30",
    "m1_dev.h": "bbd2adc9d47c1cbfca78957aa9f3418aab64f6d672919690bc4c5e4303e84698",
    "m1_internal.h": "1239a433ec09a72e68fbed906d0b6c3c2901a8ad91eef23e79e7ac1e224263d7",
    "m1_nat.c": "2a64b4f11cbc56ff9fabb47fed24ce8cc555f0694d8bc5024b45722b57f0bb8d",
    "m1_nat.h": "1beba064b08c6fadd4e34e9cb6fdd3cfa236959f5f5f649c044e93582b4e405d",
    "m1_records.c": "b1f31ec41962ece84a62922f1739eb30fda1b20aac495c3ac9fe78fdc3324848",
    "m1_runtime.c": "1e79e75ceafacc8b974030ed12b504e9c4e8d48272db58b82c5990433ee0fb45",
    "m1_runtime.h": "6f80c10824bed58e88c660dd205a83fe29b84346685f53158cfeef846123fbd9"
}
RUNTIME_PATCH = "cd2d5315fea97ab619dd165ba8edcd089da76123f10eed9bf6cd4b1566e50215"
SOURCES = [COMPILER / "src/sha256.ml", HERE.parent / "m1_data.ml",
           HERE.parent / "m1_packet.ml", HERE / "m1_form.ml",
           HERE / "m1_correspondence.ml", HERE / "m1_lowering_declarations.ml", HERE / "m1_check.ml"]


def bootstrap():
    spec = importlib.util.spec_from_file_location("m1_checker_bootstrap", COMPILER / "build.py")
    core = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core)
    core.HOLDER = f"codex-z-m1-check-{os.getpid()}-{uuid.uuid4().hex[:8]}"
    return core


def runtime_binding(directory, digest):
    actual = {name: digest(directory / name) for name in RUNTIME_R1}
    if actual != RUNTIME_R1:
        raise ValueError("piece 4 R1 runtime source or interface differs")
    return actual


def runtime_module(header):
    """Compile the signatures from the same header bytes as the checked R1 digest."""
    if hashlib.sha256(header).hexdigest() != RUNTIME_R1["m1_runtime.h"]:
        raise ValueError("runtime header differs during signature extraction")
    pattern = rb"(?m)^([A-Za-z_][^\n;{}(]*?\b(m1_[a-z_]+)\([^;{}]*?\);)"
    rows = re.findall(pattern, header)
    if len(rows) != 13 or len({name for _,name in rows}) != len(rows):
        raise ValueError("incomplete or duplicate R1 prototype")
    entries = []
    for signature, name in rows:
        text = signature.decode("ascii")
        entries.append("  (" + ", ".join(map(json.dumps, (
            name.decode("ascii"), text, hashlib.sha256(signature).hexdigest()))) + ");")
    return (f'let patch = "{RUNTIME_PATCH}"\n'
            f'let header_digest = "{RUNTIME_R1["m1_runtime.h"]}"\n'
            + "let signatures = [\n" + "\n".join(entries) + "\n]\n")


def build(target):
    target = target.resolve()
    if ROOT.resolve() not in target.parents:
        raise ValueError("choose a fresh directory below C:/LoomBuild/codex")
    core = bootstrap()
    journal = []
    target.mkdir(parents=True, exist_ok=False)
    code = 2
    report = {"jobs": 1, "reason": "One compiler driver builds a dependent module sequence.",
              "start_utc": None, "bootstrap": None, "ocamlopt": None,
              "sources": {}, "journal": journal}

    def publish():
        report.update(exit_code=code, end_utc=core.utc())
        # Close the complete record before exposing it under the exclusive name.
        pending = target / "build.json.pending"
        out = pending.open("x", encoding="utf-8", newline="\n")
        try:
            with out:
                json.dump(report, out, indent=2)
                out.write("\n")
            # Windows rename is exclusive. Never replace an earlier receipt.
            if os.name == "nt":
                pending.rename(target / "build.json")
                pending = None
            else:
                os.link(pending, target / "build.json")
        finally:
            if pending is not None:
                try:
                    pending.unlink()
                except OSError:
                    pass

    try:
        report["start_utc"] = core.utc()
        report["bootstrap"] = core.sha(COMPILER / "build.py")
        report["ocamlopt"] = core.sha(core.OCAMLOPT)
        with core.slots(("build",), journal):
            env = core.private_environment(target)
            for path in SOURCES:
                copy = target / path.name
                copy.write_bytes(path.read_bytes())
                report["sources"][path.name] = core.sha(copy)
            report["runtime_sources"] = runtime_binding(HERE.parent / "runtime", core.sha)
            report["runtime_patch"] = RUNTIME_PATCH
            (target / "m1_runtime_binding.ml").write_text(
                runtime_module((HERE.parent / "runtime/m1_runtime.h").read_bytes()), encoding="utf-8", newline="\n")
            flags = "+a-4-40-42-70"
            argv = [core.OCAMLOPT, "-w", flags, "-warn-error", flags,
                    "m1_runtime_binding.ml", *[path.name for path in SOURCES], "-o", "m1-check.exe"]
            run = core.launch(argv, target, env, journal)
            if run["exit_code"]:
                print(run["stderr"], file=sys.stderr)
            else:
                report["executable"] = core.sha(target / "m1-check.exe")
    except BaseException as error:
        try:
            report["error"] = type(error).__name__ + ": " + str(error)
            if error.__context__ is not None:
                report["context"] = type(error.__context__).__name__ + ": " + str(error.__context__)
            publish()
        except BaseException as receipt_error:
            error.add_note(f"Could not publish build.json: {receipt_error!r}")
        raise
    code = run["exit_code"]
    publish()
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    sys.exit(build(parser.parse_args().directory))
