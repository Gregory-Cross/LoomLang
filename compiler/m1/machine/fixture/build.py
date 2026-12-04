"""Build just the small PE32+ control, using an approved absolute toolchain."""
import argparse
from contextlib import ExitStack
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from image import agree, blob, bound, require
from launcher import locked_image
from mapped import file_id, proc_path, process_identity, win
from provenance import (ARCHIVE, FORMAT, LIMIT, TARGET, UNITS, assembly_argv, cc1_recipe,
                        dependency_paths, discovered_path, identity, link_argv, recipe_args, same_path)


def invoke(executable, argv, cwd, env):
    """Start and identify the very executable that receives this argv."""
    agree(argv[0], executable["path"], "build helper selection")
    require(not any(arg.startswith("@") for arg in argv), "direct helper response argument")
    with locked_image(executable) as (_, pinned_file):
        with subprocess.Popen(argv, executable=executable["path"], cwd=cwd, env=env,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
            try:
                size = W.DWORD(32768)
                image = C.create_unicode_buffer(size.value)
                win(proc_path(int(child._handle), 0, image, C.byref(size)), "build QueryFullProcessImageNameW")
                require(same_path(image.value, executable["path"]), "observed build helper path", path=image.value)
                agree(file_id(image.value), pinned_file, "observed build helper file", path=image.value)
                process = process_identity(child)
                out, err = child.communicate(timeout=30)
            except BaseException:
                child.kill()
                child.communicate()
                raise
        agree(file_id(image.value), pinned_file, "build helper file after exit", path=image.value)
    bound(max(len(out), len(err)), LIMIT, "compiler stream")
    return {"argv": argv, "expanded_argv": list(argv), "response_files": [], "cwd": str(cwd),
            "environment": env, "observed_path": image.value, "observed_image": executable,
            "observed_file": pinned_file, "process": process, "exit": child.returncode,
            "stdout": out.decode("utf-8", "replace"), "stderr": err.decode("utf-8", "replace")}


def build(dest, gcc):
    dest = dest.resolve()
    dest.mkdir(exist_ok=False, parents=True)
    gcc = gcc.resolve(strict=True)
    source = Path(__file__).resolve().parent
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}
    env.update(PATH=str(gcc.parent) + os.pathsep + str(Path(os.environ["SystemRoot"]) / "System32"),
               TEMP=str(dest), TMP=str(dest), LC_ALL="C")
    report = {"format": FORMAT, "cwd": str(dest), "tool": identity(gcc), "environment": env,
              "tools": {}, "driver_queries": {}, "helper_versions": {}, "discoveries": {},
              "dependency_probes": {}, "commands": [], "inputs": {}, "outputs": {}}

    def direct(tool, argv):
        row = invoke(tool, argv, dest, env)
        agree(row["exit"], 0, "fixture helper execution", argv=argv, stderr=row["stderr"])
        return row

    def driver(args):
        return direct(report["tool"], [str(gcc), *args])

    def save_outputs(row, *names):
        row["outputs"] = {name: identity(dest/name) for name in names}
        report["outputs"].update(row["outputs"])

    def check_unchanged(items):
        for item in items:
            agree(identity(item["path"]), item, "build dependency changed during use", path=item["path"])

    def production(stage, obj, tool, argv, inputs, *names):
        with ExitStack() as locks:
            held = {}
            for item in inputs:
                _, handle_identity = locks.enter_context(locked_image(item))
                held[item["path"]] = handle_identity
            row = direct(tool, argv)
            row.update(stage=stage, object=obj, inputs=inputs, held_input_files=held)
            report["commands"].append(row)
            check_unchanged(inputs)
        save_outputs(row, *names)
        return row

    try:
        queries = report["driver_queries"]
        queries["version"] = driver(["--version"])
        queries["target"] = driver(["-dumpmachine"])
        agree(queries["target"]["stdout"].strip(), TARGET, "fixture GCC target")
        tools = report["tools"]
        for tool in ("cc1", "as", "ld"):
            queries[tool] = driver(["-print-prog-name=" + tool])
            tools[tool] = identity(discovered_path(queries[tool]["stdout"], gcc))
        queries[ARCHIVE] = driver(["-print-file-name=libkernel32.a"])
        archive_path = Path(queries[ARCHIVE]["stdout"].strip())
        require(archive_path.is_absolute(), "absolute GCC import archive")
        archive = tools[ARCHIVE] = identity(archive_path)
        for name in ("as", "ld"):
            report["helper_versions"][name] = direct(tools[name], [tools[name]["path"], "--version"])
        for stem in UNITS:
            src = report["inputs"][stem] = identity(source/(stem + ".c"))
            obj, asm = stem + ".o", stem + ".s"
            before_name, actual_name = stem + ".before.d", stem + ".d"
            discovery = report["discoveries"][stem] = {}
            compiler = tools["cc1"]
            recipes = {}
            for mode in ("probe", "compile"):
                probe = mode == "probe"
                discovery[mode] = driver(recipe_args(src["path"], stem, probe))
                recipes[mode] = cc1_recipe(discovery[mode]["stderr"], compiler["path"], dest, src["path"], stem, probe)
            dep = report["dependency_probes"][stem] = direct(compiler, recipes["probe"])
            save_outputs(dep, before_name)
            expected_paths = dependency_paths(blob(dest/before_name, LIMIT), dest, stem)
            deps = dep["dependency_bindings"] = [identity(path) for path in expected_paths]
            agree(deps[0], src, "pre-use dependency source", object=obj)
            production("compile", obj, compiler, recipes["compile"], deps, asm, actual_name)
            agree(dependency_paths(blob(dest/actual_name, LIMIT), dest, stem), expected_paths,
                  "provenance used versus pre-use dependencies", object=obj)
        # A real linear extension: compile both units, then assemble each retained file.
        assembler = tools["as"]
        for stem in UNITS:
            obj, asm = stem + ".o", stem + ".s"
            production("assemble", obj, assembler, assembly_argv(assembler["path"], stem),
                       [report["outputs"][asm]], obj)
        linker = tools["ld"]
        link_inputs = [*(report["outputs"][stem + ".o"] for stem in UNITS), archive]
        production("link", None, linker, link_argv(linker["path"], archive["path"]),
                   link_inputs, "control.map", "control.exe")
    finally:
        (dest / "build.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n",
                                         encoding="utf-8", newline="\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--gcc", type=Path, required=True)
    args = cli.parse_args()
    if not args.gcc.is_absolute():
        cli.error("--gcc must be an absolute path")
    build(args.output, args.gcc)
