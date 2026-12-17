"""Card 0005. Linux-only author probes. Run with python3 -B bootstrap_edges.py REPO
inside a clean scratch directory under the team's build lock. ocamlopt on PATH.
No production ledger: the synthetic identity is marked as such in both fields.
"""
import json
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import tempfile

resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
src = Path(sys.argv[1]).resolve() / 'compiler' / 'src'
core = 'natural value reader checker meter primitives eval'.split()
tests = {
    'natural': 'a\tadd\t0\t0',
    'value': 'a\tequal\tn0\tn0\t-',
    'reader': 'a\tshape\tfile\tp\tdefault',
    'checker': 'a\tshape\tp\tf',
    'meter': 'a\ttrace\t1\t-\tentry',
    'eval': 'a\tnormal\tp\tf\t0\t2\tnone',
}


def fail_file_writes():
    # Only for this child: regular files capped at zero, pipes unaffected.
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))


def run(args, denied=False):
    return subprocess.run(args, cwd=scratch, capture_output=True, timeout=20,
                          preexec_fn=fail_file_writes if denied else None)


def build(args):
    p = run(['ocamlopt', *args])
    if p.returncode:
        raise RuntimeError(p.stderr.decode())


with tempfile.TemporaryDirectory(dir='.') as tmp:
    scratch = Path(tmp)
    print('toolchain', run(['ocamlopt', '-version']).stdout.decode().strip(), 'python', sys.version.split()[0])
    for name in core + ['sha256', 'run_record', 'driver'] + [n + '_probe' for n in tests]:
        for ext in ('.ml', '.mli'):
            original = src / (name + ext)
            if original.is_file():
                shutil.copyfile(original, scratch / original.name)
    (scratch / 'driver_identity.ml').write_text(
        'let contract_manifest_sha256 = "unbound-author-probe"\n'
        'let build_snapshot_sha256 = "unbound-author-probe"\n')
    build(['-c', *[n + ext for n in core for ext in ('.mli', '.ml')]])
    libs = [n + '.cmx' for n in core]
    (scratch / 'p').write_text('def f[x]=x')
    for name, row in tests.items():
        build(['-o', name, *libs, name + '_probe.ml'])
        (scratch / 'request').write_text(row + '\n')
        print(name, row.encode())
        for denied in (False, True):
            out = 'answer-' + name + str(int(denied))
            flags = ['--input', 'request', '--output', out] if name in ('natural', 'value') else ['request', out]
            if name in ('reader', 'checker'):
                flags.append('normal')
            p = run(['./' + name, *flags], denied)
            body = (scratch / out).read_bytes()
            if not denied:
                assert p.returncode == 0 and body
            print('  restricted', denied, 'exit', p.returncode, 'stdout', p.stdout, 'stderr', p.stderr, 'answer', body)
    build(['-o', 'driver', *libs, 'sha256.ml', 'driver_identity.ml', 'run_record.ml', 'driver.ml'])
    for tok in (b'\x80', b'\x81', b'a', b'b'):
        p = run([b'./driver', tok])
        data = json.loads(p.stdout)
        assert p.returncode == 3 and not p.stderr
        print('argv', tok.hex(), 'exit', p.returncode, data['code'], json.dumps(data['facts']))
        if tok == b'\x80':
            first = p.stdout
        elif tok == b'\x81':
            print('  byte-identical reports:', p.stdout == first)
    for body, fuel, expectation in [
        ('add[x,3]', 12, '5'), ('add[x,3]', 11, 'add'),
        ('tuple[x,x]', 10, ['1', '1']), ('tuple[x,x]', 9, 'tuple'),
        ('sub[2,5]', 13, '0'), ('mul[tuple[],2]', 8, 'none'),
        ('f[x]', 2, 'call'), ('x def g[y]=z', 0, 'resolve.unbound_variable'),
        ('g[x] def g[y]=y', 4, '2')
    ]:
        (scratch / 'p').write_text('def f[x]=' + body)
        p = run(['./driver', '--program', 'p', '--entry', 'f', '--input', '2', '--fuel', str(fuel)])
        data = json.loads(p.stdout)
        a = data['execution']
        assert int(a['remaining']) + int(a['used']) == fuel
        if data['value']:
            n = data['value']['nodes'][0]
            actual = n.get('decimal', n.get('fields', n['kind']))
        else:
            actual = data['facts'].get('event', data['code'])
        print('driver', body, 'fuel', fuel, 'exit', p.returncode, 'actual', actual, 'remaining', a['remaining'])
        assert actual == expectation
