"""Digest of my evaluator's output for every start of the author, both observers.
Usage: predict_given.py STARTS_FOLDER > FILE. Opens the starts only, no answer of the author."""
import glob, hashlib, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = sys.argv[1]
files = sorted(glob.glob(root + '/**/*.json', recursive=True))
p = subprocess.Popen(['node', here + '/e4.mjs', '--serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for f in files:
    text = open(f, encoding='utf-8').read().rstrip('\n')
    for ob in ('ordinary', 'linked-exact'):
        p.stdin.write((ob + '\t' + text + '\n').encode()); p.stdin.flush()
        code, n, *why = p.stdout.readline().decode().split()
        out = p.stdout.read(int(n))
        print(os.path.basename(f)[:-5], ob, code, hashlib.sha256(out).hexdigest(), ' '.join(why))
