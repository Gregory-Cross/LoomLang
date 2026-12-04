"""Replay the actual helper and file receipts for the two-unit C fixture."""
import hashlib
import os
from pathlib import Path
import re
import shlex

from image import frontier, MAX_FILE, GateError, agree, agree_record, agree_file_identity, agree_items, agree_names, bound, checked_file, difference_path, require

FORMAT = "m1-fixture-build-2"
LIMIT = 8_000_000
TARGET = "x86_64-w64-mingw32"
UNITS = ("subject", "gate")
ARCHIVE = "kernel32 import archive"
FLAGS = ["-std=c11", "-O1", "-fno-inline", "-fno-ipa-cp", "-fno-ipa-sra",
         "-fno-optimize-sibling-calls", "-fno-asynchronous-unwind-tables",
         "-fno-unwind-tables", "-fno-stack-protector", "-fno-lto", "-fno-ident"]
LINK_OPTIONS = ["--entry", "m1_fixture_entry", "--subsystem", "console",
                "--export-all-symbols", "--dynamicbase", "--no-insert-timestamp",
                "-Map", "control.map", "-t"]
DRIVER_LINK = ["-nostdlib", "subject.o", "gate.o", "-Wl,--entry,m1_fixture_entry",
               "-Wl,--subsystem,console,--export-all-symbols,--dynamicbase,--no-insert-timestamp",
               "-Wl,-Map,control.map,-t", "-lkernel32", "-o", "control.exe"]


def identity(path):
    path = Path(path).resolve(strict=True)
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        bound(size, MAX_FILE, "provenance file bytes")
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"path": str(path), "bytes": size, "sha256": digest}


def same_path(a, b):
    return os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def discovered_path(stdout, driver):
    found = Path(stdout.strip())
    if not found.is_absolute():
        found = Path(driver).parent/found
    if not found.is_file():
        found = found.with_suffix(".exe")
    return found


def recipe_args(source, stem, probe):
    assembly = stem + ".s"
    if probe:
        return ["-###", *FLAGS, "-M", "-MF", stem + ".before.d", "-MT", assembly,
                Path(source).as_posix()]
    return ["-###", *FLAGS, "-S", "-MD", "-MF", stem + ".d", "-MT", assembly,
            Path(source).as_posix(), "-o", assembly]


def cc1_recipe(stderr, compiler, cwd, source, stem, probe):
    context = {"object": stem + ".o", "probe": probe}
    result = None
    # Match nonempty lines using str.splitlines' Unicode boundary set. Read the
    # first selected recipe before counting another one.
    for match in re.finditer(r"[^\n\r\v\f\x1c-\x1e\x85\u2028\u2029]+", stderr):
        line = match[0]
        if not line[:1].isspace() or not line.strip():
            continue
        if result is not None:
            agree(2, 1, "one GCC discovery recipe", **context)
        result = discovery_recipe_args(line.strip(), compiler, cwd, source, stem, probe, context)
    if result is None:
        agree(0, 1, "one GCC discovery recipe", **context)
    return result


def discovery_recipe_args(line, compiler, cwd, source, stem, probe, context):
    tokens = shlex.shlex(line, posix=True)
    tokens.whitespace_split = True
    tokens.commenters = ""
    outputs = {"-MF": stem + (".before.d" if probe else ".d"), "-MT": stem + ".s"}
    if not probe:
        outputs["-o"] = stem + ".s"
    seen = set()
    pending = None
    args = []
    while True:
        try:
            token = tokens.get_token()
        except ValueError as exc:
            raise GateError("INCOMPLETE", "GCC discovery quoting", **context) from exc
        if token is None:
            break
        if not args:
            require(Path(token).is_absolute() and same_path(Path(cwd)/token, compiler),
                    "GCC discovery helper path", **context)
        require(not token.startswith("@"), "GCC discovery response file", **context)
        if pending is not None:
            require(token == outputs[pending], "GCC discovery output arguments", **context)
            pending = None
        elif token in outputs:
            require(token not in seen, "GCC discovery output arguments", **context)
            seen.add(token)
            pending = token
        args.append(token)
    require(args, "GCC discovery helper path", **context)
    require(all(flag in args for flag in FLAGS), "GCC discovery language flags", **context)
    require(Path(source).as_posix() in args, "GCC discovery source", **context)
    require(pending is None and seen == outputs.keys(), "GCC discovery output arguments", **context)
    require(all(key in args for key in (["-E", "-M"] if probe else ["-MD"])),
            "GCC discovery dependency mode", **context)
    return [compiler, *args[1:]]


def iter_dependency_paths(raw, cwd, stem):
    """Yield unique paths from one GCC Make dependency rule in first-use order."""
    obj = stem + ".o"
    bound(len(raw), LIMIT, "fixture depfile bytes")
    line = re.sub(r"\\\r?\n", " ", raw.decode("utf-8", "surrogateescape")).rstrip("\r\n")
    target, sep, body = line.partition(":")
    require(sep == ":",
            "one GCC dependency rule", object=obj)
    agree(target, stem + ".s", "GCC dependency target", object=obj)
    def tokens():
        field = []
        at = 0
        while at < len(body):
            char = body[at]
            nxt = body[at+1:at+2]
            if char in " \t":
                if field:
                    yield "".join(field)
                    field.clear()
            elif (char == "\\" and nxt in (" ", "\t", "#", "\\")) or (char == "$" and nxt == "$"):
                field.append(nxt)
                at += 1
            else:
                require(char not in "#$\x00\r\n" and not 0xdc80 <= ord(char) <= 0xdcff, "unsupported GCC dependency path", object=obj)
                field.append(char)
            at += 1
        if field:
            yield "".join(field)
    # GCC may report distinct names for one file. Keep those occurrences in the
    # bound raw depfile and take one identity per resolved path in first-use order.
    seen = set()
    for name in frontier(tokens(), 200_000, "fixture dependency paths"):
        path = str((Path(cwd)/name).resolve())
        key = os.path.normcase(path)
        if key in seen:
            continue
        seen.add(key)
        yield path
    require(seen, "empty GCC dependencies", object=obj)


def dependency_paths(raw, cwd, stem, *, expected=None, check="dependency paths", on_path=None, **where):
    """Read one GCC Make dependency rule, including spaces and drive prefixes."""
    paths = []
    for index, path in enumerate(iter_dependency_paths(raw, cwd, stem)):
        paths.append(path)
        if expected is not None and (index >= len(expected) or path != expected[index]):
            agree(paths, expected, check, **where)
        if on_path is not None:
            on_path(index, path)
    if expected is not None:
        agree(paths, expected, check, **where)
    return paths


def assembly_argv(tool, stem):
    return [tool, "--64", "-o", stem + ".o", stem + ".s"]


def link_argv(tool, archive):
    return [tool, "-m", "i386pep", *LINK_OPTIONS, "-o", "control.exe",
            *(stem + ".o" for stem in UNITS), Path(archive).as_posix()]


def schedule(commands, on_row=None):
    """Validate occurrence uniqueness and dependency edges independently of argv."""
    expected = {"link", *(f"{stage}:{stem}.o" for stem in UNITS for stage in ("compile", "assemble"))}
    seen = {}
    for index, row in enumerate(frontier(commands, 200_000, "build command count")):
        stage, obj = row["stage"], row["object"]
        key = "link" if stage == "link" and obj is None else f"{stage}:{obj}"
        require(key in expected, "unrecognized build command", command=index, step=key)
        require(key not in seen, "duplicate build command", command=index, step=key)
        if stage == "assemble":
            require(f"compile:{obj}" in seen, "build assembly producer unavailable", command=index, object=obj)
        if stage == "link":
            missing = sorted(expected - set(seen) - {key})
            require(not missing, "build link dependencies unavailable", command=index, missing=missing)
        if on_row is not None:
            on_row(index, row)
        if stage == "link":
            require(index == len(commands)-1, "build link is not terminal", command=index, step=key)
        seen[key] = index, row
    agree(sorted(seen), sorted(expected), "build command coverage", missing=sorted(expected - set(seen)))
    return seen


def agree_bindings(observed, bindings, check, **where):
    """Compare required names in order, then stop at the first surplus name."""
    if not isinstance(observed, dict):
        agree_record(observed, {}, check, **where)
    expected = {}
    prefix = {}
    for name, item in bindings:
        expected[name] = item
        if name in observed:
            prefix[name] = observed[name]
        if name not in prefix or difference_path(prefix[name], item) is not None:
            agree_record(prefix, expected, check, **where)
    for name in observed:
        if name not in expected:
            prefix[name] = observed[name]
            agree_record(prefix, expected, check, **where)
    return expected


def validate_build(plan, report):
    """Return the observed helper argv chains and terminal link receipt."""
    agree(report["format"], FORMAT, "actual-use fixture build format")
    agree_items(plan["c_flags"], FLAGS, "fixture reviewed language flags")
    agree_items(plan["link_argv"], DRIVER_LINK, "fixture reviewed link recipe")
    agree_names(plan["objects"], (stem + ".o" for stem in UNITS), "fixture reviewed object set")
    agree(plan["map"], "control.map", "fixture reviewed link map")
    agree(plan["entry"], "m1_fixture_entry", "fixture reviewed link entry")
    cwd = Path(report["cwd"])
    require(cwd.is_absolute(), "fixture absolute build directory")
    tools = report["tools"]
    driver = report["tool"]
    env = report["environment"]
    outputs = report["outputs"]
    identities = {}
    file_indices = {}

    def verify(item, **where):
        if not isinstance(item, dict):
            agree_record(item, {}, "provenance file identity", **where)
        path = item["path"]
        require(Path(path).is_absolute(), "absolute provenance file path", path=path, **where)
        if path not in identities:
            try:
                identities[path] = identity(path)
                stat = Path(path).stat()
                file_indices[path] = {"device": stat.st_dev, "file_index": stat.st_ino, "bytes": stat.st_size}
            except OSError as exc:
                raise GateError("INCOMPLETE", "provenance file unavailable", path=path, **where) from exc
        got = identities[path]
        agree_record(item, got, "provenance file identity", path=path, **where)

    def check_receipt(row, wanted, executable, **where):
        agree(row["exit"], 0, "provenance helper exit", **where)
        agree(row["cwd"], str(cwd), "provenance helper cwd", **where)
        if not isinstance(env, dict):
            agree_record(env, {}, "fixture build environment")
        agree_bindings(row["environment"], env.items(), "provenance helper environment", **where)
        agree_record(row["observed_image"], executable, "provenance helper image", **where)
        require(Path(row["observed_path"]).is_absolute() and same_path(row["observed_path"], executable["path"]),
                "provenance observed process image path", field="observed_path", **where)
        process = row["process"]
        require(all(type(process[k]) is int and process[k] > 0 for k in ("pid", "creation_filetime")),
                "provenance helper process identity", **where)
        agree_items(row["response_files"], [], "provenance response file inventory", **where)
        argv = row["argv"]
        if not isinstance(argv, list):
            agree_items(argv, wanted, "provenance launched argv", **where)
        for i, arg in enumerate(argv):
            if isinstance(arg, str):
                require(not arg.startswith("@"), "provenance unexpanded argv",
                        field="argv", difference_path=[i], **where)
            if i >= len(wanted) or type(arg) is not str or arg != wanted[i]:
                agree_record(argv[:i+1], wanted[:i+1], "provenance launched argv", **where)
        agree_record(argv, wanted[:len(argv)+1], "provenance launched argv", **where)
        agree_items(row["expanded_argv"], wanted, "provenance expanded argv", **where)
        verify(executable, **where)
        agree_file_identity(row["observed_file"], file_indices[executable["path"]], "provenance observed process file identity", **where)

    def output(name, **where):
        item = outputs[name]
        require(same_path(item["path"], cwd/name), "provenance output path", output=name, **where)
        verify(item, output=name, **where)
        return item

    def output_bindings(row, names, check, verification, **where):
        bindings = ((name, output(name, **verification)) for name in names)
        return agree_bindings(row["outputs"], bindings, check, **where)

    def held_binding(row, path, index):
        recorded = row.get("held_input_files")
        expected = {path: file_indices[path]}
        if not isinstance(recorded, dict):
            agree_record(recorded, expected, "provenance held input files", command=index, object=row["object"])
        if path not in recorded or difference_path(recorded[path], expected[path]) is not None:
            observed = {path: recorded[path]} if path in recorded else {}
            agree_record(observed, expected, "provenance held input files", command=index, object=row["object"])

    queries = report["driver_queries"]
    check_receipt(queries["version"], [driver["path"], "--version"], driver, query="version")
    require(queries["version"]["stdout"].strip(), "fixture GCC version")
    target = queries["target"]
    check_receipt(target, [driver["path"], "-dumpmachine"], driver, query="target")
    agree(target["stdout"].strip(), TARGET, "fixture GCC target")
    for name in ("cc1", "as", "ld"):
        query = queries[name]
        check_receipt(query, [driver["path"], "-print-prog-name=" + name], driver, query=name)
        require(same_path(discovered_path(query["stdout"], driver["path"]), tools[name]["path"]),
                "fixture queried helper path", query=name)
    for name in ("as", "ld"):
        version = report["helper_versions"][name]
        check_receipt(version, [tools[name]["path"], "--version"], tools[name], version=name)
        require(version["stdout"].strip(), "fixture helper version", version=name)
    def check_compile(index, compile_row, stem, obj):
        assembly = stem + ".s"
        agree(plan["objects"][obj]["source"], stem, "fixture source edge", object=obj)
        agree(plan["objects"][obj]["assembly"], assembly, "fixture assembly edge", object=obj)
        before_name, actual_name = stem + ".before.d", stem + ".d"
        source = report["inputs"][stem]
        verify(source, object=obj, input="source")
        compiler = tools["cc1"]
        recipes = {}
        for mode in ("probe", "compile"):
            probe = mode == "probe"
            discovery = report["discoveries"][stem][mode]
            check_receipt(discovery, [driver["path"], *recipe_args(source["path"], stem, probe)],
                          driver, discovery=mode, object=obj)
            recipes[mode] = cc1_recipe(discovery["stderr"], compiler["path"], cwd, source["path"], stem, probe)
        before = report["dependency_probes"][stem]
        check_receipt(before, recipes["probe"], compiler, probe=stem)
        check_receipt(compile_row, recipes["compile"], compiler, command=index, object=obj)
        def dependencies(before_file, actual_file):
            bindings = before["dependency_bindings"]
            inputs = compile_row["inputs"]
            where = {"command": index, "object": obj}
            probe_check = "provenance pre-use dependency identities"
            depfile_check = "provenance used versus pre-use dependencies"
            used_check = "provenance dependency paths"

            def depfile(item):
                yield from iter_dependency_paths(checked_file(item), cwd, stem)

            # Finish the checks for this dependency before reading another row from
            # either report or depfile. Every preceding path and identity agrees.
            paths = []
            used_paths = depfile(actual_file)
            for position, path in enumerate(depfile(before_file)):
                if position == len(bindings):
                    agree([*paths, path], paths, probe_check, **where)
                binding = bindings[position]
                if binding["path"] != path:
                    agree([*paths, path], [*paths, binding["path"]], probe_check, **where)

                used_path = next(used_paths, None)
                if used_path != path:
                    observed = paths if used_path is None else [*paths, used_path]
                    agree(observed, [*paths, path], depfile_check, **where)
                if position == 0:
                    agree(path, source["path"], "provenance dependency source", **where)
                if position == len(inputs):
                    agree(paths, [*paths, path], used_check, **where)
                item = inputs[position]
                if item["path"] != path:
                    agree([*paths, item["path"]], [*paths, path], used_check, **where)
                verify(item, **where, input="dependency", input_index=position)
                if difference_path(binding, item) is not None:
                    prefix = inputs[:position]
                    agree_record([*prefix, binding], [*prefix, item], probe_check, **where)
                held_binding(compile_row, path, index)
                paths.append(path)

            if len(bindings) > len(paths):
                agree(paths, [*paths, bindings[len(paths)]["path"]], probe_check, **where)
            extra_used = next(used_paths, None)
            if extra_used is not None:
                agree([*paths, extra_used], paths, depfile_check, **where)
            if stem == "gate":
                headers = {Path(path).name.lower() for path in paths[1:]}
                require({"windows.h", "stdint.h"} <= headers, "fixture gate required headers", command=index, object=obj)
            if len(inputs) > len(paths):
                agree([*paths, inputs[len(paths)]["path"]], paths, used_check, **where)

        before_file = output_bindings(before, (before_name,), "provenance probe outputs",
                                      {"object":obj}, object=obj)[before_name]
        compile_outputs = output_bindings(compile_row, (assembly, actual_name), "provenance compile outputs",
                                          {"object":obj}, command=index, object=obj)
        actual_file = compile_outputs[actual_name]
        dependencies(before_file, actual_file)

    def check_assemble(index, assembler, stem, obj):
        retained_assembly = output(stem + ".s", object=obj)
        as_tool = tools["as"]
        check_receipt(assembler, assembly_argv(as_tool["path"], stem), as_tool, command=index, object=obj)
        agree_items(assembler["inputs"], [retained_assembly], "provenance assembler inputs", command=index, object=obj)
        output_bindings(assembler, (obj,), "provenance assembler outputs", {"object": obj}, command=index, object=obj)

    def check_link(index, link):
        query = queries[ARCHIVE]
        check_receipt(query, [driver["path"], "-print-file-name=libkernel32.a"], driver, query=ARCHIVE)
        archive = tools[ARCHIVE]
        require(Path(query["stdout"].strip()).is_absolute() and same_path(query["stdout"].strip(), archive["path"]),
                "fixture queried archive path", query=ARCHIVE)
        verify(archive, command=index, input=ARCHIVE)
        check_receipt(link, link_argv(tools["ld"]["path"], archive["path"]), tools["ld"], command=index, object=None)
        agree_items(link["inputs"], [*(outputs[stem + ".o"] for stem in UNITS), archive], "provenance linker inputs", command=index)
        input_paths = [item["path"] for item in link["inputs"]]
        traced = []
        for position, name in enumerate(link["stdout"].splitlines()):
            path = str((cwd/name).resolve())
            traced.append(path)
            if position >= len(input_paths) or path != input_paths[position]:
                agree(traced, input_paths[:position+1], "link trace vs map")
        agree(traced, input_paths[:len(traced)+1], "link trace vs map")
        names = ("control.map", "control.exe")
        output_bindings(link, names, "provenance linker outputs", {"command":index}, command=index)

    def check_row(index, row):
        stage, obj = row["stage"], row["object"]
        if stage == "compile":
            check_compile(index, row, obj[:-2], obj)
        elif stage == "assemble":
            check_assemble(index, row, obj[:-2], obj)
        else:
            check_link(index, row)
        expected_files = {item["path"]: file_indices[item["path"]] for item in row["inputs"]}
        agree_bindings(row.get("held_input_files"), expected_files.items(), "provenance held input files",
                       command=index, object=row["object"])

    stages = schedule(report["commands"], check_row)
    chains = {}
    for stem in UNITS:
        obj = stem + ".o"
        chains[obj] = [stages[f"{stage}:{obj}"][1]["argv"] for stage in ("compile", "assemble")]
    return chains, stages["link"][1]
