import sys,os,subprocess,shutil
S=sys.argv[1]; O=S+'/out/1-records/'; P=S+'/scratch-1-records/plant/'
L=[('desk.py','R = m + 1 if add else A','R = m if add else A'),
('desk.py','price = (h(vs[0]) + 2, 2)','price = (h(vs[0]) + 1, 2)'),
('desk.py','return Ref(s.none, dict(origin="Q-CaseNone"','return Ref(s.none, dict(origin="Q-CaseNone2"'),
('desk.py','read = dict(phase="Stage", access="field-slot"','read = dict(phase="Stage", access="field"'),
('desk.py','if s.sel == (dn, o, v):','if s.sel and s.sel[:2] == (dn, o):'),
('front.py','if p[1] in vs:','if False:'),
('front.py','need(len(p[3]) <= 1','need(len(p[3]) <= 2'),
('front.py','need(visits <= WALK, "root walk bound")','need(visits < WALK, "root walk bound")'),
('front.py','if all(p[0] == "var" for p in r["patterns"]):\n                    break','if False:\n                    break')]
for f,a,b in L:
    shutil.rmtree(P,ignore_errors=True); os.makedirs(P)
    for q in('desk.py','front.py','account.py'): shutil.copy(O+q,P+q)
    t=open(P+f).read(); assert t.count(a)==1,(a,t.count(a)); open(P+f,'w').write(t.replace(a,b))
    subprocess.run([sys.executable,'-B',P+'desk.py','batch',S+'/clean/set/documents','all',P+'a.jsonl'],check=True)
    r=subprocess.run([sys.executable,'-B',O+'compare.py',S+'/author/set',P+'a.jsonl'],capture_output=True,text=True).stdout
    n={l.split()[0] for l in r.split('\n') if ' ordinary ' in l or ' linked-exact ' in l}
    print(len(n)-1,'documents differ beyond the known one :',b.replace('\n',' ')[:70],sorted(n-{'cut-of-work-in-sub-smaller'})[:3])
