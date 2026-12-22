"""Bounded logical conformance harness for an explicitly chosen trusted adapter.

Linux/POSIX pipe selector implementation; not a sandbox and not a native Loom
wire adapter. The runner's public reply contract is documented in RUNNER.md.
"""
import argparse
from collections import Counter, defaultdict
import json
import os
import selectors
import signal
import subprocess
import sys
from time import monotonic

from generator import rare_controls, runner_deck
from model import Caps, evaluate
from shrinker import OBSERVERS, document_bytes, shrink

PROFILES = ("a3a-pair", "a3b-pair", "b8-pair")
MAX_REQUEST = 270_336
MAX_COUNT = 10_000


def logical_view(result):
    """No paid-pair or private evidence is silently promoted to a purchase."""
    status = result["status"]
    if status == "classified":
        return {"status": status, "projection": result["projection"]}
    if status == "pre-entry":
        return {"status": status, "projection": None, "report": result["report"]}
    if status == "tool-model":
        fields = {k: result[k] for k in ("cause", "ground_count") if k in result}
        if len(fields) == 1:
            return {"status": status, "projection": None, **fields}
    return None


def _unique(pairs):
    d = {}
    for key, value in pairs:
        if key in d:
            raise ValueError("duplicate JSON member")
        d[key] = value
    return d


def _reject(_):
    raise ValueError("non-integer JSON number")


def decode_answer(data):
    """Exactly one bounded LF-delimited logical answer, not JSONL envelopes."""
    if not data.endswith(b"\n") or data.count(b"\n") != 1 or b"\r" in data:
        raise ValueError("expected exactly one LF-terminated JSON object")
    d = json.loads(data.decode("utf-8", "strict"), object_pairs_hook=_unique,
                   parse_constant=_reject, parse_float=_reject)
    if type(d) is not dict:
        raise ValueError("reply is not an object")
    status = d.get("status")
    fields = set(d)
    if status == "classified":
        if fields != {"status", "projection"} or type(d["projection"]) is not dict:
            raise ValueError("bad classified shape")
    elif status == "pre-entry":
        if fields != {"status", "projection", "report"} or d["projection"] is not None or type(d["report"]) is not dict:
            raise ValueError("bad pre-entry shape")
    elif status == "tool-model":
        plain = {"status", "projection"}
        if fields == plain | {"cause"}:
            if type(d["cause"]) is not str or not d["cause"]:
                raise ValueError("bad tool-model cause")
        elif fields == plain | {"ground_count"}:
            if type(d["ground_count"]) is not int or d["ground_count"] < 2:
                raise ValueError("bad tool-model ground count")
        else:
            raise ValueError("bad tool-model shape")
        if d["projection"] is not None:
            raise ValueError("bad tool-model projection")
    else:
        raise ValueError("unknown logical status")
    # Encoding also rules out escaped lonely surrogate code points.
    document_bytes(d)
    return d


def _comparison_bytes(d):
    # In contrast with input document order, reply record member order is not
    # purchased by this adapter. Array order and JSON types are significant.
    return json.dumps(d, sort_keys=True, allow_nan=False, separators=(",", ":")).encode("ascii")


def run_child(argv, request, *, timeout=1.0, stdout_cap=65_536, stderr_cap=65_536, deadline=None):
    """Serial execution with absolute time and per-channel byte bounds.

    Timeout/overflow cleanup addresses only the new session started below.
    A trusted adapter must not escape its process group.
    """
    if os.name != "posix":
        raise ValueError("this card's subprocess transport requires POSIX pipes")
    if (type(argv) not in (tuple, list) or not argv or any(type(x) is not str or not x for x in argv)
            or not 0.01 <= timeout <= 120
            or any(type(x) is not int or not 64 <= x <= 1_048_576
                   for x in (stdout_cap, stderr_cap))):
        raise ValueError("require explicit argv, 0.01..120s, stdout/stderr caps 64..1048576 bytes")
    if len(request) > MAX_REQUEST:
        return {"kind": "request-cap", "stdout": b"", "stdout_bytes": 0, "stderr_bytes": 0, "returncode": None}
    start = monotonic()
    end = start + timeout
    timeout_kind = "timeout"
    if deadline is not None and deadline < end:
        end = deadline
        timeout_kind = "total-budget"
    if end <= start:
        return {"kind": "total-budget", "stdout": b"", "stdout_bytes": 0, "stderr_bytes": 0, "returncode": None}
    out = bytearray()
    counted = {"stdout": 0, "stderr": 0}
    caps = {"stdout": stdout_cap, "stderr": stderr_cap}
    env = {"PATH": os.environ.get("PATH", os.defpath), "LANG": "C.UTF-8",
           "LC_ALL": "C.UTF-8", "TZ": "UTC", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        p = subprocess.Popen(argv, shell=False, close_fds=True, env=env, bufsize=0,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             start_new_session=True)
    except (OSError, ValueError):
        return {"kind": "launch-error", "stdout": b"", "stdout_bytes": 0, "stderr_bytes": 0, "returncode": None}

    kind = "completed"
    sent = 0
    short_input = False
    try:
        with selectors.DefaultSelector() as selector:
            for name, f in (("stdin", p.stdin), ("stdout", p.stdout), ("stderr", p.stderr)):
                os.set_blocking(f.fileno(), False)
                selector.register(f, selectors.EVENT_WRITE if name == "stdin" else selectors.EVENT_READ, name)

            def close(f):
                selector.unregister(f)
                f.close()

            while selector.get_map() and kind == "completed":
                left = end - monotonic()
                if left <= 0:
                    kind = timeout_kind
                    break
                ready = selector.select(left)
                if not ready:
                    kind = timeout_kind
                    break
                # Drain before sending; see separate buffer accounting below.
                for key, _ in sorted(ready, key=lambda k: {"stdout":0,"stderr":1,"stdin":2}[k[0].data]):
                    f, name = key.fileobj, key.data
                    if name == "stdin":
                        try:
                            if sent < len(request):
                                sent += os.write(f.fileno(), request[sent:sent + 16_384])
                        except BrokenPipeError:
                            short_input = sent < len(request)
                            close(f)
                            continue
                        except BlockingIOError:
                            continue
                        if sent == len(request):
                            close(f)
                    else:
                        try:
                            data = os.read(f.fileno(), min(16_384, caps[name] - counted[name] + 1))
                        except BlockingIOError:
                            continue
                        if not data:
                            close(f)
                            continue
                        if name == "stdout":
                            out.extend(data[:stdout_cap - counted[name]])
                        counted[name] += len(data)
                        if counted[name] > caps[name]:
                            kind = name + "-cap"
                            break
            if kind == "completed":
                try:
                    p.wait(timeout=max(0, end - monotonic()))
                except subprocess.TimeoutExpired:
                    kind = timeout_kind
                else:
                    if p.returncode != 0:
                        kind = "crash"
                    elif short_input:
                        kind = "input-closed"
    except OSError:
        kind = "transport-error"
    finally:
        # Do not poll/reap the leader before this cleanup for an interrupted pipe:
        # the POSIX session/process group was just created for this one invocation.
        if p.returncode is None:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                p.wait(timeout=1)
            except subprocess.TimeoutExpired:
                # The OS has not confirmed reap (e.g. a kernel-blocked child).
                # Do not start another one on the same run.
                kind = "cleanup-unconfirmed"
        for f in (p.stdin, p.stdout, p.stderr):
            if not f.closed:
                f.close()
    return {"kind": kind, "stdout": bytes(out), "stdout_bytes": counted["stdout"],
            "stderr_bytes": counted["stderr"], "returncode": p.returncode}


def judge(document, observer, argv, *, caps=Caps(), timeout=1.0, stdout_cap=65_536,
          stderr_cap=65_536, deadline=None):
    if deadline is not None and monotonic() >= deadline:
        return {"kind": "total-budget"}
    expected = logical_view(evaluate(document, observer, caps=caps, evidence=False))
    if expected is None:
        return {"kind": "oracle-unclassified"}
    request = document_bytes({"observer":observer,"document":document}) + b"\n"
    p = run_child(argv, request, timeout=timeout, stdout_cap=stdout_cap,
                  stderr_cap=stderr_cap, deadline=deadline)
    stdout = p.pop("stdout")
    if p["kind"] != "completed":
        return p
    try:
        observed = decode_answer(stdout)
    except (ValueError, TypeError, RecursionError):
        return {**p, "kind": "malformed"}
    if _comparison_bytes(observed) != _comparison_bytes(expected):
        if observed["status"] != expected["status"]:
            difference = ["status"]
        else:
            base, got = (expected["projection"], observed["projection"]) if expected["status"] == "classified" else (expected, observed)
            difference = sorted(k for k in base.keys() | got.keys()
                                if k not in base or k not in got or
                                _comparison_bytes(base[k]) != _comparison_bytes(got[k]))
        return {**p, "kind": "wrong", "expected": expected, "observed": observed, "difference_fields": difference}
    return {**p, "kind": "pass"}


def run_deck(seed, count, argv, *, profile=None, include_rare=False, caps=Caps(),
             timeout=1.0, seconds=120.0, stdout_cap=65_536, stderr_cap=65_536,
             shrink_attempts=40):
    if not 0.1 <= seconds <= 7_200:
        raise ValueError("need 0.1..7200 seconds total")
    if type(shrink_attempts) is not int or not 0 <= shrink_attempts <= 1_024:
        raise ValueError("need 0..1024 permitted shrink attempts")
    deadline = monotonic() + seconds
    compare_opts = {"caps": caps, "timeout": timeout, "stdout_cap": stdout_cap,
                    "stderr_cap": stderr_cap, "deadline": deadline}
    totals = Counter()
    by_profile = defaultdict(Counter)
    first = {}
    docs, fixed, cap_hit = 0, 0, False

    def cases():
        yield from runner_deck(seed, count, profile=profile, caps=caps)
        if include_rare:
            yield from rare_controls(profile=profile, caps=caps)

    for row in cases():
        if monotonic() >= deadline:
            cap_hit = True
            break
        d = row["document"]
        lane = d["context"]["descriptors"]["profile"]
        is_fixed = row["stratum"].startswith("rare:")
        if is_fixed:
            fixed += 1
        else:
            docs += 1
        for observer in OBSERVERS:
            r = judge(d, observer, argv, **compare_opts)
            k = r["kind"]
            totals[k] += 1
            by_profile[lane][observer + ":" + k] += 1
            if k in {"total-budget", "cleanup-unconfirmed"}:
                cap_hit = True
                break
            if k == "pass" or k in first:
                continue
            item = {"profile":lane, "observer":observer, "index":row["index"],
                    "stratum":row["stratum"], "classification":r,
                    "original_document":d}
            first[k] = item
            if k in {"oracle-unclassified", "launch-error", "request-cap"} or not shrink_attempts:
                item["minimization"] = {"stop": "no-tested-difference-or-shrink-disabled"}
                continue

            class CleanupUnconfirmed(Exception):
                pass

            def preserve(c):
                trial = judge(c, observer, argv, **compare_opts)
                if trial["kind"] == "cleanup-unconfirmed":
                    raise CleanupUnconfirmed
                return (trial["kind"] == k and
                        trial.get("difference_fields") == r.get("difference_fields"))

            try:
                item["minimization"] = shrink(d, preserve, max_attempts=shrink_attempts, caps=caps,
                                               allow_single_ground=True, deadline=deadline)
            except CleanupUnconfirmed:
                item["minimization"] = {"stop": "cleanup-unconfirmed"}
                totals["cleanup-unconfirmed"] += 1
                cap_hit = True
                break
        if cap_hit:
            break
    return {"status": "CAPPED" if cap_hit else
                      "DIFFERENCES" if set(totals) - {"pass"} else "GREEN-LOGICAL-ONLY",
            "seed": seed, "requested_random_documents": count, "random_documents_started": docs,
            "fixed_documents_started": fixed, "fixed_controls_requested": include_rare,
            "limits": {"timeout_s": timeout, "budget_s": seconds, "stdout_bytes": stdout_cap,
                       "stderr_bytes": stderr_cap, "shrink_attempts": shrink_attempts},
            "counts": dict(totals), "profiles": {k: dict(v) for k, v in by_profile.items()},
            "first_by_kind": first}


def main(args=None):
    args = list(sys.argv[1:] if args is None else args)
    p = argparse.ArgumentParser(description="Paper-model reply comparison; explicitly choose a trusted adapter after --.")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--profile", choices=PROFILES)
    rare = p.add_mutually_exclusive_group()
    rare.add_argument("--include-rare", dest="include_rare", action="store_true",
                      help="append the fixed coverage controls (default)")
    rare.add_argument("--no-rare", dest="include_rare", action="store_false",
                      help="seeded smoke test only; omit the fixed coverage controls")
    p.set_defaults(include_rare=True)
    p.add_argument("--timeout", type=float, default=1.0)
    p.add_argument("--seconds", type=float, default=120.0)
    p.add_argument("--stdout-cap", type=int, default=65_536)
    p.add_argument("--stderr-cap", type=int, default=65_536)
    p.add_argument("--shrink-attempts", type=int, default=40)
    if any(x in ("--help", "-h") for x in args[:args.index("--") if "--" in args else len(args)]):
        p.print_help()
        return 0
    if "--" not in args:
        p.error("expected -- before adapter argv")
    sep = args.index("--")
    opts, argv = p.parse_args(args[:sep]), args[sep+1:]
    if not argv:
        p.error("expected at least one adapter argv element")
    if not 1 <= opts.count <= MAX_COUNT:
        p.error("--count must be 1..10000")
    try:
        r = run_deck(opts.seed, opts.count, argv, profile=opts.profile,
                     include_rare=opts.include_rare, timeout=opts.timeout, seconds=opts.seconds,
                     stdout_cap=opts.stdout_cap, stderr_cap=opts.stderr_cap,
                     shrink_attempts=opts.shrink_attempts)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(r, ensure_ascii=True, sort_keys=True, indent=2))
    return 0 if r["status"] == "GREEN-LOGICAL-ONLY" else 2 if r["status"] == "CAPPED" else 1


if __name__ == "__main__":
    sys.exit(main())
