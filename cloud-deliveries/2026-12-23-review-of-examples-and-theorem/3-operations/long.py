"""The 49 rows of 0323 without a result, run into a pipe, so that no file limit stops them. usage: long.py EXE part parts [key ...]
Reads the last committed pair, the count of commits and the projection; the oracle and the price of 0316 are the expected values."""
import sys, json, subprocess, resource, re, time
import starts as S, oracle as O
exe, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
b = S.bank(); todo = [r for r in S.rows(S.D23, 'PATCHED-RUNS-*.jsonl') if r['outcome'] != 'return']
price = lambda r: (b[r['kind'], r['key']]['new'] if 'new' in b[r['kind'], r['key']] else b[r['kind'], r['key']])['price']
todo.sort(key=price)
if sys.argv[4:]: todo = [r for k in sys.argv[4:] for r in todo if r['key'] == k]
for r in todo[part::parts]:
    k = r['kind'], r['key']; doc = S.document(*k, b); d = json.loads(doc); t = time.time()
    lim = lambda: resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
    p = subprocess.Popen(['timeout', '500', exe, d['batch'] + '/' + d['start'], r['observer'], 'program-stdin', str(len(doc))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, preexec_fn=lim)
    p.stdin.write(doc); p.stdin.close(); size = 0; last = None; commits = 0; line = b'{}'
    for line in p.stdout:
        size += len(line)
        if b'"kind":"private-event"' in line and b'"terminal":{"commit":' in line: commits += 1; last = line
    code = p.wait(); z = json.loads(line) if line.endswith(b'\n') else {}
    got = [*json.loads(last)['committed_pair'], json.loads(last)['committed_prefix_after']]
    res = str(z.get('projection', {}).get('result'))
    ok = code == 0 and got == price(r) and commits == price(r)[2] and res == O.answer(k[0], S.payload(b[k]))
    print('MATCH' if ok else 'NO', *k, 'exit', code, 'price', got, 'commits', commits, 'expected', price(r), 'bytes', size, 'result', res[:40], 's', round(time.time() - t), flush=True)
