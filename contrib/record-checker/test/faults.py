"""Records of an evaluator with one fault.

    python3 -I test/faults.py

The wrong records of run.py mostly differ in one place. A real fault runs on: a wrong price also makes
the balances wrong, there and on all later lines. Here the checker's own machine gets a fault and forms
a whole record with it. The checker, without the fault, must reject it at the expected line and with the
expected rule. This needs no evaluator, and it tests the messages, not whether the rules are those of Loom.
"""
import io
import os
import sys
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import check        # noqa: E402
import document     # noqa: E402
import events       # noqa: E402
import evidence     # noqa: E402
import machine      # noqa: E402
import names        # noqa: E402
import starts       # noqa: E402
from values import Case, Natural  # noqa: E402

POOL = {'e': ['tuple', []], 'none': ['case', 'option', 2, 0, 'e'], 'v0': 0, 'v3': 3, 'v5': 5}
P = ['local', 'd.p']


def start(sites, given='v3', grant=(100, 100), schedule='no-external-interruption', more=None):
    return starts.text({
        'batch': 'faults', 'start': 'S', 'pool': POOL, 'admissions': {'h': given}, 'offered': ['h'], 'grant': {'W': grant[0], 'C': grant[1]}, 'declarations': [], 'selection': ['d', 'entry', 1], 'builtin_pool': [],
        'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K', 'hash': 'H', 'profile': 'a3b-pair'}, 'export': 'b', 'program': 'P', 'schedule': schedule, 'scope': 'serial-root'},
        'program': {'entry': 'd', 'definitions': {'d': {'parameters': ['p'], 'root': 'n', 'sites': sites}, **(more or {})}}})


READ = start({'n': P})
TUPLE = start({'n': ['tuple', ['a']], 'a': P})
ADD = start({'n': ['prim', 'add', ['a', 'b']], 'a': P, 'b': P})
COMPARE = start({'n': ['prim', 'compare', ['a', 'b']], 'a': P, 'b': ['literal', 'v5']})
CALL = start({'n': ['call', 'f', ['a']], 'a': P}, more={'f': {'parameters': ['q'], 'root': 'b', 'sites': {'b': ['local', 'f.q']}}})
RULES = start({'n': ['call', 'f', ['a']], 'a': P}, given='none', more={'f': {'parameters': ['q'], 'sites': {'b': ['literal', 'v0'], 'c': ['local', 'f.r1.y']},
              'rules': [{'patterns': [['con', 'option', 0, []]], 'body': 'b'}, {'patterns': [['var', 'y']], 'body': 'c'}]}})
BRANCHES = start({'n': ['case_of', 's', 'option', [[0, 'x'], [1, 'z']], None], 's': P, 'x': ['literal', 'v0'], 'z': ['literal', 'v3']}, given='none')
INTERRUPTED = start({'n': P}, schedule={'selection': ['d', 'n', 1], 'after': 'hold', 'cause': 'timer'})


def changed(module, name, what):
    """`what` gets the result of the function and its arguments, and may alter it or give another one."""
    true = getattr(module, name)

    def wrong(*arguments):
        result = true(*arguments)
        other = what(result, *arguments)
        return result if other is None else other
    return mock.patch.object(module, name, wrong)


def dearer(name, asked, work, construction=0):
    def add(quote, row, *_):
        if row == asked:
            quote.work += work
            if construction:
                quote.construction += construction
    return changed(machine, name, add)


def first_head_fails():
    trials = []

    def fail(trial, *_):
        trials.append(trial)
        if len(trials) == 1:
            trial.failure = (1, 0, 'non-case', None, None)
    return changed(machine, 'try_head', fail)


def other_branch():
    true = machine.Machine.select

    def select(self, frame, obtained):
        branches = frame.site.branches
        frame.site.branches = [(1 - number, body) for number, body in branches]
        try:
            return true(self, frame, obtained)
        finally:
            frame.site.branches = branches
    return mock.patch.object(machine.Machine, 'select', select)


FAULTS = [      # what the evaluator does wrong, the start, the fault, the first wrong line and its rule
    ('a tuple costs one work more', TUPLE, lambda: dearer('quote', 'tuple', 1), 3, 'price'),
    ('a tuple costs one construction more', TUPLE, lambda: dearer('quote', 'tuple', 0, 1), 3, 'price'),
    ('a sum costs one work more', ADD, lambda: dearer('quote', 'add', 1), 4, 'price'),
    ('a comparison costs one work more', COMPARE, lambda: dearer('quote', 'compare', 1), 4, 'price'),
    ('a read costs two', READ, lambda: dearer('unit', 'read', 1), 2, 'price'),
    ('a call costs two', CALL, lambda: dearer('unit', 'call.ordinary', 1), 3, 'price'),
    ('a sum is one too large', ADD, lambda: changed(machine, 'result', lambda made, row, *_: Natural(made.number + 1) if row == 'add.natural' else None), 4, 'result'),
    ('3 and 5 are equal', COMPARE, lambda: changed(machine, 'result', lambda made, row, *_: Case('order', 3, 1, made.payload) if row.startswith('compare') else None), 4, 'result'),
    ('the last digit is read as 0', ADD, lambda: changed(evidence, 'digits', lambda its, *_: its[:-1] + '0'), 4, 'digit-reads'),
    ('the second rule is taken though the first head matches', RULES, first_head_fails, 4, 'rule-selection'),
    ('the other branch is taken', BRANCHES, other_branch, 4, 'analysis'),
    ('an interrupted event releases nothing', INTERRUPTED, lambda: mock.patch.object(events.Event, 'release', lambda *_: None), 2, 'steps'),
    ('formed values are counted from 2', TUPLE, lambda: mock.patch.object(machine, 'NAMINGS', {name: from_two(naming) for name, naming in names.NAMINGS.items()}), 3, 'name'),
]


def from_two(naming):
    class FromTwo(naming):
        def __init__(self, catalogue):
            super().__init__(catalogue)
            self.next = 2
    return FromTwo


def record(start_bytes, naming):
    return b''.join(form(10 ** 9) for form in check.right_lines(document.read(start_bytes), 'ordinary', naming))


def main():
    wrong = 0
    for what, start_bytes, fault, line, rule in FAULTS:
        for naming in names.NAMINGS:
            true = record(start_bytes, naming)
            with fault():
                given = record(start_bytes, naming)
            v = check.check(start_bytes, io.BytesIO(given), naming)
            fine = check.check(start_bytes, io.BytesIO(true), naming).accepted and (v.line, v.rule) == (line, rule)
            wrong += not fine
            print('%s%s, %s names: line %s, %s: %s' % ('' if fine else 'NOT LINE %d, %s: ' % (line, rule), what, naming, v.line, v.rule, v.problem))
    print('%d faults, each under both namings, %d with another answer than expected' % (len(FAULTS), wrong))
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main())
