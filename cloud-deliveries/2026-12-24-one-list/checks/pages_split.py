"""The repository's own check_pages.py in four parts at once: each part has a quarter of the pages; the sums are added."""
import re,subprocess,sys,os
R=sys.argv[1]; t=open(R+'/docs/start/check_pages.py',encoding='utf-8').read(); mark='text = {p:'; assert t.count(mark)==1
ps=[]
for i in range(4):
    f=f'{R}/docs/start/.part{i}.py'; open(f,'w',encoding='utf-8').write(t.replace(mark,f'PAGES = [q for n, q in enumerate(PAGES) if n % 4 == {i} or q == "docs/start/RUN.md" ]\n'+mark)); ps.append((f,subprocess.Popen([sys.executable,'-B',f],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)))
for f,p in ps: o=p.communicate()[0]; os.remove(f); print(os.path.basename(f),o.strip()[-900:])
