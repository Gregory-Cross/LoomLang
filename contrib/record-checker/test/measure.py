"""Time per line and memory of the checker on long runs.

    python3 -I test/measure.py EVALUATOR

The reference's record goes through a pipe straight into check.py, so nothing is kept on the way.
Memory is the most that the checker's process ever held (os.wait4, so not on Windows). Four runs, each in growing lengths:
  spin       a definition that calls itself with its own argument: forms nothing
  flip       wraps a value in one of two cases in turn: forms a value each time, two different ones
  countdown  counts a number down to zero: every number is a new value
  deep       calls that wait for each other: the lines repeat every waiting call and grow
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(os.path.dirname(HERE), 'check.py')


def start(pool, given, work, construction, body, definition):
    return {'batch': 'measure', 'start': 'M', 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K', 'hash': 'H', 'profile': 'a3b-pair'}, 'export': 'b', 'program': 'P', 'schedule': 'no-external-interruption', 'scope': 'serial-root'},
            'pool': pool, 'admissions': {'h': given}, 'offered': ['h'], 'grant': {'W': work, 'C': construction}, 'declarations': [], 'selection': ['d', 'entry', 1], 'builtin_pool': [],
            'program': {'entry': 'd', 'definitions': {'d': {'parameters': ['p'], 'root': 'go', 'sites': {'go': ['call', 'f', ['p1']], 'p1': ['local', 'd.p']}}, 'f': {'parameters': ['x'], 'root': body, 'sites': definition}}}}


VALUES = {'zero': 0, 'one': 1, 'empty': ['tuple', []], 'none': ['case', 'option', 2, 0, 'empty']}


def runs():
    for size in (1000, 10000, 100000):
        yield 'spin', size, start(VALUES, 'none', 2 * size, 0, 'again', {'again': ['call', 'f', ['x1']], 'x1': ['local', 'f.x']})
    flip = {'c': ['case_of', 's', 'option', [[0, 'some'], [1, 'none']], None], 's': ['local', 'f.x'],
            'some': ['call', 'f', ['a']], 'a': ['case', 'option', 1, 'e1'], 'e1': ['literal', 'empty'], 'none': ['call', 'f', ['b']], 'b': ['case', 'option', 0, 'e2'], 'e2': ['literal', 'empty']}
    for size in (1000, 10000, 100000):
        yield 'flip', size, start(VALUES, 'none', 6 * size, 2 * size, 'c', flip)
    down = {'c': ['case_of', 'more', 'order', [[2, 'again']], 'done'], 'more': ['prim', 'compare', ['x1', 'z']], 'x1': ['local', 'f.x'], 'z': ['literal', 'zero'],
            'again': ['call', 'f', ['less']], 'less': ['prim', 'sub', ['x2', 'o']], 'x2': ['local', 'f.x'], 'o': ['literal', 'one'], 'done': ['local', 'f.x']}
    for size in (1000, 10000, 40000):
        yield 'countdown', size, start({**VALUES, 'n': size}, 'n', 10 ** 9, 10 ** 9, 'c', down)
    deep = {**down, 'again': ['case', 'option', 1, 'call'], 'call': ['call', 'f', ['less']]}
    for size in (10, 100, 400):
        yield 'deep', size, start({**VALUES, 'n': size}, 'n', 10 ** 9, 10 ** 9, 'c', deep)


def measure(evaluator, document, names):
    """(exit status, lines, bytes, seconds of the checker, its largest memory in MB)"""
    with tempfile.NamedTemporaryFile(suffix='.json') as f:
        f.write(document)
        f.flush()
        writer = subprocess.Popen([evaluator, 'measure/M', 'ordinary', 'program-stdin', str(len(document))], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        checker = subprocess.Popen([sys.executable, '-I', CHECK, f.name, '-', '--names', names], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        writer.stdin.write(document)
        writer.stdin.close()
        lines = size = 0
        try:
            for line in writer.stdout:
                lines, size = lines + 1, size + len(line)
                checker.stdin.write(line)
            checker.stdin.close()
        except BrokenPipeError:     # the checker has rejected and gone
            pass
        writer.stdout.close()
        writer.wait()
        said = checker.stdout.read()
        _, status, usage = os.wait4(checker.pid, 0)
        return os.waitstatus_to_exitcode(status), said, lines, size, usage.ru_utime + usage.ru_stime, usage.ru_maxrss / 1024


def main():
    evaluator = sys.argv[1]
    print("The reference prints today's names only, so these runs use them (--names today).")
    print('%-10s %8s %9s %9s %9s %12s %10s  %s' % ('run', 'size', 'lines', 'MB', 'seconds', 'us per line', 'memory MB', 'answer'))
    good = True
    for name, size, document in runs():
        status, said, lines, length, seconds, memory = measure(evaluator, json.dumps(document, separators=(',', ':')).encode(), 'today')
        good &= status == 0
        print('%-10s %8d %9d %9.1f %9.2f %12.0f %10.1f  %s' % (name, size, lines, length / 1e6, seconds, seconds / lines * 1e6, memory, said.decode().splitlines()[0][:80]))
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
