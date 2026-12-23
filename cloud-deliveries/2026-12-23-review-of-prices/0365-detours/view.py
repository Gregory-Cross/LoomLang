"""usage: view.py PROGRAM.json [definition ...]   compact print of a graph; each analysis carries its site name"""
import sys,json
def show(g,d):
    f=g[d];S=f['sites']
    def pat(p):return p[1] if p[0]=='var' else f'{p[1]}.{p[2]}'+('('+pat(p[3][0])+')'if p[3]else'')
    def e(s,i):
        n=S[s];o=n[0]
        if o=='local':return n[1].replace(d+'.','')
        if o=='literal':return "'"+n[1]
        if o=='let':return f'let {s}={e(n[1],i)};\n'+' '*i+e(n[2],i)
        if o=='case_of':return f'case[{s}] {e(n[1],i)} {{'+''.join(f'\n{" "*(i+1)}{j}: {e(t,i+2)}' for j,t in n[3])+(f'\n{" "*(i+1)}else: {e(n[4],i+2)}'if n[4]else'')+'}'
        if o in('call','prim'):return n[1]+'('+','.join(e(x,i)for x in n[2])+')'
        if o=='tuple':return '<'+','.join(e(x,i)for x in n[1])+'>'
        if o=='case':return f'{n[1]}.{n[2]}({e(n[3],i)})'
        return o+'('+','.join(e(x,i)for x in n[1:])+')'
    print('DEF',d,f['parameters'],len(S))
    if'root'in f:print(e(f['root'],1))
    else:
        for r in f['rules']:print(' ',','.join(map(pat,r['patterns'])),'->',e(r['body'],2))
if __name__=='__main__':
    g=json.load(open(sys.argv[1]));g=g.get('program',g)['definitions']
    for d in sys.argv[2:]or g:show(g,d)
