"""Materialize one source set in fresh scratch. Never imported by the child."""
from pathlib import Path
import hashlib
import json
import zipfile

HERE = Path(__file__).resolve().parents[1]
TWINS = ("1", "2", "3", "4a", "5", "6", "12b", "13", "15a", "15b", "15c",
         "17", "19b", "20", "22b", "27", "28", "CP2")
LAUNCH = ("7", "14", "16a", "21", "29a", "30")
UNITS = ("program", "child", "m1_admission", "m1_runtime", "m1_records", "m1_nat", "live")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def replace(src, part, old, new):
    require(src[part].count(old) == 1, f"missing or ambiguous anchor {part} {old}")
    src[part] = src[part].replace(old, new)


def plant(src, control, arm):
    def emitted(old, new):
        replace(src, "program.c", old, new)

    def live(old, new):
        replace(src, "live.c", old, new)

    second = "    printed_release(flow, &cells->d0_t0);"
    third = "    printed_release(flow, &cells->d0_t1);"
    if control in ("1", "28", "CP2"):
        emitted(third, "    /* G2: skip owner 3 */")
    if control == "CP2":
        emitted(second, """    m1_value saved = cells->d0_t0;
""" + second + """
    if (!flow->defer_unwind && printed_empty(&cells->d0_t0)) {
        cells->d0_t0 = saved;
        printed_release(flow, &cells->d0_t0);
    }""")
    if control == "4a":
        emitted(second, second + """
    if (printed_empty(&cells->d0_t0)) {
        observed = m1_release(flow->run, &cells->d0_t0);
        printed_edge(flow, observed, M1_OK, M1_OK, printed_empty(&cells->d0_t0),
                     "G2: empty cleanup retry");
    }""")
    if control == "17":
        emitted("    printed_release(&flow, &cells.result);", "    /* G2: skip result 5 */")
    if control == "5":
        marker = "    first_ordinal = (&cells->d0_t0)->ordinal;"
        code = "    m1_value scratch = cells->d0_t0;\n"
        if arm == "release":
            code += "    printed_release(flow, &scratch);\n    goto cleanup;\n"
        else:
            emitted("&cells->d0_t1, &callee);", "&scratch, &callee);")
        emitted(marker, code + marker)
    if control in ("2", "3", "20"):
        probe = {"2": "++r->pool[0]->refs; live_acquire();",
                 "3": "++r->pool[0]->refs;", "20": "live_release();"}[control]
        replace(src, "m1_runtime.c", "    live_snapshot(r);",
                f"    {probe}\n    live_snapshot(r);")
    if control == "19b":
        k = f"UINT64_C({arm})"
        live("static counts c = {.fault = OK_COUNT};",
             "static counts c = {" + ", ".join([k]*10 + ["0"]*3 + ["OK_COUNT"]) + "};")
        live("c.backstop < c.held", f"c.backstop - {k} < c.held")
        live("c.teardown < c.pool", f"c.teardown - {k} < c.pool")
        anchor = r'    text(l, ",\"challenge\":"); quoted(l, challenge);'
        live(anchor, anchor + '\n' + r'    text(l, ",\"counter_offset\":"); number(l, ' + k + ');')
    if control in ("15a", "15b", "15c", "22b"):
        size = {"15a": 16384, "15b": 16384, "15c": 6000, "22b": 4096}[control]
        live("char data[4096]", f"char data[{size}]")
        anchor = '        record(l, challenge, status, o);'
        live(anchor, anchor + r'''
        char *end = strstr(l->data, "\",\"stdout_bytes\":");
        if (!l->bad && end && l->n < sizeof l->data) {
            size_t extra = sizeof l->data - l->n;
            memmove(end + extra, end, l->n - (size_t)(end - l->data));
            memset(end, ' ', extra);
            l->n += extra;
        }''')
    if control == "6":
        live("if (!l->bad) (void)WriteFile", "l->bad = true;\n        if (!l->bad) (void)WriteFile")
    if control == "13":
        live("(DWORD)l->n, &sent", "(DWORD)(l->n / 2), &sent")
    if control == "22b":
        live("    CloseHandle(pipe);",
             "    /* MAPPING control 22b: keep the write handle open through process exit. */")
    if control in ("12b", "27"):
        live("    CloseHandle(pipe);", "    Sleep(20000);\n    CloseHandle(pipe);")


def materialize(mapping, archive, dest, row, control=None, arm=None):
    """Use only the reviewed archive and mapping. Return the manifest written last."""
    require(sha(mapping) == MAP_SHA, "wrong frozen mapping")
    with Path(archive).open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == ZIP_SHA, "wrong M1 evidence")
        with zipfile.ZipFile(f) as z:
            require(len(z.filelist) < 4000, "CAPPED archive")
            def load(name):
                require(z.getinfo(name).file_size < 500000, "CAPPED source")
                return z.read(name).decode("utf-8")

            table = json.loads(mapping)
            frozen = table["rows"][row - 1]
            require(frozen["row"] == row, "row")
            ident = frozen["identity"]
            tag, case = ident["tag"], ident["case"]
            require(control is None or control in TWINS + LAUNCH, "unknown image")
            rule = next((c for c in table["controls"] if c["id"] == control), None)
            if control:
                require(rule["binding_row"] == row, "control row")
            if control == "5":
                require(arm in ("release", "call"), "arm")
            elif control == "19b":
                require(type(arm) is int and arm in [a["K"] for a in rule["arms"]], "offset")
            else:
                require(arm is None, "unexpected arm")
            prefix = f"faults/{tag}/" if ident["variant"] else ""
            build = "build2" if prefix else "build"
            src = {"program.c": load(f"{prefix}{build}/{case}/program.c"),
                   "child.c": (HERE / "integration/child.c").read_bytes().decode()}
            for name in ("live.c", "live.h", "m1_runtime.c", "m1_runtime.h", "m1_internal.h",
                         "m1_records.c", "m1_admission.c", "m1_nat.c", "m1_nat.h", "m1_dev.h"):
                src[name] = (HERE / "runtime" / name).read_bytes().decode()
            def hashes():
                return {name: sha(text.encode()) for name, text in src.items()}
            base = hashes()
            if prefix:
                # Transplant only the exact archived M1 edits. Every unchanged
                # line is checked by reconstruction of the complete M1 mutant.
                for name in ("m1_runtime.c", "m1_records.c", "m1_admission.c", "m1_nat.c", "child.c"):
                    path = "edition/compiler/m1/" + ("integration/" if name == "child.c" else "runtime/") + name
                    original = load(path)
                    mutant = load(prefix + path)
                    if original == mutant:
                        continue
                    a, b = original.splitlines(True), mutant.splitlines(True)
                    import difflib
                    edits = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                    check = {name: original}
                    for op, i, j, k, l in edits:
                        if op == "equal":
                            continue
                        if op == "insert":
                            i -= 1
                            k -= 1
                        require(i >= 0 and k >= 0, "no insertion anchor")
                        old, new = "".join(a[i:j]), "".join(b[k:l])
                        for target in (check, src):
                            replace(target, name, old, new)
                    require(check[name] == mutant, "M1 mutation mismatch")
            baseline = hashes()
            plant(src, control, arm)
            plan = frozen["image_plan"]
            plan_bytes = Path(plan["path"]).read_bytes()
            require(sha(plan_bytes) == plan["sha256"], "wrong registered plan")
            manifest = dict(edition=table["edition"], mapping=MAP_SHA, archive=ZIP_SHA,
                            subject=frozen["subject"], fault_twin=json.loads(plan_bytes).get("fault_twin"),
                            row=row, tag=tag, control=control, arm=arm,
                            development=bool(prefix or control in TWINS),
                            base=base, baseline=baseline, sources=hashes())
            if control == "19b":
                manifest["counter_offset"] = arm
            dest = Path(dest)
            dest.mkdir(parents=True, exist_ok=False)
            for name, text in src.items():
                (dest / name).write_bytes(text.encode())
            (dest / "source.json").write_bytes(json.dumps(manifest, indent=2).encode()+b"\n")
            return manifest


MAP_SHA = "d86b7772968c54de579f8bee47458f7d658456e98a34fc58c57ac415082c77f2"
ZIP_SHA = "01e4068969a84354d15c596bc00c1c322d141d90a06f46a3b002bf846ff05369"
