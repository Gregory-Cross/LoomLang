"""Static occurrence-path ends: no dynamic evaluation, no hidden read."""
import argparse,json,sys
from pathlib import Path
import notation

def children(a):
 t=a[0]
 if t in ('call','prim'):return a[2]
 if t=='tuple':return a[1]
 if t=='case':return [a[3]]
 if t=='length':return [a[1]]
 if t in ('let','get'):return a[1:]
 if t=='case_of':return [a[1]]+[b for _,b in a[3]]+([] if a[4] is None else [a[4]])
 if t in ('local','literal'):return []
 raise ValueError('unsupported node '+t)

def rule_names(p):
 if p[0]=='var':return [p[1]]
 return [x for q in p[3] for x in rule_names(q)]

LEGEND = '''# PROPOSED lifetime marks, not physical memory death or adopted E3.
# Path root/0/1 indexes child positions from zero; rule/0 starts first rule.
# begin + name = holder acquisition; path-specific begin or let-begin = unused name ends immediately.
# scope end = body/activation result acquired, or paid jump replacement if continued.
# after-read = Commit/result acquired; else = chosen fallback; outside = wrong subject kind/choice.
# select = chosen arm after payload acquired; parameters-end = match complete and variable holders acquired.
# Alternative paths are conditional; repeated positions execute twice. Other holders may keep values alive.'''
class Marks:
 def __init__(self,g):
  self.g=g;self.names=[];self.points={};self.point_site={};self.by_site={};self.cache={}
 def reads(self,d,s):
  key=(d,s)
  if key not in self.cache:
   a=self.g['definitions'][d]['sites'][s]
   t=a[0]
   if t=='local':out={a[1]}
   elif t=='let':out=self.reads(d,a[1])|(self.reads(d,a[2])-{d+'.'+s})
   elif t=='case_of':
    out=set(self.reads(d,a[1]))
    for j,(_,b) in enumerate(a[3]):out|=self.reads(d,b)-{d+'.'+s+'.b'+str(j)}
    if a[4] is not None:out|=self.reads(d,a[4])
   else:out=set().union(*(self.reads(d,c) for c in children(a)))
   self.cache[key]=out
  return self.cache[key]
 def point(self,d,path,site,phase,drop):
  key=(d,path,phase)
  if key in self.points:raise ValueError("duplicate mark point "+repr(key))
  self.points[key]=frozenset(drop);self.point_site[key]=site
  self.by_site.setdefault((d,site),[]).append({'path':list(path),'phase':phase,'last_ends':sorted(drop)})
 def bind(self,d,name,site,path,scope,body,live,phase='begin'):
  # A let that is a root, rule body or branch body has the path of that scope: its own phase keeps both marks.
  self.names.append({'definition':d,'name':name,'begin_site':site,'begin_path':list(path),'scope_end':scope,'readable':True})
  if phase is not None:self.point(d,path,site,phase, {name}-live)
 def walk(self,d,s,path,visible,future):
  a=self.g['definitions'][d]['sites'][s];t=a[0]
  live=visible&(self.reads(d,s)|future)
  self.point(d,path,s,'entry-live',live)
  if t=='local':
   if a[1] not in visible:raise ValueError('unresolved local '+a[1])
   self.point(d,path,s,'after-read',{a[1]}-future);return
  if t=='let':
   i,b=a[1:];name=d+'.'+s
   self.walk(d,i,path+(0,),visible,future|self.reads(d,b))
   self.bind(d,name,s,path,'return from body or jump',b,self.reads(d,b),'let-begin')
   self.walk(d,b,path+(1,),visible|{name},future);return
  if t=='case_of':
   sub,ch,arms,other=a[1:]
   all_reads=visible&set().union(*(self.reads(d,x) for x in children(a)[1:]))
   self.walk(d,sub,path+(0,),visible,future|all_reads)
   for j,(_,b) in enumerate(arms):
    name=d+'.'+s+'.b'+str(j);p=path+(j+1,)
    self.point(d,p,s,'select',all_reads-self.reads(d,b)-future)
    self.bind(d,name,s,p,'return from branch or jump',b,self.reads(d,b))
    self.walk(d,b,p,visible|{name},future)
   if other is not None:
    p=path+(len(arms)+1,)
    self.point(d,p,s,'else',all_reads-self.reads(d,other)-future)
    self.walk(d,other,p,visible,future)
   self.point(d,path,s,'outside',all_reads-future);return
  cs=children(a)
  for j,c in enumerate(cs):
   rest=set().union(*(self.reads(d,x) for x in cs[j+1:]))
   self.walk(d,c,path+(j,),visible,future|rest)
 def run(self):
  for d,z in self.g['definitions'].items():
   ps={d+'.'+p for p in z['parameters']}
   if 'root' in z:
    root=z['root'];path=('root',)
    for n in sorted(ps):self.bind(d,n,'@entry',path,'return or jump',root,self.reads(d,root),None)
    # one aggregate entry-begin point for all parameters
    self.point(d,path,'@entry','begin',ps-self.reads(d,root))
    self.walk(d,root,path,ps,set())
   else:
    for n in sorted(ps):self.names.append({'definition':d,'name':n,'begin_site':'@entry','begin_path':[],'scope_end':'return or jump','readable':False})
    for j,r in enumerate(z['rules']):
     p=('rule',j);root=r['body'];vs={d+'.r'+str(j)+'.'+v for q in r['patterns'] for v in rule_names(q)}
     self.point(d,p,'@rule'+str(j),'parameters-end',ps)
     for n in sorted(vs):self.bind(d,n,'@rule'+str(j),p,'return or jump',root,self.reads(d,root),None)
     self.point(d,p,'@rule'+str(j),'begin',vs-self.reads(d,root))
     self.walk(d,root,p,vs,set())
  return self
 def data(self):
  return {'names':self.names,'marks':[{'definition':d,'path':list(p),'site':self.point_site[d,p,phase],'phase':phase,'names':sorted(ns)} for (d,p,phase),ns in self.points.items()]}
 def annotated(self,text,mp):
  notes={}
  for (d,s),xs in self.by_site.items():
   if s=='@entry':loc=mp['definitions'][d]
   elif s.startswith('@rule'):loc=mp['rules'][d][int(s[5:])]
   else:loc=mp['sites'][d][s]
   for x in xs:
    if x['last_ends'] and x['phase']!='entry-live':notes.setdefault(loc['line'],[]).append(f"{x['phase']} {'/'.join(map(str,x['path']))}: "+','.join(x['last_ends']))
  for n in self.names:
   d,s=n['definition'],n['begin_site']
   loc=mp['definitions'][d] if s=='@entry' else mp['rules'][d][int(s[5:])] if s.startswith('@rule') else mp['sites'][d][s]
   notes.setdefault(loc['line'],[]).append('begin '+n['name']+'; scope end '+n['scope_end'])
  return LEGEND+'\n'+'\n'.join(line+('  # '+' | '.join(dict.fromkeys(notes[i])) if i in notes else '') for i,line in enumerate(text.splitlines(),1))+'\n'

def main():
 ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('output');ap.add_argument('--library');a=ap.parse_args()
 text=Path(a.source).read_text();g,mp,data=notation.parse(text,library=a.library,external_pool=True)
 m=Marks(g).run();p=Path(a.output);p.with_suffix('.loom').write_text(m.annotated(text,mp));p.with_suffix('.json').write_text(json.dumps(m.data(),indent=2)+'\n')
if __name__=='__main__':main()
