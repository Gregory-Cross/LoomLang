"""G2 static comparison entry point. Independent selection is external."""
import argparse
from bisect import bisect_right
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
READER = HERE / "reader"
sys.path[:0] = [str(READER), str(HERE), str(HERE.parents[1] / "m1/machine")]
import sized_read  # before anything from image or machine
import production_assembly
if Path(production_assembly.__file__).resolve() != READER / "production_assembly.py":
    raise ImportError("G2 requires its M2 production assembly reader")
from image import GateError, agree, checked_file, digest, require
from machine import read_plan, decode, write_record
from production_profile import edition


# M2, A-1a F3. production.py requires every function to be planned as code
# and every key to be a label. The keys must equal the named labels exactly.
def planned_labels(plan, record):
    owned = record.get("owned_assembly")
    require(isinstance(owned, dict) and owned, "owned assembly label inventory")
    for owner, unit in owned.items():
        planned = plan["objects"][owner]["symbols"]
        for name, rva in unit["named_labels"].items():
            if name not in unit["functions"]:
                require(name in planned, "unplanned owned data label", unit=owner, symbol=name, rva=rva)
        for name in planned:
            require(name in unit["named_labels"], "planned compiler-local label", unit=owner, symbol=name)


GENERATED = re.compile(r"root|definition_\d+")
# A call of the runtime or of the program. An image with a planted fault also prints what it sees, through the C library.
OURS = re.compile(r"a1_\w+|root|definition_\d+")


# M2, B4a and B4b. No M2 image has a frame at the stack probe boundary. An A-1
# plan also names the frame of each generated function and of the fill. The
# manifest check regenerates the units from those same numbers, so a wrong one
# that plan and manifest share can pass it. Compare them with the frames the
# reader took from the image.
def planned_frames(plan, manifest, record):
    from a1_bundle import PROBE_BOUNDARY
    owned = record["owned_assembly"]
    for owner, unit in owned.items():
        for name, size in unit["frames"].items():
            require(size < PROBE_BOUNDARY, "owned frame reaches stack probe boundary",
                    unit=owner, symbol=name, actual=size, limit=PROBE_BOUNDARY)
    if "a1" not in plan:
        return
    frames = owned["program.o"]["frames"]

    def planned(name, size):
        where = dict(unit="program.o", symbol=name)
        require(name in frames, "planned frame is absent", actual=None, expected=size, **where)
        agree(frames[name], size, "planned frame", **where)

    for name, size in manifest["frames"].items():
        planned(name, size)
    for name, size in frames.items():
        require(not GENERATED.fullmatch(name) or name in manifest["frames"], "unplanned generated function",
                unit="program.o", symbol=name, actual=size, expected=None)
    if plan["a1"]["mode"] == "development":
        planned("fill", manifest["S_fill"])
    else:
        where = dict(unit="program.o", symbol="fill")
        require("fill" not in frames, "production unit has a fill", actual=frames.get("fill"), expected=0, **where)
        agree(manifest["S_fill"], 0, "production fill frame", **where)


# M2, B4b. The manifest's B and calls follow the program. Take both again from
# the image: its own frames, and its own calls between generated functions in
# code order. Equal bounds can hide a changed call, so compare each list too.
def planned_bound(plan, manifest, record):
    if "a1" not in plan:
        return
    from a1_bundle import stack_bound
    unit = record["owned_assembly"]["program.o"]
    spans = {name: span for name, span in unit["functions"].items() if GENERATED.fullmatch(name)}
    names = {start: name for name, (start, _) in spans.items()}
    starts = sorted(names)
    called = {name: [] for name in spans}
    for edge in sorted(unit["control_edges"], key=lambda edge: edge["rva"]):
        if edge["operation"] == "call" and edge["target_rva"] in names:
            at = bisect_right(starts, edge["rva"])
            caller = names[starts[at - 1]] if at else None
            if caller and edge["rva"] < spans[caller][1]:
                called[caller].append(names[edge["target_rva"]])
    agree(stack_bound(unit["frames"], called, manifest["stack"]["D"]), manifest["B"], "planned stack bound", unit="program.o", symbol="root")
    for name in sorted(called.keys() | manifest["calls"].keys()):
        agree(called.get(name), manifest["calls"].get(name), "planned calls", unit="program.o", symbol=name)


# M2, A-1c and A-3b. AMD64-O8-BACK, S3 B09 and B10. Each self tail call goes back
# to the body head of its own function: after the whole entry sequence, before the
# first helper of the body. The frame stays and nothing of the entry runs again.
# One function can jump at one site and call at another. So the check is by site.
# It follows every path through the assembly of the function and keeps the number
# in r8, which is the site that the helpers and the generated functions get. The
# sites that pay as a jump, those that move their arguments and those that call
# must be the ones of the program. How many instructions do it is free: a compiler
# may let two sites share one jump, or print a site twice. It may not hide which
# site a call belongs to, or the check refuses the image. The reader has matched
# the assembly with the image's bytes. sites is from the program.
STEPS = {"a1_receive", "a1_close", "a1_step", "a1_open", "a1_enter", "a1_select", "a1_match", "a1_bind", "a1_move", "a1_return"}
RETURNS = {"ret", "ud2"}
CLEARS = "memset"  # GCC clears the cells of a large frame with it. That is the first call of the function and never comes again


class Body:
    """The instructions of one function of the assembly, without directives, and the place of each label among them."""
    def __init__(self, lines, where):
        self.at, self.code, self.where = {}, [], where
        for line in lines:
            if line.endswith(":"):
                self.at[line[:-1]] = len(self.code)
            elif not line.startswith("."):
                self.code.append((*line.split(None, 1), "")[:2])

    def target(self, i):
        word, rest = self.code[i]
        require(rest in self.at and self.at[rest] < len(self.code), "jump to no label of the function", actual=word + " " + rest, **self.where)
        return self.at[rest]

    def lands(self, i):
        """The next instruction from i on that does something."""
        for _ in self.code:
            if i < len(self.code) and self.code[i][0] in ("nop", "jmp"):
                i = i + 1 if self.code[i][0] == "nop" else self.target(i)
        return i

    def answers(self, i):
        """Where the call at i goes on if the helper says yes, and where if it says no."""
        words = [*self.code[i + 1:i + 4], ("", "")]
        turned = words[0] == ("xorl", "$1, %eax")
        test, branch = words[turned], i + 2 + turned
        require(test == ("testb", "%al, %al") and self.code[branch][0] in ("je", "jne"), "answer of a helper", actual=" ".join(test), **self.where)
        zero, other = self.target(branch), branch + 1
        if self.code[branch][0] == "jne":
            zero, other = other, zero
        return (zero, other) if turned else (other, zero)

    def next_call(self, i):
        while i < len(self.code) and self.code[i][0] != "call":
            require(self.code[i][0] not in RETURNS | {"jmp"}, "end before the next call", **self.where)
            i += 1
        require(i < len(self.code), "end before the next call", **self.where)
        return i

    def head(self, entry):
        """The first instruction after the entry sequence. A call that can fail goes on where it says yes."""
        i = self.next_call(0)
        i = i + 1 if self.code[i][1] == CLEARS else 0
        for name in entry:
            i = self.next_call(i)
            agree(self.code[i][1], name, "entry sequence before the jump head", **self.where)
            i = self.lands(i + 1 if name == "a1_close" else self.answers(i)[0])
        return i


def number(word, rest, known):
    """What r8 holds after an instruction that is no call."""
    operands = rest.split(", ")
    if not re.fullmatch(r"%r8[dwb]?", operands[-1]) or word.startswith(("cmp", "test", "j", "push")):
        return known
    if word in ("movl", "movq") and re.fullmatch(r"\$-?\d+", operands[0]):
        return int(operands[0][1:])
    return 0 if word in ("xorl", "xorq") and operands[0] == operands[1] else None


def fixed_stack(body):
    """After the first call or branch the stack pointer moves only on the way out. Else a turn of a loop could take more stack than the frame that the plan names."""
    code = body.code
    moves = {i for i, (word, rest) in enumerate(code) if word.startswith(("push", "pop", "leave", "enter")) or re.search(r"%(rsp|esp|spl?)$", rest)}
    inner = next((i for i, (word, _) in enumerate(code) if word == "call" or word.startswith("j")), len(code))
    for i in sorted(moves):
        out = next((k for k in range(i, len(code)) if k not in moves), i)
        require(i < inner or code[out][0] == "ret", "stack pointer inside the body", actual=" ".join(code[i]), **body.where)


def checked_sites(name, body, planned):
    """Compare the sites of one function with the program's. planned: parameters, jumps, releases, calls, and the node of the rules or None.

    A definition by rules searches at one place, and first of all: so a jump comes back to the search, and it starts with rule 0 again (S3 B05)."""
    where, code, jumps = body.where, body.code, planned["jumps"]
    head = body.head(["a1_step"] if name == "root" else ["a1_receive"] * planned["parameters"] + ["a1_close"]) if jumps else None
    if jumps:
        first = code[body.next_call(head)][1]
        require(first in (("a1_step", "a1_open", "a1_enter") if planned["match"] is None else ("a1_match",)), "first helper at the jump head", actual=first, **where)
    fixed_stack(body)
    paid, moved, called, freed, unpaid, searched = set(), set(), set(), set(), set(), set()
    most = max((len(cells) for _, cells in planned["releases"]), default=0)
    # The state of a path: the next instruction, the number in r8, the site that has paid as a jump, the cells released since then (None if the text
    # does not tell), the site of the step that was the last call, and whether the last call may enter the head.
    seen, left = set(), [(0, None, None, None, None, False)]
    while left:
        state = left.pop()
        if state in seen:
            continue
        seen.add(state)
        i, site, jumping, cells, step, enters = state
        require(i < len(code), "end without a return", **where)
        word, rest = code[i]
        if i == head:
            require(enters, "way into the jump head", **where)
        if word in RETURNS:
            continue
        if word == "call":
            require(rest != CLEARS or not any(x[0] == "call" for x in code[:i]), "clearing of the frame", **where)
            enters = rest == ("a1_step" if name == "root" else "a1_close")
            if rest in ("a1_tail", "a1_jump", "a1_match") or GENERATED.fullmatch(rest):
                require(site is not None, "site of a call", actual=rest, **where)
            if rest == "a1_match":
                require(not any(x[0] == "call" and OURS.fullmatch(x[1]) and x[1] not in ("a1_receive", "a1_close") for x in code[:i]),
                        "helper before the search of the rules", **where)
                searched.add(site)
            if rest in ("a1_tail", "a1_jump"):
                require(site in jumps, "planned jump sites", actual=site, expected=jumps, **where)
            if rest == "a1_jump":
                agree(jumping, site, "paid site of a jump", **where)
                moved.add(site)
                yes, no = body.answers(i)
                require(body.lands(yes) == head != body.lands(no), "way after the transfer", site=site, **where)
                freed.add((site, cells))
                jumping, cells, enters = None, None, True
            elif rest == "a1_tail" or rest in STEPS or GENERATED.fullmatch(rest):
                require(jumping is None, "step after a paid jump", actual=rest, site=jumping, **where)
                if rest == "a1_tail":
                    paid.add(site)
                    jumping, cells = site, ()
                elif GENERATED.fullmatch(rest):
                    called.add((site, rest))
                    if step != site:
                        unpaid.add(site)
            elif rest == "a1_release" and cells is not None:
                cells = (*cells, site) if site is not None and len(cells) < most else None
            step = site if rest == "a1_step" else None if OURS.fullmatch(rest) else step
            left.append((i + 1, None, jumping, cells, step, enters))
        elif word.startswith("j"):
            left.append((body.target(i), site, jumping, cells, step, enters))
            if word != "jmp":
                left.append((i + 1, site, jumping, cells, step, enters))
        else:
            left.append((i + 1, number(word, rest, site), jumping, cells, step, enters))
    agree([list(x) for x in sorted(called)], planned["calls"], "planned call sites", **where)
    agree(sorted(paid), jumps, "planned jump sites", **where)
    agree(sorted(moved), jumps, "planned jump sites", **where)
    agree(sorted(searched), [] if planned["match"] is None else [planned["match"]], "planned search of the rules", **where)
    # The depth limit counts frames where a call pays, so the bound of the stack rests on it.
    agree(sorted(unpaid), [], "calls that have not paid", **where)
    agree(sorted(([site, None if cells is None else list(cells)] for site, cells in freed), key=str), sorted(planned["releases"], key=str),
          "order of the releases before a jump", **where)
    # Only a transfer that says yes brings an instruction again, but for two loops. GCC clears a frame with one before the first call. The cleanup
    # releases cell after cell, so the text has no number for it.
    first = next((i for i, (word, _) in enumerate(code) if word == "call"), len(code))
    fixed = {i for i, site, *_ in seen if site is not None}
    alone = {i for i, *_ in seen if code[i] == ("call", "a1_release")} - fixed
    cell = {i for i, site, *_ in seen if site != -1}
    after, ways, ends = {}, {}, set()
    for i in {i for i, *_ in seen}:
        word, rest = code[i]
        after[i] = {body.target(i)} if word.startswith("j") else set()
        if i < first and word != "jmp":
            after[i] = {to for to in after[i] if to > i}
        if word not in RETURNS | {"jmp"}:
            after[i].add(i + 1)
        if (word, rest) == ("call", "a1_jump"):
            after[i] = {body.answers(i)[1]}
        if word in RETURNS:
            ends.add(i)
        ways[i] = after[i]
        if i in alone:
            after[i] = set()
    try:
        TopologicalSorter(after).prepare()
    except CycleError as error:
        require(False, "other way back", actual=sorted({" ".join(code[i]) for i in error.args[1]}), **where)
    # The cleanup's loop calls nothing else, no release with a number either, and it can end.
    back = {}
    for i, following in ways.items():
        for to in following:
            back.setdefault(to, set()).add(i)

    def reached(i, steps):
        met, left = set(), [i]
        while left:
            new = steps.get(left.pop(), set()) - met
            met |= new
            left += new
        return met
    for i in sorted(alone):
        beyond = reached(i, ways)
        others = {" ".join(code[at]) for at in beyond & reached(i, back) if code[at][0] == "call" and (code[at][1] != "a1_release" or at in fixed)}
        require(not others, "other way back", actual=sorted(others), **where)
        require(beyond & ends, "way without an end", actual=" ".join(code[i]), **where)
        # The function only ends after it. -1 is the projection, which the entry function releases last.
        last = {" ".join(code[at]) for at in beyond - {i} if code[at][0] == "call" and OURS.fullmatch(code[at][1]) and code[at][1] not in ("a1_abandon", "a1_project")
                and (code[at][1] != "a1_release" or at in cell)}
        require(not last, "call after the cleanup", actual=sorted(last), **where)
        require(i in beyond, "cleanup without a loop", **where)
    agree(len(alone), int(first < len(code)), "releases without a number", **where)


def planned_jumps(plan, manifest, record, assembly, sites):
    if "a1" not in plan:
        return
    unit = record["owned_assembly"]["program.o"]
    helpers = {rva: name for owned in record["owned_assembly"].values() for name, (rva, _) in owned["functions"].items()}
    texts, name = {}, None
    for line in map(str.strip, assembly.splitlines()):
        if line[:-1] in unit["functions"] and line.endswith(":"):
            name = line[:-1]
            texts[name] = []
        elif line == ".seh_endproc":
            name = None
        elif name:
            texts[name].append(line)
    for name, (start, end) in sorted(unit["functions"].items()):
        if not GENERATED.fullmatch(name):
            continue
        where = dict(unit="program.o", symbol=name)
        require(name in texts, "function without its assembly", **where)
        planned = sites.get(name, dict(parameters=0, jumps=[], releases=[], calls=[], match=None))
        agree(name in manifest["jumps"], bool(planned["jumps"]), "planned jumps", **where)
        body = Body(texts[name], where)
        edges = sorted((e for e in unit["control_edges"] if start <= e["rva"] < end), key=lambda e: e["rva"])
        # Only two calls of the C library are right: memset, and in an image with a planted fault the line that it prints. They have no name here.
        # Any other keeps its name, and no edge has that. The reader has compared the targets.
        planted = plan["a1"].get("plant") is not None
        agree([rest if rest in helpers.values() or rest != CLEARS and not planted else None for word, rest in body.code if word == "call"],
              [helpers.get(e["target_rva"]) for e in edges if e["operation"] == "call"],
              "calls of the assembly", **where)
        checked_sites(name, body, planned)


# M2, B4b, ERRATUM-24. The generated frames, the fill and an assumed margin fit
# the stack that the image reserves. The reader has compared the reserve with
# the link map. This is no measured capacity: the margin is an assumption, and
# the bound holds for the depth limit that the manifest names.
def planned_reserve(plan, manifest, record):
    if "a1" not in plan:
        return None
    from a1_bundle import STACK_MARGIN
    rows = [row for row in record["ranges"] if row.get("field") == "SizeOfStackReserve"]
    require(len(rows) == 1 and rows[0]["class"] == "compared", "stack reserve row")
    stack = dict(R=rows[0]["actual"], M=STACK_MARGIN, B=manifest["B"], S_fill=manifest["S_fill"])
    require(stack["B"] + stack["S_fill"] + stack["M"] <= stack["R"], "stack reserve", **stack)
    return stack


# M2, B4a. Two checks of one plan give the same content digest. No gate reads it.
def content(record):
    omitted = ["content", "decoder_invocation"]
    # Read the JSON back first, so the digest can be taken again from the file.
    kept = json.loads(json.dumps({k: v for k, v in record.items() if k not in omitted}, allow_nan=False))
    text = json.dumps(kept, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return {"sha256": digest(text.encode("ascii")), "omitted": omitted}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("plan_sha256")
    parser.add_argument("new_workdir", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan, args.plan_sha256)
        manifest = edition(plan)
        result = decode(plan, args.new_workdir.resolve())
        planned_labels(plan, result)
        planned_frames(plan, manifest, result)
        planned_bound(plan, manifest, result)
        if "a1" in plan:
            from a1_bundle import call_sites
            outputs = json.loads(checked_file(plan["build"]))["outputs"]
            planned_jumps(plan, manifest, result, checked_file(outputs["program.s"]).decode("utf-8"),
                          call_sites(checked_file(plan["a1"]["source"])))
        stack = planned_reserve(plan, manifest, result)
        result["source_set"] = manifest
        if stack:
            result["stack"] = stack
    except GateError as error:
        result = error.record
    except Exception as error:
        result = {"status": "INCOMPLETE", "check": str(error)}
    result["plan_sha256"] = args.plan_sha256
    result["content"] = content(result)
    write_record(args.receipt, result)
    return 0 if result["status"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
