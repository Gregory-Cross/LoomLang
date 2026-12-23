"""Start writer and runner of this review (not the author's code). LOOM_EVAL names the evaluator to run."""
import json, os, resource, subprocess, sys, tempfile
sys.set_int_max_str_digits(0)

EVAL = os.environ.get('LOOM_EVAL', 'evaluator')
CAP = 64 << 20


def bits(x):
    return max(1, x.bit_length())


class Def:
    """Sites of one definition, written as nested Python tuples and numbered here."""
    def __init__(self, name, params):
        self.name, self.params, self.sites, self.n = name, params, {}, 0

    def put(self, node):
        k = 's%d' % self.n
        self.n += 1
        self.sites[k] = node
        return k

    def read(self, p):
        return self.put(['local', self.name + '.' + p])

    def lit(self, l):
        return self.put(['literal', l])

    def rooted(self, root):
        return {'parameters': self.params, 'root': root, 'sites': self.sites}

    def ruled(self, rules):
        return {'parameters': self.params, 'rules': rules, 'sites': self.sites}


def start(name, pool, x, defs, decl=(), grant=(10**9, 10**9), schedule='no-external-interruption', selection=('main', 'entry', 1)):
    p = {'zero': 0, 'empty': ['tuple', []]}
    p.update(pool)
    return {'batch': 'R0387', 'start': name,
            'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B',
                        'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a3b-pair'},
                        'export': 'b', 'program': 'P', 'scope': 'serial-root', 'schedule': schedule},
            'pool': p, 'admissions': {'input': x}, 'offered': ['input'], 'grant': {'W': grant[0], 'C': grant[1]},
            'declarations': [list(d) for d in decl], 'program': {'entry': 'main', 'definitions': defs},
            'selection': list(selection), 'builtin_pool': []}


def _limits():
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    resource.setrlimit(resource.RLIMIT_FSIZE, (CAP, CAP))


def run(doc, observer='ordinary', timeout=20, evaluator=None):
    raw = (json.dumps(doc, separators=(',', ':'), ensure_ascii=False) + '\n').encode()
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        before = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        try:
            code = subprocess.run([evaluator or EVAL, 'R0387/' + doc['start'], observer, 'program-stdin', str(len(raw))],
                                  input=raw, stdout=out, stderr=err, preexec_fn=_limits, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = 'timeout'
        cpu = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - before
        out.seek(0); data = out.read(); err.seek(0); message = err.read(300).decode(errors='replace')
    r = {'exit': code, 'cpu': round(cpu, 4), 'in': len(raw), 'out': len(data), 'err': message, 'raw': data}
    if code == 0:
        r['lines'] = [json.loads(l) for l in data.splitlines()]
        r['paid'] = [sum(e['event_debit'][i] for e in r['lines'] if 'event_debit' in e) for i in (0, 1)]
        r['last'] = r['lines'][-1]
    return r


def fastest(doc, repeats=3, **k):
    """Least user CPU of a few runs; its other fields must agree."""
    rs = [run(doc, **k) for _ in range(repeats)]
    assert len({(r['exit'], r['raw']) for r in rs}) == 1
    return min(rs, key=lambda r: r['cpu'])
