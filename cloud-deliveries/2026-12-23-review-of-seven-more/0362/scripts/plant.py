"""Usage: plant.py PRICE_DIR EV_DIR CORPUS.pkl[,CORPUS2.pkl] OUT WORKDIR [LIMIT [NAME-PART]]. One fault at a time in a COPY of a kernel.
'caught' = a start whose cost on the unmodified reference evaluator lies outside the bound that the faulty proposer AND faulty own checker accept."""
import sys,os,shutil,subprocess,json,pickle,random
here=os.path.dirname(os.path.abspath(__file__))
def worker(price,evd,corpus,arm,limit):
    sys.path[:0]=[price,evd,here]; sys.argv=['x',price,evd]
    import climb as K,proposer,checker_a,checker_b,importlib.util
    make,own=(proposer.build_a,checker_a) if arm=='A' else (proposer.build_b,checker_b)
    L=[x for c in corpus.split(',') for x in pickle.load(open(c,'rb'))]; random.Random(3).shuffle(L); hit=0;first=None;n=0;err=0
    for b,dom,st,p,w in L[:limit]:
        K.fix(dom); n+=1
        try: c=make(b); s=own.verify(b,c)[0]
        except Exception as e: err+=1; continue
        if s!='CONDITIONAL': err+=1; continue
        q=c['bounds']; ok=K.box(p,q['prefix']) and (w is None or q['result_width'] is not None and q['result_width'][0]<=w<=q['result_width'][1])
        if not ok: hit+=1; first=first or n
        if hit>=5: break
    print(json.dumps([hit,first,n,err]))
a,b='kernel_a.py','kernel_b.py'
MUT=[ # (name, arm, file, old, new)
('entry W-1','A',a,"    e=paid(1,1,0,0)\n","    e=((0,0,1),(0,0,1))\n"),
('literal W-1','A',a,"price('literal.read',self.pool[n[1]],paid(1,1,0,0)","price('literal.read',self.pool[n[1]],paid(0,0,0,0)"),
('local W-1','A',a,"price('local.read',e[n[1]],paid(1,1,0,0)","price('local.read',e[n[1]],paid(0,0,0,0)"),
('call W-1','A',a,"price('call.ordinary',EMPTY,paid(1,1,0,0)","price('call.ordinary',EMPTY,paid(0,0,0,0)"),
('case.form W-1','A',a,"paid(lo+2,hi+2,2,2)","paid(lo+1,hi+1,2,2)"),
('case.form C-1','A',a,"paid(lo+2,hi+2,2,2)","paid(lo+2,hi+2,1,1)"),
('tuple.form W-1','A',a,"paid(lo+j+1,hi+j+1,j+1,j+1)","paid(lo+j,hi+j,j+1,j+1)"),
('tuple.form C-1','A',a,"paid(lo+j+1,hi+j+1,j+1,j+1)","paid(lo+j+1,hi+j+1,j,j)"),
('add W-1','A',a,"paid(al+bl+3*(m0+1)+4*p0,ah+bh+3*(m1+1)+4*p1,cl,ch)","paid(al+bl+3*(m0+1)+4*p0-1,ah+bh+3*(m1+1)+4*p1-1,cl,ch)"),
('add C-1','A',a,"paid(al+bl+3*(m0+1)+4*p0,ah+bh+3*(m1+1)+4*p1,cl,ch)","paid(al+bl+3*(m0+1)+4*p0,ah+bh+3*(m1+1)+4*p1,cl-1,ch-1)"),
('sub W-1','A',a,"2*ah+bh+4*p1+2*(m1+1),cl,ch","2*ah+bh+4*p1+2*(m1+1)-1,cl,ch"),
('sub C-1','A',a,"2*ah+bh+4*p1+2*(m1+1),cl,ch","2*ah+bh+4*p1+2*(m1+1),cl-1,ch-1"),
('sub operands swapped (a+b+b)','A',a,"paid(2*al+bl+4*p0+2*(m0+1),2*ah+bh+","paid(2*bl+al+4*p0+2*(m0+1),2*bh+ah+"),
('compare.same W-1','A',a,"(2*m1 if same_possible else 0)","(2*m1-1 if same_possible else 0)"),
('compare.different W-1','A',a,"(2*m1 if same_possible else 0)","(2*m1 if same_possible else -1)"),
('compare C-1','A',a,"paid(lo,hi,2,2)","paid(lo,hi,1,1)"),
('wrong-kind (3 ops) W-1','A',a,"NONE,paid(al+bl+1,ah+bh+1,0,0)","NONE,paid(al+bl,ah+bh,0,0)"),
('get.inside W-1','A',a,"R,paid(2+bits(a),2+bits(b),0,0)","R,paid(1+bits(a),1+bits(b),0,0)"),
('get.outside W-1','A',a,"NONE,paid(2+bits(a),2+bits(i[2]),0,0)","NONE,paid(1+bits(a),1+bits(i[2]),0,0)"),
('get.wrong-kind W-1','A',a,"NONE,paid(a+c+1,b+d+1,0,0)","NONE,paid(a+c,b+d,0,0)"),
('length.tuple W-1','A',a,"paid(1+b,1+b,b,b)","paid(b,b,b,b)"),
('length.tuple C-1','A',a,"paid(1+b,1+b,b,b)","paid(1+b,1+b,b-1,b-1)"),
('length.wrong-kind W-1','A',a,"NONE,paid(lo+1,hi+1,0,0)","NONE,paid(lo,hi,0,0)"),
('compare: 2m only when certain','A',a,"(2*m1 if same_possible else 0)","(2*m1 if same_certain else 0)"),
('compare: equal tag lost','A',a,"if max(a[1],b[1])<=min(a[2],b[2]):tags.append(1)","if a==b:tags.append(1)"),
('sub upper from b upper','A',a,"max(0,a[2]-b[1])","max(0,a[1]-b[2],a[2]-b[2])"),
('failure of a child lost','A',a,"fs=join(fs,plus(p,O[2]))","fs=fs"),
('failure keeps no prefix','A',a,"fs=join(fs,plus(p,O[2]))","fs=join(fs,O[2])"),
('failure of let initializer lost','A',a,"return merge_fail(o,a[2])\n        if k=='case_of'","return o\n        if k=='case_of'"),
('failure of subject lost','A',a,"return merge_fail(prefix(a[1],union(*outs)),a[2])","return prefix(a[1],union(*outs)) if a[1] else fail(a[2])"),
('unmatched outcome lost','A',a,"else:outs.append(fail())","else:\n            if not outs:outs.append(fail())"),
('outside subject runs else','A',a,"if v[0]!='c' or v[1]!=n[2]:outs.append(ok(NONE));continue","if v[0]!='c' or v[1]!=n[2]:outs.append(child(n[4]) if n[4] else ok(NONE));continue"),
('certain match too eager','A',a,"if not must:necessary=False","pass"),
('wrong tag still certain','A',a,"(pattern[1],pattern[2]):necessary=False;continue","(pattern[1],pattern[2]):continue"),
('get outside loses none','A',a,"outs.append(price('get.outside',NONE,","outs.append(price('get.outside',R if a0 else NONE,"),
('get inside takes first field','A',a,"for k in range(a,b+1) for s in t[1][k]","for k in range(a,a+1) for s in t[1][k]"),
('bits(0)=0','A',a,"return max(1,n.bit_length())","return n.bit_length()"),
('repeated field charged once','A',a,"hs=list(map(width,vs));lo","hs=list(map(width,set(vs)));lo"),
('schedule ignored','A',a," and doc['context']['schedule']=='no-external-interruption'",""),
('grant C ignored','A',a," and C>=ideal[1][1]",""),
('rank never checked + own memo','A','checker_a.py'," or T[k][0]>=r",""),
('entry W-1','B',b,"    e = ev(1); I =","    e = ev(0); I ="),
('local+literal W-1','B',b,"dom(s.lit(n[1])), ev(1), None","dom(s.lit(n[1])), ev(0), None"),
('call W-1','B',b,"seqadd(ev(1), r[1]), seqadd(ev(1), r[2])","seqadd(ev(0), r[1]), seqadd(ev(0), r[2])"),
('case.form W-1','B',b,"ev(w[0]+2, 2, w[1]+2, 2)","ev(w[0]+1, 2, w[1]+1, 2)"),
('case.form C-1','B',b,"ev(w[0]+2, 2, w[1]+2, 2)","ev(w[0]+2, 1, w[1]+2, 1)"),
('tuple.form W-1','B',b,"ev(sum(x[0] for x in w)+j+1, j+1, sum(x[1] for x in w)+j+1, j+1)","ev(sum(x[0] for x in w)+j, j+1, sum(x[1] for x in w)+j, j+1)"),
('tuple.form C-1','B',b,"ev(sum(x[0] for x in w)+j+1, j+1, sum(x[1] for x in w)+j+1, j+1)","ev(sum(x[0] for x in w)+j+1, j, sum(x[1] for x in w)+j+1, j)"),
('add W-1','B',b,"return a+b+(m+1)+T+2*(m+1)","return a+b+(m+1)+T+2*(m+1)-1"),
('sub W-1','B',b,"return a+b+a+T+2*(m+1)","return a+b+a+T+2*(m+1)-1"),
('add/sub C-1','B',b,"P = hull(P, ev(tariff(op, a, b), bits(lo), None, bits(hi)))","P = hull(P, ev(tariff(op, a, b), bits(lo)-1, None, bits(hi)-1))"),
('compare.same W-1','B',b,"(2*m if a == b else 0)","(2*m-1 if a == b else 0)"),
('compare.different W-1','B',b,"(2*m if a == b else 0)","(2*m if a == b else -1)"),
('compare C-1','B',b,"ev(tariff(op, a, b), 2)","ev(tariff(op, a, b), 1)"),
('wrong-kind (3 ops) W-1','B',b,"a, b = hs([x]), hs([y]); return DN, ev(a[0]+b[0]+1, 0, a[1]+b[1]+1, 0)","a, b = hs([x]), hs([y]); return DN, ev(a[0]+b[0], 0, a[1]+b[1], 0)"),
('get.wrong-kind W-1','B',b,"a, b = hs([t]), hs([i]); return DN, ev(a[0]+b[0]+1, 0, a[1]+b[1]+1, 0)","a, b = hs([t]), hs([i]); return DN, ev(a[0]+b[0], 0, a[1]+b[1], 0)"),
('get.inside/outside W-1','B',b,"ev(2+bits(i[1]), 0, 2+bits(i[2]), 0)","ev(1+bits(i[1]), 0, 1+bits(i[2]), 0)"),
('length.tuple W-1','B',b,"ev(1+bits(j), bits(j))","ev(bits(j), bits(j))"),
('length.tuple C-1','B',b,"ev(1+bits(j), bits(j))","ev(1+bits(j), bits(j)-1)"),
('length.wrong-kind W-1','B',b,"a = hs([t]); return DN, ev(a[0]+1, 0, a[1]+1, 0)","a = hs([t]); return DN, ev(a[0], 0, a[1], 0)"),
('compare: only the top width cell','B',b,"P = hull(P, ev(tariff(op, a, b), 2)); R","P = ev(tariff(op, a, b), 2); R"),
('failure of a child lost','B',b,"F = hull(F, seqadd(p, G))","F = F"),
('unmatched outcome lost','B',b,"else: outs.append((frozenset(), None, Z))","else:\n            if not outs: outs.append((frozenset(), None, Z))"),
('certain match too eager','B',b,"may |= ok[0]; sure &= ok[1]","may |= ok[0]; sure &= ok[1] or ok[0]"),
('get outside loses none','B',b,"DN if i[2] >= len(t[1]) else","DN if i[1] >= len(t[1]) else"),
('schedule ignored','B',b," and doc['context']['schedule']=='no-external-interruption'",""),
('grant C ignored','B',b," and C >= I[1][1]",""),
]
if __name__=='__main__':
    if sys.argv[1]=='worker': worker(sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5],int(sys.argv[6])); sys.exit()
    price,evd,corpus,out,wd=sys.argv[1:6]; limit=int(sys.argv[6]) if len(sys.argv)>6 else 4000; rows=[]
    for name,arm,f,old,new in [('no fault','A',a,'',''),('no fault','B',b,'','')]+[m for m in MUT if len(sys.argv)<8 or sys.argv[7] in m[0]]:
        d=os.path.join(wd,'m'); shutil.rmtree(d,ignore_errors=True); shutil.copytree(price,d,ignore=shutil.ignore_patterns('__pycache__')); p=os.path.join(d,f); s=open(p).read()
        if old: assert s.count(old)==1,(name,arm,s.count(old)); s=s.replace(old,new)
        if name=='get outside loses none' and arm=='A': s=s.replace("            if i[2]>=j:\n","            a0=a<=b\n            if i[2]>=j:\n")
        open(p,'w').write(s)
        q=subprocess.run([sys.executable,'-B',os.path.abspath(__file__),'worker',d,evd,corpus,arm,str(limit)],capture_output=True,text=True)
        r=json.loads(q.stdout) if q.returncode==0 else ['error',q.stderr[-200:],0,0]
        t=subprocess.run([sys.executable,'-B',os.path.join(here,'rows.py'),d,'9'],capture_output=True,text=True).stdout
        br='seen' if ('UNSOUND' in t or 'WRONG' in t) else 'not seen' if 'bad 0' in t else 'stopped'
        rows.append((arm,name,r,br)); print(arm,'|',name,'| hits',r[0],'first at',r[1],'of',r[2],'no certificate',r[3],'| rows.py:',br,flush=True)
    json.dump(rows,open(out,'w'),separators=(',',':'))
