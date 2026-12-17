"""Run python3 -B test_machinery.py PATH_TO_PINNED_CHECKOUT. No native builds, slots, or writes."""
from contextlib import contextmanager, redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import resource
import sys
from types import SimpleNamespace
from unittest.mock import patch

soft, hard = resource.getrlimit(resource.RLIMIT_AS)
ceiling = min([1024**3] + [x for x in (soft, hard) if x != resource.RLIM_INFINITY])
resource.setrlimit(resource.RLIMIT_AS, (ceiling, ceiling))
c = Path(sys.argv[1]).resolve() / 'compiler'
sys.path.insert(0, str(c))
import conformance_data as data
import driver_cases as dc
import driver_build as db

# Exercise the first public contract check, with no private manifest lookup.
doc = (c / 'CONFORMANCE.md').read_bytes()
old, sep, tail = doc.partition(b'\n## Controlled stack stops\n')
assert sep and tail and old.endswith(b'\n')
digest = lambda b: sha256(b).hexdigest()
print('contract', json.dumps(dict(required=data.CONTRACT_SHA256, actual=digest(doc),
                                  pre_append=digest(old), pre_append_lines=old.count(b'\n'))))
assert data.CONTRACT_SHA256 == digest(old) != digest(doc)
try:
    data.load_suite(None)  # This pin stops before the manifest argument is inspected.
except ValueError as e:
    assert str(e) == 'stale binding for ' + str(c / 'CONFORMANCE.md')
    print('load_suite: ValueError: stale binding for compiler/CONFORMANCE.md')
else:
    raise AssertionError('expected a stale document rejection')

# Isolate the real driver_build.main and naturals_build.held_slots control
# flow with fake body, directory, toolchain and slot context; no real acquisition.
class Scratch:
    def __str__(self):
        return 'synthetic'
    def __truediv__(self, _name):
        return self
    def is_dir(self):
        return True
    def is_file(self):
        return True
    def mkdir(self, **kwargs):
        pass

def simulate(body_status, fault):
    saved = {}
    @contextmanager
    def slots(kinds, journal):
        assert tuple(kinds) == ('run',)
        if fault == 'acquire':
            raise RuntimeError('synthetic acquisition failure')
        yield
        if fault == 'release':
            raise RuntimeError('slot release unconfirmed: run')
    core = SimpleNamespace(checked_directory=lambda _: Scratch(), utc=lambda: None,
                           private_environment=lambda _: {}, OCAMLOPT=c/'driver_build.py',
                           slots=slots, save=lambda _, value: saved.update(value))
    out = io.StringIO()
    with patch.object(db.shared,'load_helper',return_value=core), \
         patch.object(db,'verified_paper',return_value={}), \
         patch.object(db,'check',return_value=body_status) as body, \
         patch.object(sys,'argv',['driver_build.py','check','--directory','synthetic']), \
         redirect_stdout(out):
        code = db.main()
    public = json.loads(out.getvalue())
    assert code == public['exit_code'] == saved['exit_code']
    assert public.get('error') == saved.get('error')
    return [body_status, fault, body.call_count, code, public.get('error')]

print('simulated driver check: [body status, fault, calls, returned + logged exit, error]')
for status, fault, wanted in [(0, None, 0), (0, 'acquire', 2), (0, 'release', 0), (1, 'release', 1)]:
    r = simulate(status, fault)
    assert r[2] == int(fault != 'acquire') and r[3] == wanted and bool(r[4]) == bool(fault)
    print(json.dumps(r))

# Probe the normal comparator only. These are synthetic compact reports using
# the actual fixture's envelope; they are not claimed to be process observations.
rows = {row['id']:row for row in map(json.loads, (c/'fixtures/driver/cases.jsonl').read_bytes().splitlines())}
contract = db.PAPER_SHA256
snapshot = digest(b'synthetic diagnostic probe')
path = Path('program.loom')
def compare(name, message):
    case = rows[name]
    raw = dc.source_bytes(case)
    report = dc.expected(case, raw, contract, snapshot, message)
    encoded = (json.dumps(report, ensure_ascii=False, separators=(',',':'))+'\n').encode()
    errors, _ = dc.compare(case,raw,encoded,4,contract,snapshot,path)
    return [item['field'] for item in errors]

print('synthetic OS diagnostics: [fixture, message, rejected fields]')
for name, msg, rejected in [
    ('paper.T-source-io','other.loom: not found',True),
    ('paper.T-source-io','program.loom',False),
    ('paper.T-source-io','program.loom.old: not found',False),
    ('io.unwritable-stdout','',True), ('io.unwritable-stdout','@OS_ERROR@',False)]:
    fields = compare(name,msg)
    assert fields == (['facts.system_error'] if rejected else [])
    print(json.dumps([name,msg,fields]))

# Separate static sanity controls. No B paper files or ledger involved.
import ast
for script in c.glob('*.py'):
    ast.parse(script.read_bytes())
catalog = json.loads((c/'fixtures/conformance/claims.json').read_bytes())
for field, file in [('rules_file','../docs/spec/RULES-EVALUATOR.md'),
                    ('driver_fixtures','fixtures/driver/cases.jsonl'),
                    ('new_fixtures','fixtures/conformance/cases.jsonl'),
                    ('oracle','natural_oracle.py'),('driver_contract','DRIVER.md'),
                    ('driver_build','driver_build.py')]:
    assert catalog[field+'_sha256'] == digest((c/file).read_bytes())
assert digest((c/'fixtures/conformance/claims.json').read_bytes()) == data.CATALOG_SHA256
assert digest((c/'build.py').read_bytes()) == db.shared.HELPER_SHA256
lines = (c/'../docs/spec/RULES-EVALUATOR.md').read_text(encoding='utf-8').splitlines()
for key, details in catalog['rules'].items():
    i,j = details['line'],details['standing_line']
    assert lines[i-1].startswith('## '+key+' ')
    assert '- revision: '+str(details['revision']) in lines[i:j-1]
    assert lines[j-1] == details['standing_text']
counts = {}
fixtures = {}
for rel in ('boundaries/entry-cases','checker/cases','conformance/cases','driver/cases',
            'driver/report-faults','frames/cases','meter/cases','primitives/cases','reader/cases'):
    members = list(map(json.loads,(c/('fixtures/'+rel+'.jsonl')).read_bytes().splitlines()))
    assert len({x['id'] for x in members}) == len(members)
    counts[rel] = len(members)
    if rel in ('conformance/cases','driver/cases'):
        for m in members:
            assert m['id'] not in fixtures
            fixtures[m['id']]=m
selected = [s for group in catalog['claims'].values() for s in group['cases']]
assert len(selected)==len(set(selected))==90
assert set(selected)==set(catalog['case_clauses']) and set(selected)<=fixtures.keys()
assert sorted(fixtures[s]['paper_line'] for s in selected if 'paper_line' in fixtures[s])==list(range(1,75))
assert catalog['controls'].keys()==catalog['control_targets'].keys()
assert all(set(x)<=set(selected) for x in catalog['controls'].values())
print('static only:',len(list(c.glob('*.py'))),'Python modules,',len(selected),'linked IDs, 74 paper line numbers,',
      len(catalog['rules']),'rule anchors,',len(catalog['controls']),'control keys')
print('fixture rows:',json.dumps(counts,sort_keys=True))
