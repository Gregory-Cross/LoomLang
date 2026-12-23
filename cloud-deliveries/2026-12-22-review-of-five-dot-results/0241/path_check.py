"""PROPOSED further check, a prototype for -O0 text: is every ordered helper trace of the assembly a path of the plan?

Walks assembly and lowered code together (calls.lower_body). The state: the next instruction, small known values in
registers and stack slots, and the set of places in the lowered code that fit the trace so far. At a call the helper,
its number in r8, the cleanup flag in r9 and one frame address in rdx must fit. Each answer of the helper is followed
separately, so the condition code and the arm of an analysis are checked. At the end the returned value must fit.
Not covered: what the moves between cells copy, the pass arrays, constant tables, the helpers' bodies, r->fault tests."""
import re
import arms, calls
from check_image import Body
BOUND = 200_000
DONE, INVALID, INCOMPLETE = 6, 3, 4  # m1_status in m1_runtime.h
LAST = (1 << 64) - 1


class Refused(Exception):
    pass


class Plan:
    """The lowered code as a small machine. A place is (step, cell of the sweep or None)."""
    def __init__(self, nodes, code, top):
        self.nodes, self.code, self.top, self.at = nodes, code, top, {}
        self.join, self.arm, walked = {}, {}, []
        for p, (action, i) in enumerate(code):
            self.at.setdefault(action, p)
            if action == "select" and len(nodes[i].args) > 1:
                walked.append(i)
            elif action == "arm":
                self.arm[walked[-1], i] = p
            elif action == "join":
                self.join[walked.pop()] = p
        self.ends = {p: self.owner(p) for p, (a, i) in enumerate(code) if a == "arm" and i}
        self.bad = INVALID if top else 0

    def owner(self, p):
        return next(i for (i, _), q in self.arm.items() if q == p)

    def rest(self, places):
        """All places reachable without a call or a return."""
        found, left = set(), list(places)
        while left:
            p, cell = left.pop()
            if (p, cell) in found or type(p) is str:  # a string: only a return can follow
                continue
            found.add((p, cell))
            action, i = self.code[p]
            if action == "arm" and cell is None:  # the end of the path before it
                left.append((self.join[self.ends[p]], None) if p in self.ends else (p + 1, None))
            elif action == "sweep" and cell is None:
                left.append((p, i))
            elif (action, cell) in {("sweep", 0), ("body", None), ("join", None), ("stop", None), ("fault", None), ("cleanup_projection", None)}:
                left.append((p + 1, None))
        return found

    def call(self, places, helper, number, flag):
        """The places after each answer: {answer: places}, or a refusal."""
        after = {}
        def go(answer, p, cell=None):
            after.setdefault(answer, set()).add((p, cell))
        stop = self.at["stop"]
        for p, cell in self.rest(places):
            action, i = self.code[p]
            node = self.nodes[i] if action in ("pass", "select") else None
            if action in ("step", "open", "bind", "return", "move", "tail", "enter", "receive", "jump"):
                if (helper, number) == ("a1_" + action, i):
                    go(1, self.at["body"] if action == "jump" else p + 1)
                    go(0, "bad" if action == "receive" else stop)
            elif action == "close" and helper == "a1_close":
                go(None, p + 1)
            elif action == "release" and (helper, number, flag) == ("a1_release", i, 0):
                go(1, p + 1); go(0, "bad")
            elif action == "pass" and (helper, number) == ("definition_%d" % node.callee, i):
                go(1, p + 1); go(0, stop)
            elif action == "select" and (helper, number) == ("a1_select", i):
                paths = len(node.args) - 1
                go(-1, stop)
                for k in range(paths):
                    go(k, self.arm[i, k] + 1)
                go(paths, self.join[i] + 1 if paths else p + 1)
            elif action == "sweep" and cell and (helper, number, flag) == ("a1_release", cell - 1, 1):
                go(1, p, cell - 1); go(0, "bad")
            elif action == "abandon" and helper == "a1_abandon":
                go(None, p + 1)
            elif action == "project" and helper == "a1_project":
                go(1, p + 1); go(0, stop); go(0, "bad")
            elif action == "release_projection" and (helper, number, flag) == ("a1_release", LAST, 0):
                go(1, p + 1); go(0, "bad")
            elif action == "cleanup_projection" and (helper, number, flag) == ("a1_release", LAST, 1):
                go(1, "incomplete"); go(0, "bad")
            elif action == "stopped_project" and helper == "a1_project":
                go(1, "done"); go(0, "incomplete")
        if not after:
            raise Refused("no path of the plan has here %s %s" % (helper, number))
        return after

    def returned(self, places, value):
        ends = {"bad": self.bad, "done": DONE, "incomplete": INCOMPLETE}
        fits = {ends[p] for p, _ in places if p in ends}
        for p, _ in self.rest([x for x in places if x[0] not in ends]):
            action = self.code[p][0]
            fits |= {self.bad} if action == "fault" else {DONE if self.top else 1} if action == "finish" else {0} if action == "stopped_return" else set()
        if value not in fits:
            raise Refused("no path of the plan returns %s here" % value)


REGS = {}
for _r in "abcd":
    REGS.update({"%r" + _r + "x": _r, "%e" + _r + "x": _r, "%" + _r + "l": _r})
for _r in ("8", "9", "10", "11"):
    REGS.update({"%r" + _r + s: _r for s in ("", "d", "b")})


def stack_moves(code):
    """After the entry the stack pointer moves only in an ending: from there on nothing but such moves up to the return."""
    moves = [k for k, (word, rest) in enumerate(code) if word in ("pushq", "popq", "leave") or rest.endswith("%rsp")]
    entry = next((k for k, (word, rest) in enumerate(code) if word == "subq" and rest.endswith("%rsp")), 0)
    for k in moves:
        end = next((j for j in range(k, len(code)) if code[j][0] == "ret"), None)
        if k > entry and (end is None or any(j not in moves for j in range(k, end))):
            raise Refused("the stack pointer moves inside the body")


def walk(body, plan):
    stack_moves(body.code)
    code, seen, frames = body.code, set(), set()
    left = [(0, frozenset(), None, frozenset({(0, None)}))]  # instruction, known values, last comparison, places
    while left:
        state = left.pop()
        if state in seen:
            continue
        seen.add(state)
        if len(seen) > BOUND:
            raise Refused("CAPPED")
        i, known, flags, places = state
        if i >= len(code):
            raise Refused("end without a return")
        word, rest = code[i]
        now = dict(known)
        parts = re.split(r",\s*(?![^()]*\))", rest) if rest else []
        slot = lambda t: REGS.get(t) or (t if re.fullmatch(r"-?\d+\(%rbp\)", t) else None)
        def value(t):
            return int(t[1:]) & LAST if re.fullmatch(r"\$-?\d+", t) else now.get(slot(t))
        def put(t, v):
            if slot(t):
                now.pop(slot(t), None)
                if v is not None:
                    now[slot(t)] = v
        if word == "ret":
            plan.returned(places, now.get("a"))
            continue
        if word == "call":
            after = {1: places} if rest == "memset" else plan.call(places, rest, now.get("8"), now.get("9"))
            if rest not in ("memset", "a1_project"):
                frames.add(now.get("d"))
                if len(frames) > 1 or None in frames:
                    raise Refused("another frame address in rdx")
            for r in ("a", "c", "d", "8", "9", "10", "11"):
                now.pop(r, None)
            for answer, to in after.items():
                more = dict(now) if answer is None or rest == "memset" else dict(now, a=answer & 0xffffffff)
                left.append((i + 1, frozenset(more.items()), None, frozenset(to)))
            continue
        if word.startswith("j"):
            to, on = body.target(i), i + 1
            ways = {to} if word == "jmp" else {to, on}
            if flags is not None:
                held = {"je": flags == 0, "jne": flags != 0, "js": flags < 0, "jns": flags >= 0}.get(word)
                if held is not None:
                    ways = {to if held else on}
            left += [(w, known, flags, places) for w in ways]
            continue
        if word in ("testb", "testq", "testl"):
            v = value(parts[0]) if parts[0] == parts[1] else None
            flags = None if type(v) is not int else v & {"b": 0xff, "l": 0xffffffff, "q": LAST}[word[-1]]
        elif word == "cmpl":
            a, b = value(parts[1]), value(parts[0])
            signed = lambda v: (v & 0xffffffff) - (1 << 32 if v & 0x80000000 else 0)
            flags = signed(a) - signed(b) if type(a) is type(b) is int else None
        elif word in ("movl", "movq") and len(parts) == 2:
            v = value(parts[0])
            put(parts[1], v & 0xffffffff if word == "movl" and type(v) is int else v)
        elif word == "leaq":
            m = re.fullmatch(r"(-?\d+)\((%r\w+)\)", parts[0])
            base = now.get(slot(m[2])) if m and slot(m[2]) else None
            put(parts[1], "frame" + m[1] if m and m[2] == "%rbp" else (base + int(m[1])) & LAST if type(base) is int else None)
        elif word == "xorl" and parts[0] == parts[1]:
            put(parts[1], 0)
        elif word == "xorl" and parts[0] == "$1":
            v = value(parts[1])
            put(parts[1], v ^ 1 if type(v) is int else None)
        elif parts:
            put(parts[-1], None)  # an instruction outside this small list: nothing is known of its last operand
        left.append((i + 1, frozenset(now.items()), flags, places))
    return len(seen)


def path_check(raw, texts, where="toy"):
    """"passes", or why not. The plan's side is made by calls.lower_body, as the printer's own check has it."""
    definitions, nodes, _ = calls.lowered(raw)
    import a1_bundle
    for name in a1_bundle.generated(raw):
        f, top = (0, True) if name == "root" else (int(name.split("_")[1]), False)
        try:
            walk(Body(texts[name], dict(symbol=name)), Plan(nodes, calls.lower_body(f, definitions[f], nodes, top), top))
        except Refused as error:
            return "refused: %s: %s" % (name, error)
    return "passes"
