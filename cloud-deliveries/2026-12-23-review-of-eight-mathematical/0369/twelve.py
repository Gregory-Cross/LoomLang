"""python3 twelve.py AUTHOR_FOLDER RECORDS_FOLDER : redraw the author's twelve pictures and read them with the own reader; then plant faults in the pictures."""
import sys,os,importlib.util,re
sys.dont_write_bytecode=True
A,RD=sys.argv[1:3]; from reader import compare
sp=importlib.util.spec_from_file_location('draw',os.path.join(A,'draw.py')); draw=importlib.util.module_from_spec(sp); sp.loader.exec_module(draw)
H=set(); bad=0; F=0; S=0
for f in sorted(os.listdir(RD)):
    raw=open(os.path.join(RD,f),'rb').read(); n=f[:-6]
    names='fresh-candidate' if n.startswith('fresh') else 'current'
    pic={'fresh-repeat-projection':'fresh-repeat-projection'}.get(n,n)
    svg=open(os.path.join(A,'pictures',pic+'.final.svg'),encoding='utf-8').read()
    prov=re.search(r'>([a-z-]+);',svg)[1]
    again=draw.draw(*draw.parse(raw,'E3',names),'hybrid',prov)
    if names=='current': d=compare(svg,raw,names,H)
    else:   # a record of the planned names has no 'interned'; give the own reader false for every forming step
        import json; L=[json.loads(l) for l in raw.splitlines()]
        for x in L[:-1]:
            for q in x.get('fragments',[]):
                p=q.get('publication',{})
                if q['phase']=='Commit' and ('header' in p or 'slots' in p or 'natural' in p): p['interned']=False
        d=compare(svg,'\n'.join(map(json.dumps,L)).encode(),names)
    print(n,'redrawn identically' if again==svg else 'DIFFERS FROM THE DELIVERED PICTURE',d or 'no difference'); bad+=bool(d)
    if names=='current':
        for m in list(re.finditer(r'(?<=[ >])\d+(?=[ ,;.<])',re.sub("<svg[^>]*>|<style>.*?</style>|<title>.*?</title>",lambda m:" "*len(m[0]),svg)))[:400]:
            t=svg[:m.start()]+str(int(m[0])+1)+svg[m.end():]; F+=1
            try: S+=bool(compare(t,raw,names))
            except Exception: S+=1
print('pictures with differences',bad); print('planted: one shown number raised by 1:',F,'seen',S)
print('facts of the record that a step does not show:'); [print('  ',h) for h in sorted(H)]
