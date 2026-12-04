"""Check actual integrated GCC build records for the regular M1 tool profile."""
from pathlib import Path

from image import GateError, agree, agree_record, agree_file_identity, agree_items, agree_names, checked_file, difference_path, frontier, natural, read_json, require, text_lines
from production_objects import trace_files
from provenance import iter_dependency_paths
from record_units import PRODUCTION_UNITS, PRODUCTION_PHASES

UNITS = PRODUCTION_UNITS
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]
LINK = ["-v", "-fno-lto", "-fno-use-linker-plugin", *(s+".o" for s in UNITS),
        "-Wl,-debug,-v,-Map,program.map,--cref,-t,-t,--no-insert-timestamp", "-o", "program.exe"]


def check_identity(record, pinned, context):
    if not isinstance(record, dict):
        agree_file_identity(record, {}, "preserved file identity", stage=context)
    stat = Path(pinned["path"]).stat()
    agree_file_identity(record, {"device":stat.st_dev, "file_index":stat.st_ino, "bytes":pinned["bytes"]},
          "preserved file identity", stage=context)


def _environment(observed, expected, check, **where):
    """Compare the fixed environment record, then report its first surplus name."""
    agree_record(observed, expected, check, **where)


def _helper_installation(row):
    # GCC reports its cc1 installation prefix and sysroot as part of its retained
    # recipe. Bind both to the actual compiler installation before comparing argv.
    discovery=checked_file(row["stdout"])
    prefix = None
    for line in text_lines(discovery,"utf-8",200000,"compiler search directories"):
        if line.startswith("install: "):
            if prefix is not None:
                agree(2,1,"GCC installation prefix")
            prefix = line[9:]
    if prefix is None:
        agree(0,1,"GCC installation prefix")
    gcc=Path(row["tool"]["path"])
    root=(gcc.parent/".."/".."/gcc.parent.parent.name).as_posix()
    # Keep the spelling used by GCC (it deliberately includes '..' segments).
    return prefix, root


def helper_recipe(phase, stem, flags, source, commands):
    return _helper_recipe(phase, stem, flags, source, _helper_installation(commands["search-directories"]))


def _helper_recipe(phase, stem, flags, source, installation):
    prefix, root = installation
    core=["-I",flags[-1],"-iprefix",prefix,"-isysroot",root]
    suffix=["-mtune=generic","-march=nocona"]
    lang=["-std=c11","-Wall","-Wextra","-Werror","-fno-inline","-fno-lto","-O0"]
    if phase=="preprocess":
        return ["-E","-quiet","-v",*core,"-MD",stem+".d","-MF",stem+".pre.d","-MT",stem+".s",
                "-D_REENTRANT",source,"-o",stem+".i",*suffix,*lang,"-dD","-dumpbase",stem+".c","-dumpbase-ext",".c"]
    if phase=="macros":
        return ["-E","-quiet",*core,"-D_REENTRANT",source,"-o",stem+".macros",*suffix,*lang,
                "-dM","-dumpbase",stem+".c","-dumpbase-ext",".c"]
    return ["-quiet","-v",*core,"-MD",stem+".d","-MF",stem+".d","-MT",stem+".s","-D_REENTRANT",source,
            "-quiet","-dumpbase",stem+".c","-dumpbase-ext",".c",*suffix,"-O0","-Wall","-Wextra","-Werror",
            "-std=c11","-version","-fno-inline","-fno-lto","-o",stem+".s"]


def _argument(value, stage, helper=False):
    check = "unexpanded helper argument" if helper else "production unexpanded argument"
    require(isinstance(value, str) and not value.startswith("@"), check, stage=stage)


def _arguments(actual, expected, check, stage, helper=False, unit=None):
    details = {"stage": stage} if unit is None else {"unit": unit}
    prefix = []
    for index, value in enumerate(actual):
        _argument(value, stage, helper)
        if index < len(expected):
            token = expected[index]
            prefix.append(token(value) if callable(token) else token)
        if index >= len(expected) or value != prefix[index]:
            agree_record(actual[:index+1], prefix, check, **details)
    if len(actual) < len(expected):
        next_token = expected[len(actual)]
        # A missing operand has a role, but its filename has not been consumed.
        prefix.append({"operand": "source filename"} if callable(next_token) else next_token)
        agree(actual, prefix, check, **details)


def _driver_arguments(argv, args, name):
    if len(argv) > 1:
        _argument(argv[1], name)
    require(argv[1:2] == ["-wrapper"] and len(argv)>2, "production observer wrapper", stage=name)
    _argument(argv[2], name)
    wrapper = argv[2].split(",")
    require(len(wrapper)==3 and wrapper[1]=="-B" and Path(wrapper[0]).is_absolute()
            and Path(wrapper[2]).is_absolute() and Path(wrapper[2]).name=="compiler_helper.py",
            "production helper observer", stage=name)
    require(len(argv)>3, "production observer wrapper", stage=name)
    _arguments(argv[3:], args, "production command arguments", name)


def _link_arguments(argv):
    objects = [stem+".o" for stem in UNITS]
    libraries = ["mingw32","gcc","gcc_eh","mingwex","msvcrt","kernel32","pthread","advapi32","shell32",
                 "user32","kernel32","mingw32","gcc","gcc_eh","mingwex","msvcrt","kernel32"]
    own, archives = [], []
    output_seen = False
    need_output = False
    for arg in argv:
        _argument(arg, "link", helper=True)
        if need_output:
            require(arg == "program.exe", "linker output path")
            need_output = False
        if arg == "-o":
            require(not output_seen, "linker output path")
            output_seen = need_output = True
        if not arg.startswith("-") and arg.endswith(".o") and not Path(arg).is_absolute():
            own.append(arg)
            if len(own) > len(objects) or arg != objects[len(own)-1]:
                agree_items(own, objects, "expanded linker object order")
        if arg.startswith("-l"):
            archives.append(arg[2:])
            if len(archives) > len(libraries) or archives[-1] != libraries[len(archives)-1]:
                agree_items(archives, libraries, "expanded production library order")
    require(output_seen and not need_output, "linker output path")
    agree_items(own, objects, "expanded linker object order")
    agree_items(archives, libraries, "expanded production library order")


def verify_link_command(report,commands,record):
    argv=record["argv"][1:]
    _link_arguments(argv)
    pin=report["tools"]["ld.exe"]
    child = record["linker_child"]
    agree_record(child["identity"],pin,"observed linker identity")
    agree(child["path"],child["identity"]["path"],"observed linker path")
    require(natural(child["pid"]) and child["pid"]>0,"observed linker PID")
    expected=[x for x in argv if x not in ("-debug","-fno-lto")]
    cmds=[]
    for line in text_lines(checked_file(commands["link"]["stderr"]),"utf-8",200000,"production expanded linker command"):
        pieces=line.strip().split()
        if pieces and Path(pieces[0]).name.lower()=="ld.exe":
            require(Path(pieces[0]).resolve()==Path(pin["path"]).resolve(),"expanded linker executable")
            cmds.append(pieces[1:])
            agree_record(cmds,[expected],"observed expanded ld command")
    if not cmds:
        agree_record(cmds,[expected],"observed expanded ld command")
    return expected


def _check_include_search(row, unit, stem):
    actual = text_lines(checked_file(row["stderr"]),"utf-8",200000,"compiler include search")
    recorded = text_lines(unit["include_search_order"].encode("utf-8"),"utf-8",200000,"recorded include search")
    capture, observed = [], []
    for line in actual:
        if not capture and not line.startswith('#include "'):
            continue
        capture.append(line)
        entry = next(recorded, None)
        if entry is not None:
            observed.append(entry)
        if entry != line:
            agree(observed,capture,"production include search order",unit=stem)
        if line == "End of search list.":
            break
    require(capture and capture[-1]=="End of search list.","complete compiler include search",unit=stem)
    extra = next(recorded, None)
    if extra is not None:
        observed.append(extra)
        agree(observed,capture,"production include search order",unit=stem)


def _check_runtime_headers(unit, stem, check_dependency=None):
    bindings = unit["runtime_headers"]
    selected = []
    if not isinstance(bindings, list):
        agree_record(bindings, selected, "production runtime include bindings", unit=stem)
    for dependency in unit["dependencies"]:
        if Path(dependency["path"]).name == "m1_runtime.h":
            index = len(selected)
            selected.append(dependency)
            if index >= len(bindings) or difference_path(bindings[index], dependency) is not None:
                agree_record(bindings[:index+1], selected, "production runtime include bindings", unit=stem)
        if check_dependency is not None:
            check_dependency(dependency)
    if len(selected) < len(bindings):
        agree_record(bindings[:len(selected)+1], selected, "production runtime include bindings", unit=stem)


def validate(plan, report):
    cwd = Path(report["cwd"])
    outputs = report["outputs"]
    require(cwd.is_absolute(), "absolute production build directory")
    agree(plan["profile"], "m1-integrated-regular", "production comparison profile")
    agree(report["status"], "BUILT", "completed production build")
    agree(report["target"], "x86_64-w64-mingw32", "production target")
    agree(plan["entry"], "mainCRTStartup", "production CRT entry")
    agree(plan["map"], "program.map", "production link map")
    agree_record(report["tool"], report["tools"]["gcc.exe"], "compiler selection")
    agree_record(plan["image"], outputs["program.exe"], "production plan and image")
    agree_items(plan["link_argv"], LINK, "production link recipe")
    agree_items(report["link_argv"], LINK, "actual production link recipe")
    agree_items(plan["c_flags"], report["c_flags"], "production compiler options")
    checked_file(plan["subject"])
    agree(report["case"],cwd.name,"production build case")
    agree(Path(plan["subject"]["path"]).parent.name,report["case"],"bound production subject case")
    flags = report["c_flags"]
    require(flags[:-2] == FLAGS and flags[-2] == "-I" and Path(flags[-1]).is_absolute(),
            "production include option")
    agree_names(report["units"], UNITS, "production translation units")
    agree_names(report["inputs"], UNITS, "production sources")
    agree_names(plan["objects"], (s+".o" for s in UNITS), "production objects")
    expect = {"program.exe", "program.map"}
    for stem in UNITS:
        expect.update(stem+s for s in (".s", ".o", ".d", ".pre.d", ".i", ".macros"))
    agree_names(outputs, expect, "production output inventory")
    cache = set()
    def verify(record):
        key = (record["path"], record["sha256"], record["bytes"])
        require(type(key[2]) is int, "bound length coordinate", path=key[0])
        if key not in cache:
            checked_file(record)
            cache.add(key)
    for name, item in outputs.items():
        agree(Path(item["path"]) == cwd/name, True, "production output path", output=name)
        verify(item)
    for item in report["tools"].values():
        verify(item)
    env=report["environment"]
    if not isinstance(env, dict):
        agree_record(env, {}, "production environment")
    system=Path(env["SystemRoot"]);gcc=Path(report["tool"]["path"])
    require(system.is_absolute() and Path(env["WINDIR"])==system,"production Windows root")
    _environment(env,{"SystemRoot":env["SystemRoot"],"WINDIR":env["WINDIR"],
               "PATH":str(gcc.parent)+";"+str(system/"System32"),"LC_ALL":"C","PYTHONUTF8":"1",
               "PYTHONDONTWRITEBYTECODE":"1","TEMP":str(cwd/"tmp"),"TMP":str(cwd/"tmp")},"production environment")
    discoveries = {"target":"-dumpmachine", "version":"--version", "search-directories":"-print-search-dirs",
                   **{"discover-"+n:"-print-prog-name="+n for n in ("cc1","as","collect2","ld")}}

    def discovery(name, row):
        agree_items(row["helper_records"],[],"discovery helper population",stage=name)
        _environment(row["environment"],dict(env,M1_COMPILER_JOURNAL=str(cwd/"commands"/name)),"discovery environment",stage=name)
        if name=="target":
            agree(checked_file(row["stdout"]).strip().decode("ascii"),report["target"],"observed target")
        if name.startswith("discover-"):
            raw=checked_file(row["stdout"]).strip().decode("utf-8")
            agree(str(Path(raw).resolve()),report["tools"][name[9:]+".exe"]["path"],"discovered production helper")
    helper_ids = set()

    def process_identity(event, name):
        key = tuple(event["process"][k] for k in ("pid","creation_filetime"))
        require(all(natural(v) and v>0 for v in key) and key not in helper_ids,
                "distinct production process identity",stage=name)
        helper_ids.add(key)

    def command(name, row, tool, helper_args=None, assembly_unit=None):
        _environment(row["environment"], dict(env, M1_COMPILER_JOURNAL=str(cwd/"commands"/name)),
              "production command environment", stage=name)
        refs = row["helper_records"]
        if not refs:
            agree(0, 1, "production observed helper count", stage=name)
        require(Path(refs[0]["path"]).parent == cwd/"commands"/name, "production helper journal path", stage=name)
        process_identity(row, name)
        helper = read_json(checked_file(refs[0]))
        pin = report["tools"][tool]
        agree_record(helper["executable"], pin, "observed production helper", stage=name)
        agree(helper["observed_path"], pin["path"], "actual helper path", stage=name)
        argv = helper["argv"]
        if not isinstance(argv, list) or not argv:
            agree_record(argv, [pin["path"]], "actual helper argv", stage=name)
        agree_record(argv[0], pin["path"], "actual helper argv", stage=name)

        if name == "link":
            _link_arguments(argv[1:])
        else:
            _arguments(argv[1:], helper_args,
                       "retained assembly input" if assembly_unit is not None else "expanded compiler helper arguments",
                       name, helper=True, unit=assembly_unit)
        agree(helper["cwd"],str(cwd),"production helper cwd",stage=name)
        agree(helper["exit"],0,"production helper exit",stage=name)
        check_identity(helper["held_file"], pin, name)
        process_identity(helper, name)
        return helper

    def unit_recipe(stem):
        unit = report["units"][stem]
        obj = plan["objects"][stem+".o"]
        agree([obj["source"],obj["assembly"],obj["role"]],[stem,stem+".s","owned"],"production object role",unit=stem)
        src=unit["source"]
        agree_record(src,report["inputs"][stem],"production source input",unit=stem)
        verify(src)
        agree_items(unit["preinclude_overrides"],[],"production preincluded headers",unit=stem)
        agree_items(unit["include_overrides"],flags[-2:],"production include overrides",unit=stem)
        source = src["path"]
        return unit, source

    def driver_recipes(stem, source):
        common = [*flags]
        recipes = ([*common,"-v","-E","-dD","-MD","-MF",stem+".pre.d","-MT",stem+".s",source,"-o",stem+".i"],
                   [*common,"-E","-dM",source,"-o",stem+".macros"],
                   [*common,"-v","-MD","-MF",stem+".d","-MT",stem+".s","-S",source,"-o",stem+".s"],
                   ["-v","-c",stem+".s","-o",stem+".o"])
        return dict(zip(PRODUCTION_PHASES, recipes))

    def unit_dependencies(unit, stem):
        def depfile(suffix):
            yield from iter_dependency_paths(checked_file(outputs[stem+suffix]), cwd, stem)

        streams = [(suffix, depfile(suffix)) for suffix in (".pre.d", ".d")]
        recorded = []

        def check_dependency(dependency):
            path = dependency["path"]
            recorded.append(path)
            for suffix, stream in streams:
                current = next(stream, None)
                if current != path:
                    observed = recorded[:-1]
                    if current is not None:
                        observed.append(current)
                    agree(observed, recorded, "production dependencies", unit=stem, depfile=suffix)
            verify(dependency)

        _check_runtime_headers(unit, stem, check_dependency)
        for suffix, stream in streams:
            extra = next(stream, None)
            if extra is not None:
                agree([*recorded, extra], recorded, "production dependencies", unit=stem, depfile=suffix)

    steps = [(name, None, None) for name in discoveries]
    steps.extend((stem+"-"+phase, stem, phase) for stem in UNITS for phase in PRODUCTION_PHASES)
    steps.append(("link", None, None))
    commands = {}
    # Complete the recipe and linked evidence for an admitted command before
    # asking for its successor. Installation and unit data are reused by phase.
    for pos, row in enumerate(frontier(report["commands"], len(steps), "production commands")):
        name, stem, phase = steps[pos]
        agree(row["name"], name, "production command order", index=pos)
        agree(row["exit"], 0, "production command exit", stage=name)
        agree(row["cwd"], str(cwd), "production command cwd", stage=name)
        agree_record(row["tool"], report["tool"], "production command driver", stage=name)
        argv = row["argv"]
        if not isinstance(argv, list) or not argv:
            agree_record(argv, [row["tool"]["path"]], "production driver argv", stage=name)
        agree_record(argv[0], row["tool"]["path"], "production driver argv", stage=name)
        check_identity(row["held_file"], row["tool"], name)
        if name in discoveries:
            _arguments(argv[1:], [discoveries[name]], "production discovery command", name)
        elif name == "link":
            _driver_arguments(argv, LINK, name)
        else:
            def source_path(argument):
                binding = report["inputs"][stem]
                if not isinstance(binding, dict):
                    agree_record({"path": argument}, binding, "production source input", unit=stem)
                if "path" not in binding:
                    agree_record({"path": argument}, {}, "production source input", unit=stem)
                return binding["path"]
            _driver_arguments(argv, driver_recipes(stem, source_path)[phase], name)
        for stream in ("stdout","stderr"):
            verify(row[stream])
        commands[name] = row

        if name in discoveries:
            discovery(name, row)
            if name == "search-directories":
                installation = _helper_installation(row)
        elif name == "link":
            link = command(name,row,"collect2.exe")
            ld_argv = verify_link_command(report,commands,link)
            child = link["linker_child"]
            if len(row["helper_records"]) > 1:
                agree(2, 1, "production observed helper count", stage=name)
        else:
            if phase == "preprocess":
                unit, source = unit_recipe(stem)
            if phase == "preprocess":
                agree_record(unit["preprocessed"], outputs[stem+".i"], "retained preprocessed input", unit=stem)
                agree_record(unit["macro_dump"], outputs[stem+".macros"], "retained macros", unit=stem)
            ref = "macro_command" if phase=="macros" else phase+"_command"
            agree(unit[ref],name,"named unit command",unit=stem)
            assembler = phase == "assemble"
            helper_args = (["-v","-o",stem+".o",stem+".s"] if assembler else
                           _helper_recipe(phase,stem,flags,source,installation))
            command(name, row, "as.exe" if assembler else "cc1.exe", helper_args,
                    assembly_unit=stem if assembler else None)
            if len(row["helper_records"]) > 1:
                agree(2, 1, "production observed helper count", stage=name)
            if phase == "preprocess":
                _check_include_search(row, unit, stem)
                unit_dependencies(unit, stem)
    agree(len(commands), len(steps), "complete production commands")

    # The trace gives an independent membership witness even when the declared
    # inventory itself ends in a malformed item. Its ordering need not match.
    trace = trace_files(report, set())
    traced = set()
    actual = set()
    for name in report["link_preservation"]["actual_files"]:
        path = Path(name).resolve()
        if path not in traced:
            for candidate in trace:
                traced.add(candidate)
                if candidate == path:
                    break
        if path not in traced or path in actual:
            agree([str(path)], [], "production held input closure")
        actual.add(path)
    expected = sorted(map(str, [*actual, Path(child["path"]).resolve()]))
    expected_paths = set(expected)
    owned = {cwd/(stem+".o"): stem for stem in UNITS}
    held = {}
    for row in frontier(report["link_preservation"]["held"],200000,"production held link inputs"):
        rec = row["input"];path = Path(rec["path"]).resolve()
        require(path not in held,"duplicate production held input",path=str(path))
        verify(rec)
        check_identity(row["file"],rec,"link")
        if str(path) not in expected_paths:
            agree([str(path)], [], "production held input closure")
        if path in owned:
            stem = owned[path]
            agree_record(rec,outputs[stem+".o"],"linked owned object",unit=stem)
        held[path] = rec
    agree(sorted(map(str,held)),expected,"production held input closure")
    for path in owned:
        if path not in held:
            raise KeyError(path)
    return held, {"format":report["format"],"commands":len(commands),"units":list(UNITS),
                  "observed_driver_and_helper_processes":len(helper_ids),"linker_pid":child["pid"],
                  "link_inputs":len(actual),"verified_bindings":len(cache),"expanded_link_argv":ld_argv}
