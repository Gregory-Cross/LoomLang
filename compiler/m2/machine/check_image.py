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


GENERATED = re.compile(r"root|definition_\d+|group_\d+")
# A call of the runtime or of the program. An image with a planted fault also prints what it sees, through the C library.
OURS = re.compile(r"a1_\w+|root|definition_\d+|group_\d+")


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
# A call that is handed over (E4) pays as a jump and releases as one. Then the
# function ends at once, without another call: its frame is gone before the driver
# of its group, group_N, calls the next definition.
STEPS = {"a1_receive", "a1_close", "a1_step", "a1_open", "a1_enter", "a1_select", "a1_match", "a1_bind", "a1_move", "a1_return"}
# The helpers whose no ends the work of the function. a1_close has no answer, and those of the two searches are numbers.
ASKED = STEPS - {"a1_close", "a1_select", "a1_match"} | {"a1_tail", "a1_jump", "a1_hand", "a1_release"}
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


ANSWER = re.compile(r"%(?:[re]ax|al|ax)$")


def silent_end(body, i, where, check, answer=None):
    """From instruction i on the function only ends: no call, no way round, and on every way this answer, or else the one that is there already."""
    seen, left, after = set(), [(i, None)], {}
    while left:
        state = left.pop()
        if state in seen:
            continue
        seen.add(state)
        i, said = state
        require(i < len(body.code), "end without a return", **where)
        word, rest = body.code[i]
        require(word != "call", check, actual=rest, **where)
        if ANSWER.search(rest) and not word.startswith(("cmp", "test", "j")):
            said = word, rest
        if word in RETURNS:
            agree(said, answer if answer is None else ("movl", "$%d, %%eax" % answer), "answer at the end", **where)
        after[i] = {body.target(i)} if word.startswith("j") else set()
        if word not in RETURNS | {"jmp"}:
            after[i].add(i + 1)
        left += [(to, said) for to in after[i]]
    try:
        TopologicalSorter(after).prepare()
    except CycleError:
        require(False, "way without an end", **where)


def checked_driver(name, body, planned):
    """A driver calls the definitions of its group and nothing else, each with the site that it is for, and only after it has found that very site
    in its variable. It says no when one says no. It says yes only when it has found 0 there, so after a yes it has to look again. Every way round
    goes through such a call. Which member of the run that variable is read from, and what the other arguments are, no check here says: a1_receive's test
    of the site and the records do."""
    where, code = body.where, body.code
    fixed_stack(body)
    # The state of a path: the next instruction, the number in r8, the last comparison with a number, the comparison that this path has met, and whether it has carried
    # the arguments of the first call into the driver's array. It does so once, and before any other call.
    seen, left, called, after, asked = set(), [(0, None, None, None, False)], set(), {}, set()
    while left:
        state = left.pop()
        if state in seen:
            continue
        seen.add(state)
        i, site, compared, met, carried = state
        require(i < len(code), "end without a return", **where)
        word, rest = code[i]
        following = []
        if word == "call":
            require(carried != (rest == "a1_carry"), "carry of a driver", actual=rest, **where)
            if rest == "a1_carry":
                require(met is None, "carry of a driver", **where)
                left.append((i + 1, None, None, None, True))
                after.setdefault(i, set()).add(i + 1)
                continue
            require(rest == "a1_lost" or GENERATED.fullmatch(rest), "call in a driver", actual=rest, **where)
            if rest != "a1_lost":
                require(site is not None, "site of a call", actual=rest, **where)
                require(met is not None and met[0] == site, "way of a driver", actual=met and met[0], expected=site, **where)
                asked.add(met[1])
                called.add((site, rest))
                yes, no = body.answers(i)
                silent_end(body, no, where, "call after a refusal", 0)
                left.append((yes, None, None, None, True))
                after[i] = set()
                continue
            silent_end(body, i + 1, where, "call after a refusal")  # its own answer is that of the helper
            after[i] = set()
            continue
        elif word.startswith("j"):
            following.append((body.target(i), site, compared, compared if word == "je" else met if word == "jmp" else None, carried))
            if word != "jmp":
                following.append((i + 1, site, compared, compared if word == "jne" else None, carried))
            if word in ("je", "jne") and compared and compared[0] == 0:
                silent_end(body, body.target(i) if word == "je" else i + 1, where, "call after the last definition", 1)
        elif word in RETURNS:
            require(carried, "carry of a driver", actual=word, **where)
            require(met is not None and met[0] == 0, "end of a driver", actual=met and met[0], expected=0, **where)
            asked.add(met[1])
        else:
            equal = re.fullmatch(r"\$(\d+), (\S+)", rest) if word == "cmpq" else None
            following.append((i + 1, number(word, rest, site), equal and (int(equal[1]), equal[2]), met, carried))
        left += following
        after.setdefault(i, set()).update(at for at, *_ in following)
    require(len(asked) == 1, "variable of a driver", actual=sorted(asked), **where)
    agree([list(x) for x in sorted(called)], sorted(planned["calls"]), "planned call sites", **where)
    try:
        TopologicalSorter(after).prepare()
    except CycleError as error:
        require(False, "other way back", actual=sorted({" ".join(code[i]) for i in error.args[1]}), **where)


def checked_sites(name, body, planned):
    """Compare the sites of one function with the program's. planned: parameters, jumps, releases, calls, and the node of the rules or None.

    A definition by rules searches at one place, and first of all: so a jump comes back to the search, and it starts with rule 0 again (S3 B05)."""
    if name.startswith("group_"):
        return checked_driver(name, body, planned)
    where, code, jumps, hands, calls = body.where, body.code, planned["jumps"], planned.get("hands", []), dict(planned["calls"])
    ends = sorted([*jumps, *hands])
    head = body.head(["a1_step"] if name == "root" else ["a1_receive"] * planned["parameters"] + ["a1_close"]) if jumps else None
    if jumps:
        first = code[body.next_call(head)][1]
        require(first in (("a1_step", "a1_open", "a1_enter") if planned["match"] is None else ("a1_match",)), "first helper at the jump head", actual=first, **where)
    fixed_stack(body)
    paid, moved, called, freed, unpaid, searched = set(), set(), set(), set(), set(), set()
    most = max((len(cells) for _, cells in planned["releases"]), default=0)
    # The state of a path: the next instruction, the number in r8, the site that has paid as a jump and waits for its transfer, the cells released since
    # then (None if the text does not tell), the site of a call that has paid and waits to be made, whether the last call may enter the head, and None
    # as long as no helper has said no. After a no it is what the function has last written as its own answer.
    # A path goes one way after a yes and another after a no. After a no the function cleans up and calls nothing else, and a definition says no too.
    # Not followed: the numbers of a1_select and a1_match, a yes before the first step or a no after the last one, and what the arguments are.
    seen, left, split = set(), [(0, None, None, None, None, False, None)], {}
    while left:
        state = left.pop()
        if state in seen:
            continue
        seen.add(state)
        i, site, jumping, cells, step, enters, no = state
        require(i < len(code), "end without a return", **where)
        word, rest = code[i]
        if i == head:
            require(enters, "way into the jump head", **where)
        if word in RETURNS:
            require(jumping is None, "end before the transfer", site=jumping, **where)
            require(step is None, "end before a paid call", site=step, **where)
            if no is not None and name != "root":
                agree(no, ("movl", "$0, %eax"), "answer at the end", **where)
            continue
        if word == "call":
            require(rest != CLEARS or not any(x[0] == "call" for x in code[:i]), "clearing of the frame", **where)
            cleans = rest in ("a1_abandon", "a1_project") or rest == "a1_release" and site in (None, -1)  # -1 is the projection
            require(no is None or cleans or not OURS.fullmatch(rest), "call after a refusal", actual=rest, **where)
            enters = rest == ("a1_step" if name == "root" else "a1_close")
            if rest in ("a1_tail", "a1_jump", "a1_hand", "a1_match") or GENERATED.fullmatch(rest):
                require(site is not None, "site of a call", actual=rest, **where)
            if rest == "a1_match":
                require(not any(x[0] == "call" and OURS.fullmatch(x[1]) and x[1] not in ("a1_receive", "a1_close") for x in code[:i]),
                        "helper before the search of the rules", **where)
                searched.add(site)
            if rest in ("a1_tail", "a1_jump", "a1_hand"):
                due = dict(a1_tail=ends, a1_jump=jumps, a1_hand=hands)[rest]
                require(site in due, "planned jump sites", actual=site, expected=due, **where)
            if rest in ("a1_jump", "a1_hand"):
                agree(jumping, site, "paid site of a jump", **where)
                moved.add(site)
                freed.add((site, cells))
            elif rest in STEPS or rest == "a1_tail" or GENERATED.fullmatch(rest):
                require(jumping is None, "step after a paid jump", actual=rest, site=jumping, **where)
            if OURS.fullmatch(rest):
                due = site if GENERATED.fullmatch(rest) else None
                if due is not None:
                    called.add((site, rest))
                if step != due:
                    unpaid.add(step if due is None else due)
                step = None
            # The cleanup, which has no number, does not need the answer of its release.
            if no is not None or rest not in ASKED and not GENERATED.fullmatch(rest) or rest == "a1_release" and site is None and jumping is None:
                left.append((i + 1, None, jumping, cells, step, enters, no and ()))
                continue
            yes, refused = body.answers(i)
            split[i] = {yes, refused}
            left.append((refused, None, None, None, None, False, ()))
            if rest == "a1_hand":
                silent_end(body, yes, where, "call after a call is handed over", 1)
                continue
            if rest == "a1_jump":
                require(body.lands(yes) == head != body.lands(refused), "way after the transfer", site=site, **where)
                split[i], jumping, cells, enters = {refused}, None, None, True
            elif rest == "a1_tail":
                paid.add(site)
                jumping, cells = site, ()
            elif rest == "a1_step":
                step = site if site in calls else None
            elif rest == "a1_release" and cells is not None:
                cells = (*cells, site) if site is not None and len(cells) < most else None
            left.append((yes, None, jumping, cells, step, enters, None))
        elif word.startswith("j"):
            for to in {body.target(i)} | ({i + 1} if word != "jmp" else set()):
                left.append((to, site, jumping, cells, step, enters, no))
        else:
            if no is not None and ANSWER.search(rest) and not word.startswith(("cmp", "test")):
                no = word, rest
            left.append((i + 1, number(word, rest, site), jumping, cells, step, enters, no))
    agree([list(x) for x in sorted(called)], planned["calls"], "planned call sites", **where)
    agree(sorted(paid), ends, "planned jump sites", **where)
    agree(sorted(moved), ends, "planned jump sites", **where)
    agree(sorted(searched), [] if planned["match"] is None else [planned["match"]], "planned search of the rules", **where)
    # The depth limit counts frames where a call pays, so the bound of the stack rests on it.
    agree(sorted(unpaid), [], "a call and its payment", **where)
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
        after[i] = split.get(i, after[i])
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
            from a1_bundle import call_sites, handed
            outputs = json.loads(checked_file(plan["build"]))["outputs"]
            planned_jumps(plan, manifest, result, checked_file(outputs["program.s"]).decode("utf-8"),
                          call_sites(checked_file(plan["a1"]["source"])))
            agree(manifest.get("hands", []), handed(checked_file(plan["a1"]["source"])), "planned calls handed over")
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
