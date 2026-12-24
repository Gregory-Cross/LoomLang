#!/usr/bin/env python3
"""Measure one run of the Loom reference evaluator on a shelf program, without run.py's caps.

usage: python3 measure.py PROGRAM_JSON INPUT_JSON --W N --C N [--profile P] [--kind K]
                          [--timeout SECONDS] [--out result.json]
                          [--evaluator PATH] [--examples DIR] [--mem BYTES] [--keep-start FILE]

INPUT_JSON: either a whole shelf input file {"data": ..., "grant": {...}} (its grant is IGNORED;
--W/--C are used), or the bare data value alone. The start document is built by examples/run.py's
own make_start (imported), so it is byte-identical to run.py's for the same data and grant.
Lifted: run.py's grant cap (10^7), its 8 MB start/input cap, 30 s time cap, 64 MiB stdout cap.
Kept: run.py's 4096-bit bound on each number (inside adapt/nat), and every record check of
run.py's observe(), applied line by line while streaming. The child runs under RLIMIT_AS (--mem,
default 4 GiB). Stdout is streamed and not kept: bytes, lines and SHA-256 only.
"""
import argparse, hashlib, importlib.util, json, os, resource, subprocess, sys, tempfile, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_EXAMPLES = HERE.parent / 'base' / 'examples'
DEFAULT_EVALUATOR = HERE / 'loom-linux' / 'evaluator'


def load_run(examples):
    spec = importlib.util.spec_from_file_location('loom_shelf_run', examples / 'run.py')
    m = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(m)
    # Lift run.py's tool caps (not semantic): grant, input/start size.
    m.MAX_GRANT = float('inf')
    m.MAX_INPUT = 1 << 62
    return m


class Observer:
    """run.py observe(), restated as a per-line state machine (same checks, same order)."""
    def __init__(self, r, doc):
        self.r, self.doc = r, doc
        self.paid = [0, 0]; self.prefix = 0; self.final = None; self.stopped = False
        self.grant = [doc['grant']['W'], doc['grant']['C']]; self.ctx = None; self.first = True
        self.site = None; self.error = None

    def feed(self, line):
        if self.error: return
        try: self._feed(line)
        except (ValueError, KeyError, TypeError, IndexError) as exc: self.error = str(exc) or type(exc).__name__

    def _feed(self, line):
        r, req, doc = self.r.load(line), self.r.require, self.doc
        req(type(r) is dict and (r.get('batch'), r.get('start'), r.get('observer')) == (doc['batch'], doc['start'], 'ordinary'), 'record identity')
        req(self.final is None, 'extra line after projection')
        k = r['kind']
        if k == 'public-projection':
            self.final = r['projection']; return
        req(k in ('private-event', 'private-structure'), 'non-run record')
        c = r['start_context']
        if self.ctx is None:
            self.ctx = c
            req(c['program'] == doc['context']['program'] and c['grant'] == doc['grant'] and c['entry'] == doc['program']['entry'] and c['descriptors'] == doc['context']['descriptors'] and c['offered'] == doc['offered'] and c['selection'] == doc['selection'], 'start context')
        req(c == self.ctx, 'changed start context')
        grant, paid, prefix = self.grant, self.paid, self.prefix
        left = [grant[i] - paid[i] for i in (0, 1)]
        if k == 'private-structure':
            req(r['available'] == left and r['committed_prefix'] == prefix, 'structural balance'); return
        req(not self.stopped, 'priced line after allowance stop')
        if self.first: req(r['event'] == 'entry', 'no entry'); self.first = False
        d = r['event_debit']; req(type(d) is list and len(d) == 2 and all(type(v) is int and v >= 0 for v in d), 'event debit')
        req(r['initial'] == grant and r['balances_before'] == left and r['committed_prefix_before'] == prefix, 'event before')
        terminal = r['terminal']; req(type(terminal) is dict and set(terminal) in ({'commit'}, {'stop'}, {'commit', 'stop'}), 'event terminal')
        commits = [f for f in r['fragments'] if f['phase'] == 'Commit']
        if 'commit' in terminal:
            prefix += 1
            req(d[0] > 0 and r['requested'] == d and len(commits) == 1 and commits[0]['debit'] == d and terminal['commit']['commit_ordinal'] == prefix, 'commit accounting')
        else: req(d == [0, 0] and not commits, 'uncommitted debit')
        self.stopped = 'stop' in terminal
        if 'deficits' in r: self.site = r.get('site')
        paid = [paid[i] + d[i] for i in (0, 1)]
        left = [grant[i] - paid[i] for i in (0, 1)]
        req(min(left) >= 0 and r['settled'] == left and r['committed_pair'] == paid and r['committed_prefix_after'] == prefix, 'event after')
        self.paid, self.prefix = paid, prefix

    def finish(self):
        if self.error: raise ValueError(self.error)
        req, final = self.r.require, self.final
        req(type(final) is dict and not self.first, 'missing terminal')
        req(final.get('later_readable_state') == {} and final.get('public_actions') == [], 'unexpected effect')
        end = {k: final[k] for k in ('result', 'stop', 'failure') if k in final}
        req(len(end) == 1 and set(final) == set(end) | {'later_readable_state', 'public_actions'}, 'terminal shape')
        req(self.stopped == ('stop' in end), 'stop mismatch')
        if self.stopped: req(type(end['stop']) is dict and end['stop'].get('axis') in ('work', 'construction'), 'not an allowance stop')
        return end, self.paid, self.prefix


def ending_line(end):
    # Same words as run.py line().
    if 'result' in end: return 'Result: ' + str(end['result'])
    if 'stop' in end: return 'Stopped: ' + str(end['stop'].get('axis', 'cut off')) + ' ran out'
    return 'No rule fits: ' + json.dumps(end['failure']['payload'], ensure_ascii=False, separators=(',', ':'))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('program', type=Path); p.add_argument('input', type=Path)
    p.add_argument('--W', type=int, required=True); p.add_argument('--C', type=int, required=True)
    p.add_argument('--profile', help="default: the catalogue row's profile, else run.py's a3b-pair")
    p.add_argument('--kind', help='default: the catalogue row whose program_sha256 matches')
    p.add_argument('--timeout', type=float, default=3600.0)
    p.add_argument('--out', type=Path)
    p.add_argument('--evaluator', type=Path, default=DEFAULT_EVALUATOR)
    p.add_argument('--examples', type=Path, default=DEFAULT_EXAMPLES, help='folder holding run.py and catalogue.json')
    p.add_argument('--mem', type=int, default=4 * 1024 ** 3, help='child RLIMIT_AS in bytes (default 4 GiB)')
    p.add_argument('--keep-start', type=Path, help='also write the start document bytes here')
    a = p.parse_args()
    if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
    r = load_run(a.examples.resolve())
    if a.W < 0 or a.C < 0: raise SystemExit('W and C must be naturals')

    pb = a.program.read_bytes(); t = r.load(pb); psha = r.sha(pb)
    rows = json.loads((a.examples / 'catalogue.json').read_bytes())
    row = next((x for x in rows if x['program_sha256'] == psha), None)
    kind = a.kind or (row and row['kind'])
    if not kind: raise SystemExit('program not in catalogue: give --kind')
    profile = a.profile or (row.get('profile', 'a3b-pair') if row else 'a3b-pair')

    ib = a.input.read_bytes(); x = r.load(ib)
    shape = 'whole' if type(x) is dict and set(x) == {'data', 'grant'} else 'data-only'
    data = x['data'] if shape == 'whole' else x
    doc, b, claim = r.make_start(t, kind, {'data': data, 'grant': {'W': a.W, 'C': a.C}}, profile)
    if a.keep_start: a.keep_start.write_bytes(b)

    ev = a.evaluator.resolve()
    command = [str(ev), doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))]
    mem = a.mem
    def limit(): resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
    obs = Observer(r, doc); h = hashlib.sha256(); nbytes = 0; nlines = 0; err = bytearray(); ERRCAP = 2000
    with tempfile.TemporaryFile() as inp:
        inp.write(b); inp.seek(0)
        start = time.monotonic()
        child = subprocess.Popen(command, stdin=inp, stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=limit)
        def drain_err():
            with child.stderr as f:
                while True:
                    blk = f.read(65536)
                    if not blk: return
                    err.extend(blk[:max(0, ERRCAP - len(err))])
        te = threading.Thread(target=drain_err); te.start()
        timed_out = []
        timer = threading.Timer(a.timeout, lambda: (timed_out.append(1), child.kill())); timer.start()
        partial = b''
        with child.stdout as f:
            while True:
                blk = f.read(1 << 20)
                if not blk: break
                nbytes += len(blk); h.update(blk)
                parts = (partial + blk).split(b'\n'); partial = parts.pop()
                for ln in parts: nlines += 1; obs.feed(ln)
        rc = child.wait(); seconds = time.monotonic() - start
        timer.cancel(); te.join()
    res = {'program_sha256': psha, 'kind': kind, 'profile': profile, 'input': str(a.input), 'input_shape': shape,
           'input_sha256': r.sha(ib), 'grant': [a.W, a.C], 'start_sha256': r.sha(b), 'start_bytes': len(b),
           'evaluator': str(ev), 'evaluator_sha256': r.sha(ev.read_bytes()), 'memory_limit_bytes': mem,
           'timeout_seconds': a.timeout, 'timed_out': bool(timed_out)}
    if partial: res['incomplete_last_line_bytes'] = len(partial)
    status = 'OK'
    if rc or timed_out or err or partial:
        status = 'NO_COMPLETE_RUN'; end = None
    else:
        try: end, paid, prefix = obs.finish()
        except ValueError as exc: status = 'UNRECOGNIZED_RECORD'; end = None; res['diagnostic'] = str(exc)
    if end is not None:
        res.update(ending_line=ending_line(end), ending=end, paid_work=paid[0], paid_construction=paid[1],
                   paid_events=prefix, claim=claim, meaning=r.meaning(end, claim))
        if 'stop' in end: res['stop_site'] = obs.site
    else:
        res['ending_line'] = 'No answer: ' + ('timeout' if timed_out else f'exit {rc}' if rc else res.get('diagnostic', 'no complete run'))
    res.update(status=status, record_bytes=nbytes, record_lines=nlines, record_sha256=h.hexdigest(),
               seconds=round(seconds, 6), exit_code=rc, stderr=err[:ERRCAP].decode('utf-8', 'replace'))
    out = json.dumps(res, ensure_ascii=False)
    print(out, flush=True)
    if a.out: a.out.write_text(out + '\n', encoding='utf-8')
    return 0 if status == 'OK' else 1


if __name__ == '__main__': sys.exit(main())
