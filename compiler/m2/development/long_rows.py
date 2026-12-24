"""Make the frozen rows of one long run of edition 3 or 4 from the reference evaluator alone. Windows.

python -B long_rows.py START.json NEW_DIR EVALUATOR_BUILD [--bytes N]

Do this before an image of the start is launched. The evaluator runs twice for each observer, and both runs must give the same bytes, end
with exit 0 and an empty error stream, and have a result. Nothing of the stream is kept but its digest, its bytes and its records, so the size
of a run is no matter. NEW_DIR gets start.json, the two offers, an empty file `stderr` and CONTROLS.json with four rows (two observers, two build
modes). The file has no time and no path of this computer: anybody who repeats the command with the same evaluator gets the same bytes.

`end` is the number of holds, owners and blocks that a run has acquired at its end. It comes from the start and the stream by the rules of S2, and
from no image. The offer comes from the compiler's own writer; the gate reads the start again by itself before it lets an image have it.

The rows lie where the plan says, so a table of edition 3 may stand outside this repository. The gate lets a row of edition 4 through only if the same
row stands in frozen/A1/addenda/E4-A4-LONG/CONTROLS.json of this tree. stream_compare.py --answer long-row runs them.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import stream_compare
from a1_emit import E3_PROFILES, LONG_SUITES, prepare
from stream_reference import reference

OBSERVERS = ("ordinary", "linked-exact")
MODES = ("production", "development")
RECORD = 5_000_000  # the longest record that a run may print; a1_records.c stops at 4,000,000


def need(good, why):
    if not good:
        raise ValueError(why)


def bind(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def below(value):
    """The labels that a pool entry holds."""
    return [] if type(value) is int or value[0] == "natural" else value[1] if value[0] == "tuple" else [value[4]]


class Account:
    """Holds of the pool, other owners and blocks that a run has acquired after each record."""

    def __init__(self, start):
        pool, reached = start["pool"], set()
        waiting = [start["admissions"][start["offered"][0]], *start["builtin_pool"]]
        waiting += [x[1] for d in start["program"]["definitions"].values() for x in d["sites"].values() if x[0] == "literal"]
        while waiting:
            label = waiting.pop()
            if label not in reached:
                reached.add(label)
                waiting += below(pool[label])
        held = [pool[label] for label in reached]
        unit = lambda v: v == ["tuple", []]
        # The image makes the empty tuple and none itself if no entry is one.
        empty = any(map(unit, held))
        none = any(type(v) is list and v[:4] == ["case", "option", 2, 0] and unit(pool[v[4]]) for v in held)
        # A program with a division makes the zero of n divided by 0 itself, if no entry that it holds is one.
        divides = any(x[:2] == ["prim", "divmod"] for d in start["program"]["definitions"].values() for x in d["sites"].values())
        zero = any(v == 0 if type(v) is int else v[:2] == ["natural", 1] and v[2] == "0" for v in held)
        self.blocks = len(reached) + (not empty) + (not none) + (divides and not zero)
        self.pool, self.owners = self.blocks + sum(len(below(v)) for v in held) + (not none), 0

    def take(self, record):
        if record["kind"] == "private-event" and record["phase"] == "Commit":
            self.owners += record["event"] != "call"
            if stream_compare.formed(record):
                made = record["fragments"][-1]["publication"]
                self.blocks += 1 + len(made.get("natural_stages", ()))  # a division by a positive number makes its two numbers besides
                self.owners += len(made.get("slots", ()))
        elif record.get("transition") == "analysis-select":
            self.owners += record["selection"]["kind"] != "else"
        elif record.get("transition") == "rule-selection" and record["selection"] == "matched":
            self.owners += len(record["selected"]["substitution"])  # each variable of the chosen head

    @property
    def end(self):
        return [self.pool, self.owners, self.blocks]


def measured(lines, raw, observer, limit):
    """The digest, bytes and records of a stream, and the account at its end. The stream must be in order and end in a result."""
    order, account = stream_compare.Ending(json.loads(raw, parse_int=str), observer), Account(json.loads(raw))
    seen, size, records = hashlib.sha256(), 0, 0
    for line in lines:
        size, records = size + len(line), records + 1
        need(len(line) <= RECORD and size <= limit, "CAPPED: a record or a stream beyond the limit")
        seen.update(line)
        fault = order.take(line)
        need(fault is None, "the reference's stream: %s at record %d" % (fault, records))
        account.take(json.loads(line))
    need(order.result, "the run ends without a result, so no row of it can count")
    return dict(bytes=size, sha256=seen.hexdigest(), records=records), account.end


def buy(build, raw, observer, limit):
    """One run of the evaluator: what measured() says of its stream, and the evaluator's digest."""
    with tempfile.TemporaryDirectory() as cwd, reference(build, Path(cwd), raw, observer) as (argv, env, receipt), tempfile.TemporaryFile() as err:
        child = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            try:
                with child.stdin as pipe:
                    pipe.write(raw)
            except OSError:  # it has ended already, and its exit says why
                pass
            fault, found = None, None
            try:
                found = measured(iter(lambda: child.stdout.readline(RECORD + 1), b""), raw, observer, limit)
            except ValueError as error:
                fault = error
                child.kill()
        finally:
            child.stdout.close()
            code = child.wait()
        need(fault is not None or code == 0 and err.seek(0, 2) == 0, "the reference did not end with exit 0 and no words, exit %d" % code)
    if fault is not None:
        raise fault
    return *found, receipt["reference_executable"]["sha256"]


def rows(build, raw, limit):
    """The rows of one start, and the two offers."""
    start = json.loads(raw)
    profile = start["context"]["descriptors"]["profile"]
    need(profile in E3_PROFILES and "reading" not in start, "no start of edition 3 or 4 without a reading")
    suite = next(name for name, of in LONG_SUITES.items() if of == profile)
    out, offers = [], {}
    for observer in OBSERVERS:
        first, second = (buy(build, raw, observer, limit) for _ in range(2))
        need(first == second, "two purchases that differ")
        stream, end, evaluator = first
        _, offers[observer], said = prepare(raw, observer)
        for mode in MODES:
            out.append(dict(receipt="long/%s/%s/%s" % (start["start"], observer, mode), suite=suite, fixture_key=said["key"], reading=None, variant="long/" + start["start"], observer=observer,
                            build_mode=mode, control="long", profile=profile, start=start["start"], source=dict(path="start.json", **bind(raw)),
                            emitted_offer=dict(path="offer-%s.json" % observer, **bind(offers[observer])), stream=stream, reference_stderr=dict(path="stderr", **bind(b"")),
                            exit=0, ends="result", end=end, purchases=2, rests_on=dict(evaluator=evaluator, descriptor=said["descriptor"])))
    return out, offers


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("start", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("evaluator", type=Path)
    parser.add_argument("--bytes", type=int, default=2_000_000_000, help="the longest stream that is read")
    a = parser.parse_args()
    raw = a.start.read_bytes()
    stream_compare.setup(HERE.parent)
    made, offers = rows(a.evaluator, raw, a.bytes)
    a.out.mkdir(parents=True)
    (a.out / "start.json").write_bytes(raw)
    (a.out / "stderr").write_bytes(b"")
    for observer, offer in offers.items():
        (a.out / ("offer-%s.json" % observer)).write_bytes(offer)
    text = "{\"claim\":\"What the reference evaluator prints for this start. No image had a part in it.\",\n\"rows\":[\n" + ",\n".join(json.dumps(r, sort_keys=True) for r in made) + "\n]}\n"
    (a.out / "CONTROLS.json").write_bytes(text.encode())
    print("4 rows of %s: %d and %d bytes, %d records, end %s, CONTROLS.json %s" % (
        made[0]["start"], made[0]["stream"]["bytes"], made[2]["stream"]["bytes"], made[0]["stream"]["records"], made[0]["end"], bind(text.encode())["sha256"]))


if __name__ == "__main__":
    main()
