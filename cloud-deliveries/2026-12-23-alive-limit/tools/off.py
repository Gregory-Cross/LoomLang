"""off.py REPO BASE TRIAL LAST : the unpatched image, the patched image with the switch off and with it on. Same stdout, stderr, exit?"""
import sys, json, glob, collections, multiprocessing
sys.dont_write_bytecode = True
import e3; from gen import gen
def docs(repo, last):
    for f in sorted(glob.glob(repo + '/reference/ocaml/*-program-starts.json')):
        for d in json.load(open(f)): yield f.split('/')[-1], d
    for g in ('mixed', 'gaps', 'prices', 'derived'):
        for f in sorted(glob.glob(repo + '/compiler/m2/editions/E3/%s/*.json' % g)): yield 'E3/' + g, json.load(open(f))
    for i in range(last): yield 'drawn', e3.start(gen(i))
    for i in range(last // 4): yield 'drawn, wrong kinds', e3.start(gen(i, True))
def one(a):
    g, d, base, trial = a; out = []
    for obs in ('ordinary', 'linked-exact'):
        x, y, z = e3.call(base, d, obs=obs), e3.call(trial, d, obs=obs), e3.call(trial, d, True, obs=obs)
        k = lambda r: (r['sha'], r['rc'], r['err']); e3row = d['context']['descriptors']['profile'] in ('a3a-pair', 'a3b-pair')
        out.append((g, k(x) == k(y), ('on same' if k(x) == k(z) else 'on DIFFERS') if e3row else 'not E3', x['end'].split(':')[0] if x['rc'] == 0 else 'rc%d' % x['rc'], len(x['raw']) > 0))
    return out
if __name__ == '__main__':
    repo, base, trial, last = sys.argv[1:5]; c = collections.Counter(); ends = collections.Counter()
    with multiprocessing.Pool(4) as p:
        for o in p.imap(one, [(g, d, base, trial) for g, d in docs(repo, int(last))], 8):
            for g, same, on, end, some in o: c[g, 'off same' if same else 'off DIFFERS', on] += 1; ends[end, 'output' if some else 'no output'] += 1
    for k, v in sorted(c.items()): print(v, *k)
    print(dict(ends))
