"""Compare the reference and an A1 image while both run. Windows, development only, a fresh interpreter.

Exit 0 is agreement, 2 is incomplete, 3 is an established mismatch. Python itself exits 1 when it fails,
so 1 is no verdict. With --answer long-row exit 0 also says that the frozen row passed, and 4 is an agreement whose row did not pass.

Agreement is never the absence of a complaint. Each item of evidence() must be seen, and one that was not
seen is named in the receipt under "missing_evidence". A mismatch needs either two present bytes that
differ, or bytes that are missing after a normal end of the short side. It also needs the reference's own
exit 0: "Consume a program purchase only after exit 0" (reference/ocaml/PROGRAM-INPUT.md). One difference is
none of these: the image may stop at its own stack or memory guard, which the reference does not have. It then
writes a stop record in place of the paid one, and the run is incomplete. And an image of E4 that ends with exit 2, no output and the line
of a refusal on its error stream has refused a document that the reference ran. That is a mismatch too (E4-f).

A difference that doesn't count is still in the receipt under "first", with the reasons in "not_counted", and
is printed. If the reference had no time to end, a run with more --seconds decides it.

A long row (machine/a1_emit.py, LONG; development/long_rows.py) names its stream by digest. This is the only tool that passes one. The launcher
asks the gate first, as for each frozen row. ROW_TESTS says what a pass needs beside the agreement.
"""
import argparse, collections, contextlib, hashlib, json, math, queue, re, subprocess, sys, threading, time
from pathlib import Path
from stream_reference import reference

BLOCK = 65536
CONTEXT = 5.0     # seconds to wait for the records after a difference
EXITS = {"agreement": 0, "incomplete": 2, "established mismatch": 3}
# In a string of JSON the quotes are escaped. A program may call a choice "formed", and then ["formed",7] is that choice with its 7 alternatives.
NUMBER = re.compile(rb'(?<!"choice":)\["formed",(\d+)\]')
INTERNED = re.compile(rb'"interned":(?:true|false)')    # a definition may have this name, and a line can have it as a member
PRICED = re.compile(rb'"latest_debit":\[\d+,[1-9]')
ANALYSES = ("a3b-pair", "a4-pair")      # the profiles of E3_PROFILES that have analyses and rules
DIVISIONS = ("a4-pair",)                # and those whose division forms numbers of its own
PAIR = 3                                # the price of a tuple with two slots, in construction


def setup(m2):
    """Import a1_compare first. It takes m2/machine as a package, and the launcher takes m1's machine.py by that name."""
    global stop_record, envelopes, subject_cut, own_end, REFUSES, DEPTH, E3_PROFILES, LONG, expectations
    m1 = m2.parent / "m1"
    sys.path.insert(0, str(m2))
    from a1_compare import stop_record, envelopes, subject_cut, own_end, REFUSES
    for name in [n for n in sys.modules if n == "machine" or n.startswith("machine.")]:
        del sys.modules[name]
    sys.path[:0] = list(map(str, (m2/"machine", m1/"machine", m1/"integration")))
    import launcher, compare
    from a1_emit import DEPTH, E3_PROFILES, LONG, expectations
    return launcher, compare


def before(now, deadline):
    return now < deadline


# What a run without a frozen answer leaves out. Every other check is the same code in both modes.
UNCHECKED = (
    "the frozen stream: no output fixed in advance; the reference's output of this run stands in its place",
    "errors that both programs share beyond the ending checks, for example the same wrong result",
    "the frozen row: start, variant, observer, terminal class and control are joined to no table",
    "the frozen floors: least numbers of pool entries, owners and blocks, at the end and at each record",
)


# With a frozen plan the reference's output must be the frozen stream. The launcher binds the row and the floors, but
# this tool does not compare the run with them.
NOT_COMPARED = (
    "the frozen row's terminal class: not compared with the ending of this run",
    "the frozen floors: bound by the launcher, not compared with the counters of this run",
)


LONG_NOT_COMPARED = (
    "the counters inside the run: an image gives them once, at its end",
    "errors that the reference has itself: the row and this run have the same one",
)


class End(Exception):
    """The comparison cannot go on. This is never a verdict on the program."""


class Session:
    def __init__(self, seconds, limit, record):
        if (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0
                or type(limit) is not int or limit <= 0 or type(record) is not int or record <= 0):
            raise ValueError("positive finite seconds, bytes and record bytes required")
        self.seconds, self.limit, self.record = seconds, limit, record
        self.grace = 15         # seconds for a killed process to end
        self.patience = 25      # seconds for all workers to stop, the launcher's own cleanup included
        self.cancel = threading.Event()
        self.queues = [queue.Queue(4), queue.Queue(4)]
        self.start = time.monotonic()
        self.deadline = self.start + seconds
        self.errors = []
        self.drains = [None, None]
        self.compared = [0, 0]                       # bytes handed to the comparison
        self.tails = [bytearray(), bytearray()]      # bytes read after the last whole record
        self.until = math.inf                        # an earlier end for records()
        self.children = {}
        self.online = False     # the plan has no frozen answer; the launcher compares this with the plan

    def check(self, until=math.inf):
        if self.cancel.is_set():
            raise End("cancelled")
        if not before(time.monotonic(), min(self.deadline, until)):
            raise End("deadline")

    def fail(self, reason):
        self.errors.append(str(reason))
        self.cancel.set()

    def reader(self, pipe, side=1):
        self.drains[side] = Reader(pipe, self, side)
        return self.drains[side]

    def records(self, side):
        """Records with their LF, then the bytes after the last LF if there are any."""
        tail = self.tails[side]
        while True:
            self.check(self.until)
            try:
                block = self.queues[side].get(timeout=.02)
            except queue.Empty:
                drain = self.drains[side]
                if drain is not None and drain.begun and not drain.is_alive() and self.queues[side].empty():
                    raise End("reader stopped without an end")
                continue
            if not block:
                if tail:
                    row = bytes(tail)
                    self.compared[side] += len(row)
                    yield row
                return
            i = 0
            while i < len(block):
                j = block.find(b"\n", i)
                end = len(block) if j < 0 else j+1
                room = self.record-len(tail)
                if end-i > room:
                    tail.extend(block[i:i+room])
                    raise End("record byte limit")
                tail.extend(block[i:end])
                if j >= 0:
                    row = bytes(tail)
                    tail.clear()
                    self.compared[side] += len(row)
                    yield row
                i = end


class Reader(threading.Thread):
    def __init__(self, pipe, session, side):
        super().__init__(daemon=True)
        self.pipe, self.s, self.side = pipe, session, side
        self.failure = self.error = None
        self.eof = self.capped = self.begun = False
        self.h = hashlib.sha256()
        self.n = self.lines = 0

    def start(self):
        super().start()
        self.begun = True       # before this, is_alive() is false for a reader that has not started

    @property
    def binding(self):
        return dict(bytes=self.n, sha256=self.h.hexdigest(), records=self.lines)

    def run(self):
        try:
            while True:
                self.s.check()
                data = self.pipe.read(min(BLOCK, self.s.limit-self.n+1))
                if not isinstance(data, bytes):
                    raise End("lost pipe")
                self.n += len(data)
                self.h.update(data)
                self.lines += data.count(b"\n")
                if self.n > self.s.limit:
                    self.capped = True
                    raise End("stdout byte limit")
                while True:
                    self.s.check()
                    try:
                        self.s.queues[self.side].put(data, timeout=.02)
                        break
                    except queue.Full:
                        pass
                if not data:
                    self.eof = True
                    return
        except BaseException as e:
            self.error = f"{type(e).__name__}: {e}"
            self.s.fail(self.error)
            from image import GateError
            self.failure = GateError("CAPPED" if self.capped else "INCOMPLETE",
                                     "stream reader", detail=self.error)


class Feeder(threading.Thread):
    """Write the start to the reference's standard input and close it. That the reference read it all is shown by its exit 0."""
    def __init__(self, pipe, data):
        super().__init__(daemon=True)
        self.pipe, self.data, self.sent, self.error = pipe, data, 0, None

    def run(self):
        try:
            with self.pipe:
                while self.sent < len(self.data):
                    self.sent += self.pipe.write(self.data[self.sent:self.sent+BLOCK])
        except (OSError, ValueError) as e:      # the reference has ended; its own exit says why
            self.error = f"{type(e).__name__}: {e}"


def formed(record):
    """Did this event form a value? From E3 on exactly the paid formations have a price in construction."""
    return record["kind"] == "private-event" and record["phase"] == "Commit" and int(record["latest_debit"][1]) > 0


class Names:
    """The names of the values that a run of E3 or E4 forms. The k-th formation gives ["formed",k], in its Stage and in its Commit. No line knows a
    number that is not given yet, and none has a member `interned`. The formations are counted by their prices, not by their names, so
    this finds a fault that both programs share.
    A division of E4 forms the quotient, the remainder and their pair, in this order. It pays for the pair and for each digit of the two. A
    division by zero pays for the pair alone and forms no number, so its slots have older names."""
    def __init__(self, divisions=False):
        self.given = 0
        self.divisions = divisions

    def divided(self, item):
        """The same for a paid division. What it says of its two numbers must be what it paid for."""
        digits = int(item["latest_debit"][1])-PAIR
        parts = 2 if digits else 0
        new = [["formed", self.given+k] for k in range(1, parts+2)]
        self.given += parts+1
        shown = [f.get("publication", f) for f in item["fragments"] if f["phase"] in ("Stage", "Commit")]
        for one in shown:
            made = one.get("natural_stages", [])
            names = [n["reference"] for n in made]+[one.get("reference")]
            if len(shown) != 2 or names != new:
                return f"a division for {digits+PAIR} gives the names {names} up to formation {self.given}"
            if [n["role"] for n in made] != ["quotient", "remainder"][:parts] or sum(len(n["binary_digits"]) for n in made) != digits:
                return f"a division for {digits+PAIR} with other numbers than it paid for"
            if len(one["slots"]) != 2 or (one["slots"] != new[:2] if parts else any(slot in new for slot in one["slots"])):
                return f"a division for {digits+PAIR} whose pair has the slots {one['slots']}"
        return None

    def take(self, row):
        """The reason why this record cannot stand here, or None."""
        if PRICED.search(row):
            item = json.loads(row)
            if formed(item) and self.divisions and item["event"] == "divmod":
                fault = self.divided(item)
                if fault:
                    return fault
            elif formed(item):
                self.given += 1
                shown = [f.get("publication", f).get("reference") for f in item["fragments"] if f["phase"] in ("Stage", "Commit")]
                if shown != [["formed", self.given]] * 2:
                    return f"formation {self.given} gives the names {shown}"
        most = max(map(int, NUMBER.findall(row)), default=0)
        if most > self.given:
            return f"number {most} after {self.given} formations"
        return "a member interned" if INTERNED.search(row) else None


class RecordNumber(str):
    """Keep decimal text for comparisons without accepting it as a purchase label."""


def unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate member")
        result[key] = value
    return result


class Ending:
    """The order that a stream must have: events, one projection, one reader line if the start has a reading,
    and nothing more. After a stop no event may follow. In E3 a paid event may have lines of lets and analyses after it, and
    those have no debit: `last` is the last event. A call of a definition by rules has the line of their search next, also if there was no
    work for the call. An analysis is open from its enter line to its selection. After a stop each
    open one has its cut, the innermost first, and `open` has the enter lines that still wait for theirs.
    In E3 a schedule can stop a run after a paid event, and then the event has its commit and the stop. No run commits the event that its
    schedule names and goes on. A call that no head of its rules matches
    ends the run in a failure: nothing but the projection comes after its search, and an open subject has no cut. A start with one fault has
    a report as its only record. Such a stream is in order, and it is no result."""
    def __init__(self, start, observer):
        self.names = {k: start[k] for k in ("batch", "start", "reading") if k in start}
        self.names["observer"] = observer
        self.due = ["public-projection"] + ["check-reader"]*("reading" in start)
        self.events = 0
        self.stop = self.projected = self.failed = self.reported = False
        self.lets = start["context"]["descriptors"]["profile"] in E3_PROFILES
        self.analyses = start["context"]["descriptors"]["profile"] in ANALYSES
        self.schedule = start["context"].get("schedule")
        self.open = []
        self.last = None
        self.selection = [str(x) for x in start.get("selection", ())]
        self.picked = b""    # the paid event that the start selects, once it has come. The end of a linked-exact run names what it cost
        self.called = False  # must the next record be the search of the rules that the last one has called?
        self.formed = Names(start["context"]["descriptors"]["profile"] in DIVISIONS) if self.lets else None

    @staticmethod
    def searches(call):
        """Every record of the profile with rules names the definitions that have some. After a paid call of one of them comes the search, and
        after a call without work the line that there was none. Any other stop has neither."""
        return call["source"]["target"] in call["start_context"].get("meaning_manifest", {}).get("head_coverage", {}) and ("stop" not in call["terminal"] or call["phase"] == "WorkCheck")

    def scheduled(self, item):
        """Is this the paid event after which the start's own schedule stops the run? Its stop must name this event too."""
        stop = item["terminal"]["stop"]
        return (self.lets and self.chosen(item) and self.schedule["after"] == stop.get("after") == "commit" and self.schedule["cause"] == stop["cause"]
                and all(stop[k] == item[k] for k in ("site", "definition", "occurrence", "visit")) and stop["committed_prefix"] == item["committed_prefix_after"])

    def chosen(self, item):
        """Is this the event that the start's own schedule names?"""
        at = self.schedule
        return type(at) is dict and list(map(str, at["selection"])) == [item[k] for k in ("definition", "occurrence", "visit")]

    def take(self, row):
        """The reason why this record cannot stand here, or None."""
        return self.place(row) or (self.formed.take(row) if self.formed else None)

    def place(self, row):
        """The same without the names of formed values."""
        if not row.endswith(b"\n"):
            return "record without LF"
        try:
            if self.lets:
                if row.endswith(b"\r\n"):
                    return "record with CR LF"
                item = json.loads(row.decode("utf-8"), parse_int=RecordNumber,
                                  object_pairs_hook=unique_members)
                if (any(type(item.get(k)) is not str or item[k] != v for k, v in self.names.items())
                        or ("reading" in item) != ("reading" in self.names)):
                    return "record of another purchase"
            else:
                item = json.loads(row, parse_int=str)
            kind = item["kind"]
            called, self.called = self.called, self.analyses and kind == "private-event" and item["event"] == "call" and self.searches(item)
            if called and item.get("transition") != "rule-selection":
                return "a call without the selection of its rules"
            if kind == "private-event":
                if self.projected:
                    return "event after the projection"
                if self.stop:
                    return "event after a stop"
                if self.failed or self.reported:
                    return "event after a failure or a report"
                if set(item["terminal"]) not in ({"commit"}, {"stop"}) and not (set(item["terminal"]) == {"commit", "stop"} and self.scheduled(item)):
                    return "event without one commit or stop"
                if set(item["terminal"]) == {"commit"} and self.chosen(item):
                    return "a commit without the stop that the schedule gives it"
                self.stop = "stop" in item["terminal"]
                self.events += 1
                self.last = row
                if "commit" in item["terminal"] and [item[k] for k in ("definition", "occurrence", "visit")] == self.selection:
                    self.picked = row
                return None
            if kind == "private-structure" and self.lets and self.events:
                step = item["transition"]
                if step == "analysis-subject-cut" and self.analyses:
                    if self.projected or not self.stop or not self.open:
                        return "a cut without a stop or an open subject"
                    if item != subject_cut(*(json.loads(x, parse_int=str) for x in (self.open.pop(), self.last))):
                        return "a cut that its analysis and the stop don't give"
                    return None
                if step == "rule-selection" and self.analyses:
                    call = json.loads(self.last, parse_int=str)
                    if not called or any(item[k] != call[k] for k in ("site", "activation", "visit")) or item["target"] != call["source"]["target"] or item["committed_prefix"] != call["committed_prefix_after"]:
                        return "a selection of rules that doesn't follow its call"
                    if item["selection"] == "unmatched" and not self.stop and call["start_context"]["meaning_manifest"]["head_coverage"][item["target"]] != "all-variable-head":
                        self.failed, self.open = True, []
                        return None
                    if item["selection"] != ("unreached" if self.stop else "matched"):
                        return "a selection of rules that its call doesn't give"
                    return None
                if self.projected or self.stop or self.failed:
                    return "a structure after the projection or a stop"
                if step == "analysis-enter" and self.analyses:
                    self.open.append(row)
                elif step == "analysis-select" and self.analyses:
                    enter = json.loads(self.open.pop(), parse_int=str) if self.open else {}
                    if any(item[k] != enter.get(k) for k in ("site", "activation", "visit")):
                        return "a selection of an analysis that isn't the innermost"
                elif step != "let-extension":
                    return "unknown structure"
                return None
            if kind == "pre-entry" and not self.events and not self.reported:
                if any(item.get(k) != v for k, v in self.names.items()) or ("reading" in item) != ("reading" in self.names):
                    return "record of another purchase"
                if type(item["report"]) is not dict:
                    return "a report without its fault"
                self.reported = True
                return None
            if self.reported:
                return "record after a report"
            if not self.events:
                return "no event before "+str(kind)
            if self.open:
                return "an open subject before "+str(kind)
            if not self.due:
                return "record after the final record"
            if kind != self.due[0]:
                return f"{kind} in place of {self.due[0]}"
            if any(item.get(k) != v for k, v in self.names.items()) or ("reading" in item) != ("reading" in self.names):
                return "record of another purchase"
            if kind == "public-projection":
                ends = {"result", "stop", *(["failure"] if self.lets else [])} & set(item["projection"])
                if len(ends) != 1 or (ends == {"failure"}) != self.failed:
                    return "projection without one result or stop"
                if self.stop and ends != {"stop"}:
                    return "result after a stop"
                self.stop, self.projected = ends == {"stop"}, True
            self.due.pop(0)
            return None
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as error:
            return f"unreadable record: {type(error).__name__}"

    @property
    def complete(self):
        return self.reported or self.projected and not self.due

    @property
    def result(self):
        """Has the stream ended in a result? Only this can be agreement: a stop, a failure or a report is none."""
        return self.complete and not (self.stop or self.failed or self.reported)


def where(left, right):
    """The first place where two unequal rows part, and the side that has no byte there (None if both have one)."""
    left, right = left or b"", right or b""
    n = min(len(left), len(right))
    if left[:n] == right[:n]:
        return n, int(len(right) < len(left))
    return next(i for i in range(n) if left[i] != right[i]), None


def guard_stop(previous, paid, row):
    """Is the image's row the stop record of a guard, in place of this paid row of the reference?

    The cause, or None for any other row, or "undecided" if the reference's row is not whole. A row that was
    cut off counts as a stop record as long as its bytes are those of one.
    """
    if not paid.endswith(b"\n"):
        return "undecided"
    try:
        latest = json.loads(previous)["latest_debit"] if previous else [0, 0]
        event = json.loads(paid)
        for cause in ("stack guard", "memory guard"):
            if cause == "stack guard" and (event["event"] != "call" or event["activation"] < DEPTH):
                continue        # each open frame has its own activation, so N frames need N of them. main takes N from the image's manifest
            if stop_record(event, latest, cause).startswith(row):
                return cause
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError):
        pass
    return None


def after_guard(paid, stopped, opened, rows, picked=b""):
    """May these image rows follow a guard's stop record? Only the cuts of the open subjects, a stopped projection and the reader line may. In E4
    these bytes are fixed, and the last row may be cut off (E4-e)."""
    try:
        if json.loads(paid)["start_context"]["descriptors"]["profile"] in DIVISIONS:
            return not rows or own_end(b"".join([*opened, picked]), json.loads(stopped)).startswith(b"".join(rows))
        rows = [row for row in rows if row.endswith(b"\n")]
        end = envelopes([row[:-1] for row in rows], json.loads(paid), [subject_cut(json.loads(enter), json.loads(stopped)) for enter in reversed(opened)] if rows else ())
        return end["projection"] is None or end["projection"].get("stop") == {"cause": json.loads(stopped)["terminal"]["stop"]["cause"]} and "result" not in end["projection"]
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return False


def compare_rows(s, result, ending, ended):
    """Compare record by record. Return True when both streams have ended equal.

    result["first"] keeps a difference, with up to two records on each side of it.
    ended(side) waits until a side has finished, and says whether it ended normally.
    """
    streams = [s.records(k) for k in (0, 1)]
    previous = collections.deque(maxlen=2)
    index = offset = 0
    rows = [None, None]

    def part(pair):
        pos, short = where(*pair)
        windows = [list(previous)+[row] for row in pair]
        result["first"] = dict(index=index, byte=offset+pos, window_start=index-len(previous),
                               kind="bytes differ" if short is None else "bytes missing",
                               short_side=None if short is None else ("reference", "image")[short],
                               short_side_ended=None, image_guard=None if short is not None else "undecided")
        if short is None:
            result["first"]["image_guard"] = guard_stop(ending.last, *pair)
        return short, windows

    def keep(windows):
        result["first"]["hex"] = [[None if row is None else row.hex() for row in w] for w in windows]

    while True:
        rows = [None, None]
        try:
            s.check()
            for k in (0, 1):
                rows[k] = next(streams[k], None)
        except End:
            # Bytes that are already here can still differ. Bytes that are not here say nothing.
            pair = [rows[k] if rows[k] is not None else bytes(s.tails[k]) for k in (0, 1)]
            if all(pair) and pair[0] != pair[1] and where(*pair)[1] is None:
                keep(part(pair)[1])
            elif any(pair):
                result["partial"] = dict(index=index, byte=offset, hex=[x.hex() for x in pair])
            raise
        left, right = rows
        if left != right:
            short, windows = part(rows)
            keep(windows)
            try:
                if short is not None:
                    result["first"]["short_side_ended"] = False
                    if not ended(short):
                        raise End("the short side did not end normally")
                    result["first"]["short_side_ended"] = True
                s.until = time.monotonic()+CONTEXT
                if result["first"]["image_guard"]:
                    # The cuts of open subjects, a projection, a reader line and nothing more may follow a guard. See one record beyond them.
                    windows[1].extend(next(streams[1], None) for _ in range(3+len(ending.open)))
                    windows[0].extend(next(streams[0], None) for _ in range(2))
                else:
                    for _ in range(2):
                        for w, it in zip(windows, streams):
                            w.append(next(it, None))
            finally:
                keep(windows)
                late = [row for row in windows[1][len(previous)+1:] if row]
                if result["first"]["image_guard"] in ("stack guard", "memory guard") and not after_guard(left, windows[1][len(previous)], ending.open, late, ending.picked):
                    result["first"]["image_guard"] = None
            return False
        if left is None:
            if not ending.complete:
                raise End("the stream ends before its final record")
            return True
        fault = ending.take(left)
        if fault:
            # Both sides hold this record, so it is no difference between them.
            result["malformed"] = dict(reason=fault, index=index, byte=offset, hex=left.hex())
            raise End("malformed stream: "+fault)
        previous.append(left)
        offset += len(left)
        index += 1


def live_object(mod, r):
    """The one live line of this launch, or an exception."""
    state = r["capture"]
    raw = bytes.fromhex(r["live"]["hex"])
    if (not state["eof_before_deadline"] or not state["eof"] or state["overflow"] or r["live"]["error"]
            or not mod._matches_bytes(raw, r["live"]) or not 0 < len(raw) == state["live_bytes"] <= mod.LIMIT
            or raw.count(b"\n") != 1 or not raw.endswith(b"\n") or b"\r" in raw):
        raise End("live line")
    return mod._live_object(raw[:-1])


def live_whole(mod, r, subject, observer, out):
    v = live_object(mod, r)
    fields = set(mod.COUNTERS) | {"phase", "status", "edition", "observer", "subject", "challenge",
                                  "evidence", "records_published", "stdout_transport"}
    return (set(v) == fields and v["edition"] == "M2-live-2" and v["phase"] == "decoded"
            and v["status"] == "done" and v["evidence"] == v["stdout_transport"] == "ok"
            and v["observer"] == observer and v["subject"] == subject
            and v["challenge"] == r["capture"]["challenge"] == r["environment"]["LOOM_M2_CHALLENGE"]
            and bool(re.fullmatch("[0-9a-f]{32}", v["challenge"]))
            and all(type(v[k]) is int and 0 <= v[k] <= mod.MAX for k in (*mod.COUNTERS, "records_published"))
            and v["stdout_bytes"] == out["bytes"] and v["records_published"] == out["records"])


def zero(*codes):
    return all(type(c) is int and c == 0 for c in codes)


def finished(worker):
    return worker is not None and worker.ident is not None and not worker.is_alive()


REFERENCE_END = ("reference stdout read to its end", "reference stderr read to its end",
                 "reference stderr empty", "reference exit 0")
IMAGE_END = ("image launch attested", "image is one process", "image took the whole input",
             "image stdout read to its end", "image stderr read to its end", "image stderr empty",
             "image exit 0", "image ended in time and was not killed", "image workers finished",
             "image live line whole")


def is_frozen(drain, expected):
    return all(drain.binding[k] == expected[k] for k in ("bytes", "sha256"))


def evidence(s, mod, child, feeder, diagnostic, launch, image, plan, observer, state, expected):
    """Everything that agreement claims, each as one test of something seen. A test that cannot run is not passed."""
    ref, img = s.drains
    tests = {
        "reference was sent the whole input": lambda: (finished(feeder) and feeder.error is None
                                                       and feeder.sent == len(feeder.data)),
        "reference stdout read to its end": lambda: ref.eof and not ref.failure and finished(ref),
        "reference stderr read to its end": lambda: diagnostic.eof and not diagnostic.failure and finished(diagnostic),
        "reference stderr empty": lambda: diagnostic is not None and not diagnostic.data,
        "reference exit 0": lambda: zero(child.poll()),
        "image launch attested": lambda: (finished(launch) and image["status"] == "ATTESTED"
                                          and not image.get("failures") and image["input_released"] is True),
        "image is one process": lambda: (image["process"] == image["loaded"]["process"]
                                         == image["completed_process"]),
        "image took the whole input": lambda: (image["actual_child_stdin"] ==
                                               dict(image["offered_wire"], EOF=True, final=True)),
        "image stdout read to its end": lambda: (
            img.eof and not img.failure and finished(img) and image["stdout"]["final"] is True
            and all(image["stdout"][k] == v for k, v in img.binding.items())),
        "image stderr read to its end": lambda: image["stderr"]["final"] is True,
        "image stderr empty": lambda: zero(image["stderr"]["bytes"]),
        "image exit 0": lambda: zero(image["exit"], image["terminal_exit"], image["capture"]["exit"]),
        "image ended in time and was not killed": lambda: mod._unchecked(image["capture"]) is None,
        "image workers finished": lambda: image["worker_stopped"] == dict.fromkeys(
            ("ready", "stdin", "stdout", "stderr"), True),
        "image live line whole": lambda: live_whole(mod, image, plan["subject"]["sha256"], observer, img.binding),
        "nothing held": lambda: (zero(live_object(mod, image)["held_before_close"])
                                 and mod._first_identity(live_object(mod, image)) is None),
        "every byte read was compared": lambda: s.compared == [ref.n, img.n],
        "both outputs equal": lambda: ref.binding == img.binding,
        "streams ended together after the final record": lambda: state["together"] is True,
        "ended with a result, not a stop": lambda: state["ending"].result,
        "no error and no limit reached": lambda: not s.errors and not s.cancel.is_set(),
        "within the time limit": lambda: before(time.monotonic(), s.deadline),
    }
    if expected is not None:
        tests["reference output is the frozen stream"] = lambda: ref.eof and is_frozen(ref, expected)
    seen = {}
    for name, test in tests.items():
        try:
            seen[name] = test() is True
        except Exception:
            seen[name] = False
    return seen


def clean_up(s, launcher, child, diagnostic, workers, result):
    """End everything. No step depends on the success of another. True only if all of it is seen to be over."""
    problems = result["cleanup"] = []
    def attempt(name, step, *args):
        try:
            return step(*args)
        except BaseException as error:
            problems.append(f"{name}: {type(error).__name__}: {error}")

    def stop(name, process):
        """Say whether this ended the process. kill() gives exit 1; any other exit is the process's own."""
        if attempt("poll "+name, process.poll) is not None:
            return False
        attempt("kill "+name, process.kill)
        attempt("wait for "+name, process.wait, s.grace)
        return process.returncode in (None, 1)

    def join(names):
        limit = time.monotonic()+s.patience
        for name in names:
            if name in workers:
                attempt("join "+name, workers[name].join, max(0, limit-time.monotonic()))

    s.cancel.set()
    result["reference_ended_by_tool"] = child is not None and stop("reference", child)
    # The launcher ends its own child. Do it here only if the launcher is stuck: when its child does not die,
    # live_channel closes a pipe that its thread still reads, and that waits for the child.
    join(("image launch", "reference stdin", "reference stdout", "reference stderr", "reference rest"))
    image = s.children.get("image")
    if image is not None and attempt("poll image", image.poll) is None:
        stop("image", image)
        join(("image launch",))
    result["workers_running"] = [name for name, t in workers.items() if t.is_alive()]
    if child is not None:
        for name in ("stdout", "stderr"):
            readers = ("reference "+name, "reference rest") if name == "stdout" else ("reference "+name,)
            if any(k in result["workers_running"] for k in readers):
                problems.append(f"reference {name}: left open, its reader still runs")
            else:
                attempt("close reference "+name, getattr(child, name).close)
    # A process without an observed exit may still run. Name it by its PID and creation time.
    result["unconfirmed"] = []
    for name, process in (("reference", child), ("image", image)):
        if process is not None and process.returncode is None:
            result["unconfirmed"].append(dict(side=name, pid=process.pid,
                                              process=attempt("identify "+name, launcher.process_identity, process)))
    return not problems and not result["workers_running"] and not result["unconfirmed"]


def own_exit(s, child, workers, decides):
    """After a difference, let the reference end by itself: only its own exit 0 lets the difference count.

    It ends only if somebody reads the rest of its output, which is not kept. Its reader does that while it lives.
    After an error or a limit this function reads. If the exit decides the verdict, the time is what is left until
    the deadline, and at least CONTEXT seconds, also past the deadline.
    """
    def rest():
        try:
            while child.stdout.read(BLOCK):
                pass
        except (OSError, ValueError):
            pass

    until = time.monotonic()+CONTEXT
    if decides:
        until = max(until, s.deadline)
    while child.poll() is None and before(time.monotonic(), until):
        if workers["reference stdout"].is_alive():
            try:
                s.queues[0].get(timeout=.002)
                continue
            except queue.Empty:
                pass
        elif "reference rest" not in workers:
            thread = threading.Thread(target=rest, daemon=True)
            thread.start()
            workers["reference rest"] = thread
        time.sleep(.002)


def follows_frozen(launcher, expected, first):
    """Does the image have the frozen stream's bytes where the two outputs part? Then the reference is wrong there."""
    try:
        left, right = (b"" if w[first["index"]-first["window_start"]] is None else
                       bytes.fromhex(w[first["index"]-first["window_start"]]) for w in first["hex"])
        frozen = launcher.checked_file(expected)
        start = first["byte"]-where(left, right)[0]
        if first["short_side"] == "image":
            return frozen[start:] == right
        return frozen[start:start+len(right)] == right
    except Exception:
        return False


def refused(mod, start, first, image, drain):
    """Has an image of E4 refused the document? It says so with exit 2, no output and a line of REFUSES on its error stream. Without that line it has only broken off (E4-e)."""
    try:
        return (start["context"]["descriptors"]["profile"] in DIVISIONS and first["short_side"] == "image" and drain.eof and drain.n == 0
                and image["exit"] == image["terminal_exit"] == image["capture"]["exit"] == 2 and image["stderr"]["final"] is True and REFUSES.search(bytes.fromhex(image["stderr"]["hex"])) is not None
                and mod._unchecked(image["capture"]) is None)
    except (KeyError, TypeError, AttributeError):
        return False


def not_counted(first, checked, own_zero, right, other=False, refusal=False):
    """The reasons why this difference is no mismatch. Without any it is one."""
    short = first["kind"] == "bytes missing"
    reasons = (
        (not checked, "the image was not checked before its input was released"),
        (not own_zero, "the reference did not end by itself with exit 0"),
        (right, "the image follows the frozen stream here"),
        (other, "the reference did not give the whole stream that the long row names"),
        (not short and first["image_guard"] is not None, "the image stopped at its own guard, or the reference's record is cut"),
        (short and first["short_side_ended"] is not True and not refusal, "the short side did not end normally"))
    return [text for holds, text in reasons if holds]


ROW_TESTS = {
    "agreement of this run": lambda mod, row, r: r["conclusion"] == "agreement" and not r["missing_evidence"],
    "both outputs are the row's stream": lambda mod, row, r: all({k: t[k] for k in ("bytes", "sha256", "records")} == row["stream"] and t["eof"] for t in r["streams"]) and len(r["streams"]) == 2,
    "the row's evaluator": lambda mod, row, r: r["reference"]["executable"]["sha256"] == row["rests_on"]["evaluator"],
    "released by the gate": lambda mod, row, r: r["image"]["gate"]["decision"] == "released" and r["image"]["gate"]["frame"] == {k: row["emitted_offer"][k] for k in ("bytes", "sha256")},
    "the row's account exactly": lambda mod, row, r: all(live_object(mod, r["image"])[k] == n for k, n in {**row["account"], **row["account"]["raw_S2"]}.items() if k in mod.COUNTERS),
}


def row_tests(mod, row, receipt):
    """What a pass of a long row needs, each test by its name. One that can't run is not passed."""
    seen = {}
    for name, test in ROW_TESTS.items():
        try:
            seen[name] = test(mod, row, receipt) is True
        except Exception:
            seen[name] = False
    return seen


def execute(launcher, mod, plan, static, raw, observer, root, argv, env, seconds, limit, record, online=False):
    s = Session(seconds, limit, record)
    s.online = online
    result = dict(seconds=seconds, bytes_per_stdout=limit, record_bytes=record, first=None)
    image, workers, seen = {}, {}, {}
    child = diagnostic = None
    state = dict(together=False, ending=None)
    # Only the named development mode is without a frozen stream. The launcher checks that mode against the plan.
    expected = plan["a1"]["expected"] if "a1" in plan and not online else None

    def launch():
        try:
            image.update(launcher.run(plan, static, raw, observer, root/"image", stream=s))
            if image.get("status") != "ATTESTED" or image.get("failures"):
                s.fail("image launch or capture")
        except BaseException as e:
            s.fail(repr(e))

    def look():
        return evidence(s, mod, child, workers.get("reference stdin"), diagnostic, workers.get("image launch"), image, plan, observer, state, expected)

    def ended(side):
        names = ("reference stdout", "reference stderr") if side == 0 else ("image launch",)
        while any(workers[k].is_alive() for k in names) or (side == 0 and child.poll() is None):
            s.check()
            time.sleep(.002)
        now = look()
        return all(now[name] for name in (IMAGE_END if side else REFERENCE_END))

    try:
        state["ending"] = Ending(json.loads(raw, parse_int=str), observer)
        child = subprocess.Popen(argv, cwd=root, env=env, stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
        diagnostic = launcher.Drainer(child.stderr, limit=min(launcher.LIMIT, limit))
        for name, t in (("reference stdin", Feeder(child.stdin, raw)),
                        ("reference stdout", s.reader(child.stdout, 0)), ("reference stderr", diagnostic),
                        ("image launch", threading.Thread(target=launch, daemon=True))):
            t.start()
            workers[name] = t
        result["reference_process"] = launcher.process_identity(child)
        state["together"] = compare_rows(s, result, state["ending"], ended)
        if state["together"]:
            while any(t.is_alive() for t in workers.values()) or child.poll() is None:
                s.check()
                time.sleep(.002)
    except Exception as e:
        s.fail(repr(e))
    finally:
        try:
            if result["first"]:
                own_exit(s, child, workers, result["first"]["image_guard"] is None)
        except Exception as e:
            s.fail(repr(e))
        finally:
            seen = look()
            seen["cleanup complete"] = clean_up(s, launcher, child, diagnostic, workers, result)

    missing = [name for name, ok in seen.items() if not ok]
    verdict = "incomplete"
    first = result["first"]
    if first:
        # Bytes count against the image only if they come from the image that the launcher checked.
        checked = image.get("input_released") is True and "verified-mapped-image" in image.get("events", ())
        # Our kill gives exit 1, so 0 is the reference's own.
        own_zero = child is not None and zero(child.returncode)
        # A long row has no bytes to look at. So a difference counts only if the reference gave the row's whole stream.
        long = expected is not None and plan["a1"].get("answer") == LONG
        right = first["image_follows_frozen"] = expected is not None and not long and follows_frozen(launcher, expected, first)
        first["not_counted"] = not_counted(first, checked, own_zero, right, long and not (s.drains[0].eof and is_frozen(s.drains[0], expected)),
                                           refused(mod, json.loads(raw, parse_int=str), first, image, s.drains[1]))
        if not first["not_counted"]:
            verdict = "established mismatch"
    elif not missing:
        verdict = "agreement"
    diagnostics = bytes(diagnostic.data) if diagnostic else b""
    result.update(
        comparison=verdict, conclusion=verdict, evidence=seen, missing_evidence=missing,
        ended_in_a_stop=state["ending"].stop if state["ending"] else None,
        frozen_stream=None if expected is None else dict(
            expected={k: expected[k] for k in ("bytes", "sha256")},
            reference_equal=is_frozen(s.drains[0], expected) if s.drains[0] and s.drains[0].eof else None),
        reference_exit=child.returncode if child is not None else None,
        reference_stderr=dict(bytes=len(diagnostics), first_4096=diagnostics[:4096].hex()),
        streams=[dict(t.binding, eof=t.eof, error=t.error) if t else None for t in s.drains],
        image=image, errors=s.errors, elapsed=time.monotonic()-s.start)
    return result


@contextlib.contextmanager
def held_files(launcher, bindings, argv):
    """Keep the evaluator and its DLLs unchanged from this check until the reference has ended."""
    root = Path(bindings["toolchain_root"])
    items = [dict(bindings["executable"], path=argv[0])]
    items += [dict(entry, path=str(root/entry["path"])) for entry in bindings["runtime_dlls"]]
    with contextlib.ExitStack() as stack:
        for item in items:
            stack.enter_context(launcher.locked_image(item))
        yield


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("plan", "comparison", "build", "reference-build", "offer", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    for name in ("plan-sha256", "comparison-sha256"):
        parser.add_argument("--"+name, required=True)
    parser.add_argument("--answer", choices=("frozen", "online-reference", "long-row"), required=True,
                        help="online-reference: a development plan for a start without a frozen answer; long-row: a frozen row that names its stream by digest")
    parser.add_argument("--observer", choices=("ordinary", "linked-exact"), required=True)
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--bytes", type=int, required=True)
    parser.add_argument("--record-bytes", type=int, required=True, help="includes LF")
    a = parser.parse_args()
    Session(a.seconds, a.bytes, a.record_bytes)
    root = a.out.resolve()
    root.mkdir(parents=True, exist_ok=False)
    receipt = dict(conclusion="incomplete", comparison="harness failure", seconds=a.seconds,
                   bytes_per_stdout=a.bytes, record_bytes=a.record_bytes, observer=a.observer,
                   plan_sha256=a.plan_sha256, comparison_sha256=a.comparison_sha256,
                   answer=a.answer, frozen_row_pass=False,
                   claim="development comparison of this one run; no frozen row passes by it")
    online, long = a.answer == "online-reference", a.answer == "long-row"
    receipt["unchecked"] = UNCHECKED if online else LONG_NOT_COMPARED if long else NOT_COMPARED
    try:
        launcher, mod = setup(Path(__file__).resolve().parents[1])
        plan = launcher.read_plan(a.plan, a.plan_sha256)
        if plan["input_transport"] != "M2-offer-1" or plan["a1"]["plant"] is not None:
            raise ValueError("requires unplanted A1 plan")
        from production_profile import online as planned
        if planned(plan) is not online or (plan["a1"].get("answer") == LONG) is not long:
            raise ValueError("the plan and --answer name different modes")
        if a.build.resolve(strict=True) != Path(plan["build"]["path"]).resolve(strict=True):
            raise ValueError("selected build")
        launcher.checked_file(plan["build"])
        static_bytes = launcher.blob(a.comparison, 8_000_000)
        if launcher.digest(static_bytes) != a.comparison_sha256:
            raise ValueError("static comparison binding")
        static = launcher.read_json(static_bytes)
        if static["plan_sha256"] != a.plan_sha256 or static["status"] != "MATCH":
            raise ValueError("static plan gate")
        global DEPTH
        DEPTH = static["source_set"]["stack"]["D"]      # the launcher compares source_set with the manifest that it makes itself
        raw = launcher.blob(a.offer, 8_000_000)
        launcher.prepared_input(plan, raw, a.observer)
        with reference(a.reference_build, root, raw, a.observer) as (argv, env, bindings), \
                held_files(launcher, bindings, argv):
            receipt["reference"] = bindings
            receipt.update(execute(launcher, mod, plan, static, raw, a.observer, root,
                                   argv, env, a.seconds, a.bytes, a.record_bytes, online))
        if long:
            receipt["row_tests"] = row_tests(mod, expectations(plan["a1"], launcher.checked_file)[0], receipt)
            receipt.update(frozen_row_pass=all(receipt["row_tests"].values()), claim="one run of one long row; frozen_row_pass says whether the row passed")
    except Exception as e:
        # Also a failure on the way out, after a verdict. Agreement does not outlive it.
        receipt["failure"] = repr(e)
        if receipt["conclusion"] == "agreement":
            receipt.update(conclusion="incomplete", comparison="incomplete")
        receipt["frozen_row_pass"] = False
    with (root/"receipt.json").open("x", encoding="utf8") as f:
        json.dump(receipt, f, indent=2)
    print(receipt["conclusion"])
    first = receipt.get("first")
    if first and first["not_counted"]:
        print(f"the outputs differ at record {first['index']}, byte {first['byte']}, not counted: "+"; ".join(first["not_counted"]))
    if long and receipt["conclusion"] == "agreement" and not receipt["frozen_row_pass"]:
        print("the row did not pass: "+"; ".join(name for name, ok in receipt["row_tests"].items() if not ok))
        return 4
    return EXITS[receipt["conclusion"]]


if __name__ == "__main__":
    sys.exit(main())
