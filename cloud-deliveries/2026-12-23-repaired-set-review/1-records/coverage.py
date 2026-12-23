"""which formed values equal an earlier formed value, a value of the document, zero, none or the empty tuple"""
import sys,glob,os,threading,collections; sys.path.insert(0,'.'); import desk
def c(x):
    v=x.v; return v if v[0]=='n' else ('t',)+tuple(c(y) for y in v[1]) if v[0]=='t' else ('c',v[1],v[2],v[3],c(v[4]))
def main():
    new={os.path.basename(f) for f in glob.glob(sys.argv[2]+'/*.json')}; tot=collections.defaultdict(list)
    for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
        a,M=desk.answer(open(f,'rb').read(),'ordinary')
        if M is None: continue
        D=M.D; seeds={}
        rooted=set(); st=[D.adm[D.offered[0]]]+[nd[1] for d in D.defs.values() for nd in d.sites.values() if nd[0]=='literal']+list(D.bpool)
        while st:
            l=st.pop()
            if l not in rooted: rooted.add(l); st+=D.kids(D.pool[l])
        for l in D.pool:
            if D.pool[l][0]=='n' or l in rooted: seeds[c(M.lit(l))]='document'
        unro={c(M.lit(l)) for l in D.pool if D.pool[l][0]!='n' and l not in rooted}
        seeds[c(M.empty)]='empty tuple '+('builtin' if M.empty.ref[0]=='builtin' else 'of the document'); seeds[c(M.none)]='none '+('builtin' if M.none.ref[0]=='builtin' else 'of the document')
        if ('n',0) in seeds: seeds[('n',0)]='canonical zero'
        seen=set()
        for F in M.lines:
            r=F.get('_val')
            if F['line']!='event' or r is None or r.ref[0]!='formed' or F['kind'] in('local','literal','get'): continue
            k=c(r); w=[F['kind']]
            if k in seeds: tot[F['kind']+' = '+seeds[k]].append((os.path.basename(f)[:-5],os.path.basename(f) in new))
            if k in seen: tot[F['kind']+' = earlier formed'].append((os.path.basename(f)[:-5],os.path.basename(f) in new))
            if k in unro: tot[F['kind']+' = unrooted entry'].append((os.path.basename(f)[:-5],os.path.basename(f) in new))
            seen.add(k)
    for k in sorted(tot): print(k,'| documents',len({x[0] for x in tot[k]}),'of them new',sorted({x[0] for x in tot[k] if x[1]})[:4],'old',sorted({x[0] for x in tot[k] if not x[1]})[:3])
threading.stack_size(512*1024*1024);t=threading.Thread(target=main);t.start();t.join()
