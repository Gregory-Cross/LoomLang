"""Collects populations: S kept (author's 267 starts), R random (programs, computed, formed, long, edges), B blind reader's questions (sample)."""
import json,glob,sys
D=sys.argv[1]
def key(j): d=json.loads(j); return f"{d['batch']}/{d['start']}"
with open('kept.in','w') as f:
    import pathlib
    for p in sorted(glob.glob(D+'/text/cases/starts/*/*.json')):
        for l in [json.dumps(json.load(open(p)),ensure_ascii=False,separators=(',',':'))]:
            l=l.strip()
            if l.startswith('{'):
                for o in('ordinary','linked-exact'): f.write(f"{o}\t{key(l)}\t{l}\n")
seen=set()
with open('random.in','w') as f:
    for n in 'rprograms rcomputed rlong'.split():
        for l in open(n+'.txt'):
            c=l.rstrip('\n').split('\t'); f.write(f"{c[0]}\t{key(c[-1])}\t{c[-1]}\n")
    for n in 'programs formed edges'.split():
        for i,l in enumerate(open(n+'.txt')): l=l.rstrip('\n'); f.write(f"{('ordinary','linked-exact')[i%2]}\t{key(l)}\t{l}\n")
with open('blind.in','w') as f:
    for n,k in(('pairs',7),('shl',9),('long',5)):
        for i,l in enumerate(open(f'../own/{n}.in')):
            if i%k==0: f.write(l)
