"""Run one program on many inputs with the built evaluator, four at a time; no record is kept."""
import hashlib, json, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

def start(t, x, grant=(10**12, 10**12)):
    pool = dict(t['pool']); seen = {}
    def plain(v):   # a pool entry as a Python value: int, tuple, or ('case', choice, number, payload)
        if type(v) is int: return v
        if v[0] == 'tuple': return tuple(plain(pool[n]) for n in v[1])
        if v[0] == 'natural': return int(v[2][::-1], 2)
        return ('case', v[1], v[3], plain(pool[v[4]]))
    for name, v in pool.items(): seen[plain(v)] = name
    def put(v):
        v = tuple(v) if type(v) is list else v
        if type(v) is tuple: names = [put(a) for a in v]; v = tuple(freeze(a) for a in v); node = ['tuple', names]
        else: node = v
        if v not in seen: seen[v] = 'x%d' % len(pool); pool[seen[v]] = node
        return seen[v]
    def freeze(v): return tuple(freeze(a) for a in v) if type(v) in (list, tuple) else v
    root = put(x); key = hashlib.sha256(json.dumps([t['program'], x]).encode()).hexdigest()
    return {'batch': 'drawn', 'start': key, 'context': {'admission': 'a', 'admission_map': 'm', 'build': 'b',
            'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a4-pair'}, 'export': 'b', 'program': key,
            'schedule': 'no-external-interruption', 'scope': 'serial-root'},
            'pool': pool, 'admissions': {'input': root}, 'offered': ['input'], 'grant': dict(zip('WC', grant)),
            'declarations': t['declarations'], 'program': t['program'], 'selection': [t['program']['entry'], 'entry', 1],
            'builtin_pool': t['builtin_pool']}

def run(ev, doc, seconds=100):
    """(ending, work, construction, lines, bytes)"""
    b = json.dumps(doc, separators=(',', ':')).encode()
    with tempfile.TemporaryFile() as f:
        f.write(b); f.seek(0)
        p = subprocess.Popen(['timeout', str(seconds), ev, doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))],
                             stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        last = paid = b''; lines = size = 0
        for line in p.stdout:
            lines += 1; size += len(line); last = line
            if b'"committed_pair"' in line: paid = line
        err = p.stderr.read(); code = p.wait()
    if code: return ('exit %d %s' % (code, err[:200].decode()), 0, 0, lines, size)
    e = json.loads(last)
    if e['kind'] != 'public-projection': return (json.dumps(e)[:300], 0, 0, lines, size)
    e = e['projection']; w, c = json.loads(paid)['committed_pair'] if paid else (0, 0)
    return (str(e['result']) if 'result' in e else json.dumps({k: e[k] for k in e if k in ('stop', 'failure')}), w, c, lines, size)

def many(ev, t, inputs):
    with ThreadPoolExecutor(os.cpu_count()) as ex: return list(ex.map(lambda x: run(ev, start(t, x)), inputs))
