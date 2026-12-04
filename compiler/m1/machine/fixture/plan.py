"""Write the reviewer-pinnable plan for this fixture; inspect it before passing its digest."""
import argparse
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from image import blob, digest, read_json
from machine import write_record


def identity(path):
    path = Path(path).resolve(strict=True)
    data = blob(path)
    return {"path": str(path), "sha256": digest(data), "bytes": len(data)}


def fixture_plan(build_record, dumpbin):
    report = read_json(blob(build_record))
    system = Path(os.environ["SystemRoot"])
    names = ["CloseHandle", "ExitProcess", "GetEnvironmentVariableA", "GetStdHandle", "InitializeSRWLock", "ReadFile", "WriteFile"]
    libs = ["ntdll.dll", "kernel32.dll", "kernelbase.dll", "apphelp.dll"]
    flags = ["-std=c11", "-O1", "-fno-inline", "-fno-ipa-cp", "-fno-ipa-sra", "-fno-optimize-sibling-calls",
           "-fno-asynchronous-unwind-tables", "-fno-unwind-tables", "-fno-stack-protector", "-fno-lto", "-fno-ident"]
    return {"format": "m1-machine-plan-1", "profile": "m1-small-c-control-v2",
            "build": identity(build_record), "image": report["outputs"]["control.exe"], "map": "control.map",
            "entry": "m1_fixture_entry", "c_flags": flags,
            "link_argv": ["-nostdlib", "subject.o", "gate.o", "-Wl,--entry,m1_fixture_entry",
                         "-Wl,--subsystem,console,--export-all-symbols,--dynamicbase,--no-insert-timestamp",
                         "-Wl,-Map,control.map,-t", "-lkernel32", "-o", "control.exe"],
            "objects": {"subject.o": {"role": "owned", "source": "subject", "assembly": "subject.s",
                                    "symbols": {"m1_add": "code", "m1_program": "code", "m1_anchor": "data", "m1_word": "data"}},
                       "gate.o": {"role": "trusted startup", "source": "gate", "assembly": "gate.s",
                                 "symbols": {"m1_fixture_entry": "code"}}},
            "imports": [["kernel32.dll", name] for name in names],
            "system_modules": {name: identity(system/"System32"/name) for name in libs},
            "optional_system_modules": ["apphelp.dll"],
            "decoder_tools": [identity(dumpbin), identity(dumpbin.with_name("link.exe"))],
            "decoder_environment": {"SystemRoot": str(system), "WINDIR": str(system),
                                   "PATH": str(dumpbin.parent)+os.pathsep+str(system/"System32")},
            "subject_environment": {"SystemRoot": str(system), "WINDIR": str(system)},
            "input_transport": "fixture-ascii-digit-0-4", "ready_protocol": "inherited-pipe-R-then-block-on-stdin"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("build_json", type=Path)
    p.add_argument("dumpbin", type=Path)
    p.add_argument("new_plan", type=Path)
    a = p.parse_args()
    write_record(a.new_plan, fixture_plan(a.build_json, a.dumpbin.resolve(strict=True)))
    print(digest(blob(a.new_plan)))
