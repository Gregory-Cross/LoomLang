"""The seven names in programs of the older profiles: what do writer and image say, and what the evaluator?   LOOM_TREE=TREE python3 -B strangers.py
Run once with the old tree and once with the new one: the lines must be equal."""
import json, copy
import both, programs
OPS = programs.OPS + ["pow"]
for profile in ("b2-pair", "b3-pair", "b13-pair", "a1-add-pair", "b4-pair", "a2-tuple-pair", "a2-pair", "a3a-pair", "a3b-pair", "nobody-pair", *(["a4-pair"] if "a4-pair" in both.a1_emit.E3_PROFILES else [])):
    for op in OPS:
        said = []
        for dead, form in ((False, 0), (True, 0), (False, 1), (False, 2)):
            shape = [["prim", op, ["a", "b"]], [op, "a", "b"], [op, ["a", "b"]]][form]  # as E3 writes it, as E2 writes add, as a tuple
            d = programs.start("x", {"v": 5, "k": 6}, {"r": shape, "a": ["local", "d.p"], "b": ["literal", "k"]}, offered="v")
            if dead: d["program"]["definitions"]["z"] = {**copy.deepcopy(d["program"]["definitions"]["d"]), "sites": {"r": ["prim", op, ["a", "b"]], "a": ["local", "z.p"], "b": ["literal", "k"]}}; d["program"]["definitions"]["d"]["sites"] = {"r": ["local", "d.p"]}
            d["context"]["descriptors"]["profile"] = profile
            if profile[:2] not in ("a3", "a4"): del d["builtin_pool"]; d["declarations"] = {}
            if profile in ("b13-pair", "a1-add-pair"): d.update(reading="metered", statement=None, fixture_key="RV/x@" + both.a1_emit.edition())
            raw = both.a1_emit.written(d)
            try: both.a1_bundle.bundle(raw, "production", None, 0); w = "an image"
            except Exception as why: w = f"{type(why).__name__} {why}"
            if w == "an image":
                try: c = both.compiled(both.image(d, "production"), d, "ordinary"); w += f" exit {c[0]} {c[1][:200]!r} {c[2].strip()}"
                except ValueError as why: w += f", no offer: {why}"
            if profile == "a4-pair": w = w[:14] + f" (evaluator exit {both.evaluated(d, 'ordinary')[0]})"
            said.append(w)
        print(profile, op, "|", " | ".join(said))
