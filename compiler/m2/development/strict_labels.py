"""Strict G2 test: a plan whose keys differ from the named labels refuses (A-1a F3).

Run: python -B compiler/m2/development/strict_labels.py PLAN.json NEW_DIR
PLAN.json is a production plan that strict G2 accepts; NEW_DIR is a fresh absolute path.
No build. The strict entry check_image.py runs four times, each in its own process with a
fresh decoder directory and receipt below NEW_DIR:
  healthy   the plan's own bytes; must give MATCH.
  public    the plan without one public data label; must refuse with
            "unplanned owned data label" naming that label and its unit.
  static    the same with one static (non-public) data label.
  local     the plan with one extra key, a compiler-local label (one beginning with ".L")
            of the unit's retained assembly, planned as data; must refuse with
            "planned compiler-local label" naming that label and its unit.
A data label is a named label (one not beginning with ".L") that is not a function. The
healthy receipt's owned_assembly inventory supplies the labels; a label is public when its
unit's retained assembly declares it .globl (strict G2 already requires that set to equal
the COFF public symbols). The public label is loom_a1_live_line when the plan has it,
otherwise the first public data label; the static label is the first static one, in unit
and source order. The local label is .LC0 of program.o when present, otherwise the first
".L" label in unit and source order. Each variant's SHA-256 is computed here and passed as
its approval. Exit 0 when all four parts pass, 1 otherwise."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE.parent / "machine" / "check_image.py"
PREFERRED = "loom_a1_live_line"
GLOBL = re.compile(rb"^\s*\.globl\s+([.$A-Za-z_][\w.$]*)\s*$", re.M)
LOCAL = re.compile(rb"^\s*(\.L[\w.$]*):\s*$", re.M)
PREFERRED_LOCAL = ("program.o", ".LC0")


def strict(plan_bytes, where):
    where.mkdir()
    plan = where / "plan.json"
    plan.write_bytes(plan_bytes)
    receipt = where / "receipt.json"
    approval = hashlib.sha256(plan_bytes).hexdigest()
    done = subprocess.run([sys.executable, "-B", str(ENTRY), str(plan), approval,
                           str(where / "decode"), str(receipt)], capture_output=True, timeout=900)
    record = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {
        "status": "NO RECEIPT", "stderr": done.stderr.decode("utf-8", "replace")[-2000:]}
    return done.returncode, record


def retained(plan, owner):
    report = json.loads(Path(plan["build"]["path"]).read_bytes())
    item = report["outputs"][owner[:-2] + ".s"]
    data = Path(item["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ValueError("retained assembly differs from its build record: " + owner)
    return data


def public_names(plan, owner):
    return {name.decode("ascii") for name in GLOBL.findall(retained(plan, owner))}


def local_names(plan, owner):
    return [name.decode("ascii") for name in LOCAL.findall(retained(plan, owner))]


def without(plan, owner, name):
    changed = json.loads(json.dumps(plan))
    del changed["objects"][owner]["symbols"][name]
    return json.dumps(changed, indent=1).encode("utf-8") + b"\n"


def extra(plan, owner, name):
    changed = json.loads(json.dumps(plan))
    changed["objects"][owner]["symbols"][name] = "data"
    return json.dumps(changed, indent=1).encode("utf-8") + b"\n"


def main():
    plan_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    if not out.is_absolute() or out.exists():
        print(json.dumps({"status": "INCOMPLETE", "check": "fresh absolute output directory"}))
        return 1
    out.mkdir(parents=True)
    raw = plan_path.read_bytes()
    plan = json.loads(raw)
    results, failed = [], False

    code, healthy = strict(raw, out / "healthy")
    ok = code == 0 and healthy.get("status") == "MATCH"
    results.append({"part": "healthy", "exit": code, "status": healthy.get("status"),
                    "check": healthy.get("check"), "result": "pass" if ok else "FAIL"})
    if not ok:
        print(json.dumps({"results": results, "failed": 1}))
        return 1

    public, static = [], []
    for owner, unit in healthy["owned_assembly"].items():
        exported = public_names(plan, owner)
        for name in unit["named_labels"]:
            if name not in unit["functions"]:
                (public if name in exported else static).append((owner, name))
    chosen = {"public": next((x for x in public if x[1] == PREFERRED), public[0] if public else None),
              "static": static[0] if static else None}
    for part, pick in chosen.items():
        if pick is None:
            results.append({"part": part, "result": "FAIL", "check": "no such data label in this plan's image"})
            failed = True
            continue
        owner, name = pick
        code, record = strict(without(plan, owner, name), out / part)
        ok = (code == 1 and record.get("status") == "INCOMPLETE"
              and record.get("check") == "unplanned owned data label"
              and record.get("unit") == owner and record.get("symbol") == name)
        failed |= not ok
        results.append({"part": part, "unit": owner, "omitted": name, "exit": code,
                        "status": record.get("status"), "check": record.get("check"),
                        "refused_unit": record.get("unit"), "refused_symbol": record.get("symbol"),
                        "rva": record.get("rva"), "result": "pass" if ok else "FAIL"})

    locals_ = [(owner, name) for owner in healthy["owned_assembly"] for name in local_names(plan, owner)]
    pick = PREFERRED_LOCAL if PREFERRED_LOCAL in locals_ else (locals_[0] if locals_ else None)
    if pick is None:
        results.append({"part": "local", "result": "FAIL", "check": "no compiler-local label in this plan's image"})
        failed = True
    else:
        owner, name = pick
        code, record = strict(extra(plan, owner, name), out / "local")
        ok = (code == 1 and record.get("status") == "INCOMPLETE"
              and record.get("check") == "planned compiler-local label"
              and record.get("unit") == owner and record.get("symbol") == name)
        failed |= not ok
        results.append({"part": "local", "unit": owner, "added": name, "exit": code,
                        "status": record.get("status"), "check": record.get("check"),
                        "refused_unit": record.get("unit"), "refused_symbol": record.get("symbol"),
                        "result": "pass" if ok else "FAIL"})
    print(json.dumps({"plan_sha256": hashlib.sha256(raw).hexdigest(),
                      "data_labels": {"public": len(public), "static": len(static)},
                      "compiler_local_labels": len(locals_),
                      "results": results, "failed": int(failed)}, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
