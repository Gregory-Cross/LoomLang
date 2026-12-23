"""limits.py EVALUATOR : runs that meet a limit of the evaluator: lines, exit, and the order against refusals and stops (E4-e)"""
import sys, json, subprocess, copy
base = json.loads(open(sys.argv[2]).read()); EV = sys.argv[1]
def run(n, op, x, y, W, C, sched=None):
    D = copy.deepcopy(base); D['pool'] = {'x': x, 'y': y}; D['grant'] = {'W': W + 3, 'C': C}; D['program']['definitions']['d']['sites']['n'][1] = op
    if sched: D['context']['schedule'] = {'selection': ['d', 'n', 1], 'after': sched, 'cause': 'c'}
    b = json.dumps(D).encode()
    try: p = subprocess.run([EV, 'B/s', 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=25)
    except subprocess.TimeoutExpired: return print(n, '| no end in 25 s')
    L = [json.loads(l) for l in p.stdout.splitlines()] if len(p.stdout) < 10 ** 7 else []
    print(n, '| exit', p.returncode, '| lines', len(L), '| last', L and (L[-1]['kind'], L[-1].get('projection', {}).get('stop')), '|', p.stderr.decode()[:140].strip())
B = 10 ** 9
run('1<<8e6 funded', 'shl', 1, 8000000, B, B); run('work short', 'shl', 1, 8000000, 16777300, B); run('construction short', 'shl', 1, 8000000, B, 8000000); run('before-quote', 'shl', 1, 8000000, B, B, 'before-quote'); run('hold', 'shl', 1, 8000000, B, B, 'hold'); run('commit', 'shl', 1, 8000000, B, B, 'commit')
run('1<<2^90', 'shl', 1, 2 ** 90, 2 ** 100, 2 ** 100); run('1<<2^90, hold', 'shl', 1, 2 ** 90, 2 ** 100, 2 ** 100, 'hold'); run('0<<2^90', 'shl', 0, 2 ** 90, 2 ** 100, 2 ** 100); run('1<<2^90 W short', 'shl', 1, 2 ** 90, 2 ** 91, 5); run('1<<2^90 C short', 'shl', 1, 2 ** 90, 2 ** 100, 5)
