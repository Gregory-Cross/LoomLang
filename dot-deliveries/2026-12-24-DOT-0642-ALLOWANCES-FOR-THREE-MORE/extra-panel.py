import pathlib,json,copy
D=pathlib.Path(__file__).parent
Q=pathlib.Path(__import__('sys').argv[1]);old=json.loads((D/'PANEL.json').read_text())
rows=[];mod=json.loads(next((Q/'inputs/examples').glob('12-*/input-2.json')).read_text())['data']
rows.append(dict(number='12',id='12-mod',data=mod,expected=True))
bad=copy.deepcopy(mod);bad['evidence']['rows'][0]['factors'][0][0]=0
rows.append(dict(number='12',id='12-mod-contrast',data=bad,expected=False))
# Same coefficient count/max width, same shift and prime, change constant enough
# to move Eisenstein refusal forward; preserve the good case's arithmetic.
bad=copy.deepcopy(next(r['data']for r in old if r['id']=='12-6-shift1'))
bad['question']['coefficients'][0]+=1
rows.append(dict(number='12',id='12-shift1-contrast',data=bad,expected=False))
# Replay exactly the page reader's chosen inputs, which duplicate primary panel
for i,r in enumerate(json.loads((D/'READER-INPUTS.json').read_text())):
 rows.append(dict(r,id='reader-'+r['number'],expected=True))
(D/'EXTRA-PANEL.json').write_text(json.dumps(rows,indent=2)+'\n')
