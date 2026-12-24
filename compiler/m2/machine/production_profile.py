"""G2 overlay. The independent plan must bind the entire new edition."""
import sys
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
from image import GateError, agree, digest, require, checked_file, read_json

_original = Path(__file__).resolve().parents[2] / "m1/machine/production_profile.py"
_spec = spec_from_file_location("_registered_m1", _original)
_m1 = module_from_spec(_spec)
_spec.loader.exec_module(_m1)

# The host file, Codex Z's independent plan and all 22 capture plans agree.
M1_RUNTIME_DIGEST = 'fc1447db4e4814cbcb002179a8003a41f383fc417879f628727043cab8c25093'
RUNTIME_MODULE = 'msvcrt.dll'
RUNTIME_DIGEST = 'e045e776fe219818f50793ceb5024cb020f3e6a04c04d97a7712e4117025e9d9'


def _bind_runtime(module):
    agree(module.RUNTIME_DIGEST, M1_RUNTIME_DIGEST, "M1 runtime pin")
    require(module.DATA_IMPORTS == frozenset(("__initenv", "_commode", "_fmode")),
            "M1 runtime data imports")
    require(all(value is not module for value in sys.modules.copy().values()),
            "private M1 runtime profile")
    module.RUNTIME_DIGEST = RUNTIME_DIGEST


_bind_runtime(_m1)
PROFILE = _m1.PROFILE
MANIFEST_LEAF = _m1.MANIFEST_LEAF
MANIFEST_OBJECT = _m1.MANIFEST_OBJECT
resolved_import = _m1.resolved_import
SECTIONS = _m1.SECTIONS
FAULT_BUILDS = _m1.FAULT_BUILDS

MAPPING = "d86b7772968c54de579f8bee47458f7d658456e98a34fc58c57ac415082c77f2"
ARCHIVE = "01e4068969a84354d15c596bc00c1c322d141d90a06f46a3b002bf846ff05369"

# A development plan for a start that has no frozen answer. The reference gives the answer while the image runs.
ONLINE = "online-reference-1"
FROZEN = ("expected", "controls", "minima", "capacity", "healthy_stream", "healthy_controls", "healthy_minima",
          "tp1_plan", "tp2_plan")


def online(plan):
    """Does the plan name the development mode? A missing frozen answer never selects it, and a present one excludes it."""
    if "a1" not in plan:
        return False
    from a1_emit import LONG
    named = [plan[part].get("answer") for part in ("a1", "g2")]
    if named in ([None, None], [LONG, LONG]):
        return False
    agree(named, [ONLINE, ONLINE], "development answer in both parts of the plan")
    agree([key for part in ("a1", "g2") for key in FROZEN if key in plan[part]], [], "frozen fields in a development plan")
    agree([plan["a1"]["plant"], plan["g2"]["control"], plan.get("fault_twin")], [None]*3, "development plan without a plant")
    return True


def edition(plan):
    g = plan["g2"]
    agree(g["image_sha256"], plan["image"]["sha256"], "G2 approved image")
    manifest = read_json(checked_file(g["manifest"]))
    agree(manifest["edition"], "M2-live-2" if "a1" in plan else "M2-live-1", "G2 live edition")
    if "a1" in plan:
        from a1_bundle import finish
        from a1_emit import LONG, digest as a1_digest, expectations
        spec = plan["a1"]
        unfrozen = online(plan)
        if not unfrozen:
            expectations(spec, checked_file)
        source = checked_file(spec["source"])
        units, expected = finish(source, spec["mode"], spec["plant"], spec["frames"], spec["S_fill"])
        agree(manifest, expected, "A1 regenerated unit bundle")
        agree(plan["input_transport"], "M2-offer-1", "A1 offer")
        agree(spec["descriptor"], manifest["descriptor"], "A1 descriptor")
        agree(spec["variant"], g["variant"], "A1 variant")
        agree(spec["observer"], g["observer"], "A1 observer")
        if not unfrozen:
            agree(spec["expected"], g["expected"], "A1 expected stream")
            if spec.get("answer") != LONG:  # a long row names its stream and has no file of it
                agree(a1_digest(checked_file(spec["expected"])), spec["expected"]["sha256"], "A1 expected stream bytes")
    else:
        agree(manifest["mapping"], MAPPING, "G2 non-author mapping")
        agree(manifest["archive"], ARCHIVE, "G2 M1 archive")
    report = read_json(checked_file(plan["build"]))
    agree(plan["subject"]["sha256"], manifest["subject"], "G2 registered subject")
    agree(plan.get("fault_twin"), manifest["fault_twin"], "registered M1 image variant")
    agree(report["outputs"]["program.exe"], plan["image"], "G2 final executable")
    bound = manifest["sources"]
    verified = set()
    for unit in ("program", "m1_nat", "m1_admission", "m1_runtime", "m1_records", "child", "live"):
        item = report["inputs"][unit]
        agree(item["sha256"], bound[unit + ".c"], "G2 translation unit", unit=unit)
        checked_file(item)
        verified.add(unit + ".c")
        deps = report["units"][unit]["dependencies"]
        require(len(deps) < 200000, "CAPPED G2 dependencies")
        for dep in deps:
            name = Path(dep["path"]).name
            if name in bound:
                agree(dep["sha256"], bound[name], "G2 local dependency", name=name)
                checked_file(dep)
                verified.add(name)
    if "a1" in plan:
        agree(sorted(verified), sorted(bound), "A1 complete local source set")
    agree(manifest["control"], g["control"], "G2 control identity")
    agree(manifest["arm"], g["arm"], "G2 control arm")
    if g["control"] == "19b":
        agree(manifest["counter_offset"], g["arm"], "G2 bound counter offset")
    return manifest


def decide(plan, pe):
    """Return the common receipt or raise at the first differing directory."""
    def refuse(check, **detail):
        decision = dict(status="MISMATCH", check=check, **detail)
        raise GateError("MISMATCH", check, directory_decision=decision, **detail)

    subject = plan["subject"]["sha256"]
    if "a1" in plan:
        manifest = edition(plan)
        agree(subject, manifest["subject"], "A1 regenerated subject")
    if plan["profile"] != PROFILE or ("a1" not in plan and subject not in SECTIONS):
        refuse("unapproved production subject or profile", subject=subject)
    # M1 section and fault-image digests cannot certify changed code.
    # Retain the M1 roster, variant registration and manifest leaf. Select
    # exact replacement extents and digests only from the approved plan.
    g = plan["g2"]
    agree(digest(pe.data), g["image_sha256"], "G2 exact approved executable")
    sections = {name: tuple(g["sections"][name]) for name in (".rsrc", ".pdata", ".xdata")}
    twin = None
    if "fault_twin" in plan:
        variant = plan["fault_twin"]
        if not isinstance(variant, str) or (subject, variant) not in FAULT_BUILDS:
            refuse("unknown fault twin", subject=subject)
        twin = {"variant": variant, "control": FAULT_BUILDS[subject, variant][0],
                "image_sha256": g["image_sha256"]}
    for index in range(16):
        rva, size = pe.dirs[index]
        if index not in (1, 2, 3, 5, 12):
            if (rva, size) != (0, 0):
                refuse("unexpected production directory", index=index, rva=rva, size=size)
            continue
        if not rva or not size:
            refuse("missing production directory", index=index)
        if index not in (2, 3):
            continue
        names = (".rsrc",) if index == 2 else (".pdata", ".xdata")
        if (rva, size) != sections[names[0]][:2]:
            refuse("production directory extent", index=index, rva=rva, size=size)
        if index == 2 and digest(pe.read(rva + 88, 710)) != MANIFEST_LEAF:
            refuse("default manifest leaf bytes", index=index)
        for name in names:
            start, length, expected = sections[name]
            sec = pe.section(start, length)
            if (sec["name"], sec["rva"], sec["size"]) != (name, start, length):
                refuse("production section extent", index=index, section=name)
            if digest(pe.read(start, length)) != expected:
                refuse("production section bytes", index=index, section=name)
    return {**({"fault_twin": twin} if twin else {}), "status": "MATCH", "profile": PROFILE, "subject": subject,
            "g2": g, "directories": [list(pair) for pair in pe.dirs],
            "manifest_leaf_sha256": MANIFEST_LEAF, "manifest_object": MANIFEST_OBJECT,
            "sections": {name: list(fields) for name, fields in sections.items()}}
