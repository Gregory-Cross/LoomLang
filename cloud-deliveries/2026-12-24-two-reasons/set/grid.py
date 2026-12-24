"""Puts the 515 starts with their page-made records into the test folder of a scratch tree, in place of the set.   grid.py TOOLS TREE"""
import hashlib, json, lzma, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import hand, starts
T = Path(sys.argv[2]) / 'compiler/m2/editions/E4/tests'; sha = lambda b: hashlib.sha256(b).hexdigest(); ds = starts.everything()
E = 'name\tobserver\texit\tbytes\tsha256\n'; R = ''; Z = 'name\tset\tfrom\tkey\tsection\tfact\tkeys\tsha256\n'; K = 'name\tkeys\n'
for d in ds:
    n = d['start']; l = starts.line(d); Z += '\t'.join((n, 'small', 'x', 'M.' + n, 'E4-e, Interruptions', 'x', '1', sha(l.encode()))) + '\n'; K += n + '\tM.' + n + '\n'
    for o in ('ordinary', 'linked-exact'):
        t = hand.record(d, o); E += '%s\t%s\t0\t%d\t%s\n' % (n, o, len(t.encode()), sha(t.encode())); R += json.dumps([n, o, t], ensure_ascii=False) + '\n'
w = lambda n, t: (T / n).write_bytes(t.encode()); w('starts.jsonl', ''.join(map(starts.line, ds))); w('expected.tsv', E); w('SET.tsv', Z); w('KEYS.tsv', K); (T / 'records.jsonl.xz').write_bytes(lzma.compress(R.encode()))
w('SHA256SUMS', ''.join(sha((T / f).read_bytes()) + '  ' + f + '\n' for f in sorted('KEYS.tsv README.md SET.tsv expected.tsv records.jsonl.xz run.py run_test.py starts.jsonl'.split())))
(Path(sys.argv[2]) / 'compiler/m2/development/a4_set.json').write_bytes(b'{\n\n}\n'); print(len(ds))
