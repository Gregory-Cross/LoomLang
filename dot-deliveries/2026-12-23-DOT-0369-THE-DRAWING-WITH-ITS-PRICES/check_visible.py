"""Author-side independent extraction of displayed numbers from SVG; not a semantic verifier."""
import json,re,sys,pathlib,xml.etree.ElementTree as ET
p=pathlib.Path(sys.argv[1]);w=p/'work'
def flat(s):return ''.join(s.split())
def amount(v):return ','.join('–' if x is None else str(x) for x in v)
for f in sorted((w/'records').glob('*.jsonl')):
 r=list(map(json.loads,f.read_text().splitlines()))
 t=[x.text or '' for x in ET.parse(w/'images'/(f.stem+'.final.svg')).getroot().iter('{http://www.w3.org/2000/svg}text')]
 checks=0;groups=[];head=[]
 def test(b):
  global checks
  assert b,(f.stem,t[:15])
  checks+=1
 if r[0]['kind']=='pre-entry':
  q=flat(''.join(t));test('Refusedbeforethestart.Noevent,nothingpaid.' in q);test(flat(r[0]['report']['cause']) in q)
  print(f.stem,'pre-entry',checks,flush=True);continue
 for a in t:
  m=re.match(r'^(\d+)(?:–(\d+))?\. (.*)',a)
  if m and int(m[1])==(groups[-1][1]+1 if groups else 1):groups.append([int(m[1]),int(m[2] or m[1]),[m[3]]])
  elif groups:groups[-1][2].append(a)
  else:head.append(a)
 body=r[:-1];h=flat(''.join(head));start=body[0]['initial'];end=body[-1].get('settled',body[-1].get('available'))
 paid=[x for x in body if 'commit' in x.get('terminal',{})];total=[sum(x['event_debit'][i] for x in paid) for i in (0,1)]
 test([x-y for x,y in zip(start,end)]==total);test('Allowed'+amount(start) in h);test('leftattheend'+amount(end) in h);test('Totalpaid'+amount(total) in h)
 test(str(len(paid))+'paidevents.' in h);test(groups[0][0]==1 and groups[-1][1]==len(body))
 if 'available' in r[-1]['projection']:test('paid'+amount(r[-1]['projection']['selected_debit'])+',thenleft'+amount(r[-1]['projection']['available']) in h)
 if len(groups)<len(body):test(str(len(body)-len(groups))+'individuallinerowsomitted.' in h)
 for lo,hi,tt in groups:
  s=flat(''.join(tt));xs=body[lo-1:hi];b=xs[-1].get('settled',xs[-1].get('available'));test('left'+amount(b) in s)
  events=[x for x in xs if 'commit' in x.get('terminal',{})]
  if len(xs)>1:
   test(str(len(events))+'paid' in s);test('together'+amount([sum(x['event_debit'][i] for x in events) for i in (0,1)]) in s)
  else:
   x=xs[0];test(flat(x['site']) in s)
   if x['kind']=='private-structure':test('noprice' in s)
   elif events:test('paid'+amount(x['event_debit']) in s)
   else:test('NOTPAID;requested'+amount(x['requested']) in s)
 print(f.stem,'lines',len(body),'groups',len(groups),'paid',len(paid),'W,C',total,'left',end,'checks',checks,flush=True)
