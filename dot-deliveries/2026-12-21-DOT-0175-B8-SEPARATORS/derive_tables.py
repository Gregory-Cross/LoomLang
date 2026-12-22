from pathlib import Path
import csv, json, re, collections, hashlib, sys
o=Path(__file__).resolve().parent
s=Path(sys.argv[1])
clauses=list(csv.DictReader((o/'CLAUSES.tsv').open(),delimiter='\t'))
# Exact fragment anchors: copy only the clause-specific source substring selected below.
anchors={
'D01':'ordered obtained naturals','D02':'even if either natural','D03':'result bound R covers','D04':'q=0 and r=n','D05':'The b=1 positive divisor is one','D06':'Use this arm when','D07':'only the obtained identifiers','D08':'work schedule γ','D09':'WorkCheck precedes','D10':'Compare the exact c','D11':'releases the work hold','D12':'replay the scheduled emission','D13':'PairCheck has both','D14':'no separate payload size pass','D15':'rolling remainder','D16':'Eight p-bit fields','D17':'each pass uses at most','D18':'With a proved O(p)','D19':'S={a+4}','D20':'An unknown sign or non-singleton','D21':'Bind max(0','D22':'binding remains required','D23':'no size pass, hold or stage','D24':'Refusals spend neither','D25':'Any scheduled intervention','D26':'Ds is the selected',
'Z01':'Select the zero field','Z02':'preserve the reached divisor','Z03':'a+b+4','Z04':'fixed reference tuple-assembly','Z05':'No digit read','Z06':'Require size- and grant-width','Z07':'checks work then exact construction','Z08':'record both deficits','Z09':'hold the full pair','Z10':'Za is the selected',
'C01':'Use ordinals 0, 1 and 2','C02':'Its payload is the empty tuple','C03':'including on a content hit','C04':'R=3 as the row','C05':'1 when a≠b','C06':'Different validated widths','C07':'Equal widths','C08':'preceding equality evidence','C09':'O(mp) bit operations','C10':'no payload access or result backing','C11':'records work first','C12':'obtain the order witness under it','C13':'Cw is the selected',
'K01':'wrong-kind result is the admitted none','K02':'Dispatch first','K03':'Quote (h(left)','K04':'refusal ends at WorkCheck','K05':'select the admitted none','K06':'Preserve both operand producers','K07':'WK is the scoped',
'R01':'A missing required tariff','R02':'Zero is a valid supplied limit','R03':'absent required limit','R04':'absent handle','R05':'no priority for simultaneous','R06':'entry, literal and local','R07':'with no hold or stage','R08':'Paid reads select obtained','R09':'An operand stop suppresses','R10':'two positions that resolve','R11':'Extension and forwarding add no event','R12':'s+j+1,j+1','R13':'one header and j ordered slots','R14':'payload contribution+2','R15':'bind its payload','R16':'subject of another kind','R17':'child propagates its original','R18':'Apply the kind domain','R19':'bits(0)=1','R20':'canonical zero identity','R21':'b≥2 certifies','R22':'total reproducible descriptor predicate','R23':'work primary whenever positive','R24':'no reservation, stage or release','R25':'reserves the full pair','R26':'including at C=0','R27':'release the work hold last','R28':'Keep that binding','R29':'cumulative paid debit plus','R30':'No pure step adds','R31':'before staging','R32':'The settled charge is zero','R33':'If reached, preserve','R34':'A reached after_commit','R35':'A prior allowance cut','R36':'Ordinary projects','R37':'Linked-exact adds','R38':'final-pair branch','R39':'The chosen trial readings','R40':'supplies no separate paid event','R41':'gives each imported row',
'R42':'An unknown occurrence','R43':'Visit zero','R44':'resolved structural site','R45':'valid positive visit','R46':'Two independent defects',
'L01':'event selection at that boundary','L02':'available pair immediately after','L03':'after applicable cleanup','L04':'zero debit does not supply','L05':'pre-entry report supplies no event','L06':'resolved purchase','L07':'jointly under one matching'
}
anchors['L06']='Resolve each advertised opt-in'
with (o/'EXCERPTS.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['id','file','line','fragment'])
 for c in clauses:
  n=int(c['line']); line=(s/(c['source']+'.md')).read_text().splitlines()[n-1]
  fragment=anchors[c['id']]
  assert fragment in line,(c,fragment)
  w.writerow([c['id'],'docs/spec/evaluator/'+c['source']+'.md',n,fragment])
j=json.loads((o/'FIXED.json').read_bytes())
classes=collections.Counter()
with (o/'OBSERVATION-CLASSES.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['row','ordinary_kind','selected_status','selected_debit','purchased_available','first_stop_site','first_stop_phase'])
 for gid,(a,b) in j['cases'].items():
  p=b.get('projection',{})
  at=next((t for t in b['attempts'] if t['site']=='n0' and t['visit']==1),None)
  tm=next((t for t in b['attempts'] if 'terminal' in t),None)
  if 'report' in b: kind='pre-entry';st='no projection'
  else:
   kind='return' if 'return' in p else p['stop']['kind']+'-'+p['stop']['cause']
   if at is None:st='selected event unreached'
   elif 'Commit' in at['phases']:st='selected commit; '+('later stop' if tm is not None and tm['site']!='n0' else ('post-commit stop' if tm is not None else 'return'))
   elif at.get('terminal',{}).get('at')=='after_full_hold':st='selected before-stage host stop'
   else:st='selected refusal'
  classes[st]+=1
  w.writerow([gid,kind,st,p.get('purchased',{}).get('debit','ABSENT'),p.get('purchased',{}).get('available','ABSENT'),tm['site'] if tm else 'ABSENT',tm['terminal']['at'] if tm else 'ABSENT'])
print(dict(classes))
f=json.loads((o/'MINIMAL.json').read_bytes())
print('comparisons in minima certificates', sum(c['earlier_comparisons']+int(c['result']=='separator') for c in f['certificates'].values()))
m=json.loads((o/'MATRIX.json').read_bytes())
print('fixed ordinary/preentry',sum(x.get('O',0)+x.get('OX',0)>0 for x in m['counts'].values()))
print('fixed extra exact only',sum(x.get('O',0)+x.get('OX',0)==0 and x.get('X',0)>0 for x in m['counts'].values()))
print('fixed only private',sum(x.get('P',0)>0 and x.get('O',0)+x.get('OX',0)+x.get('X',0)==0 for x in m['counts'].values()))
