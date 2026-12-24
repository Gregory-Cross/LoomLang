"""Construct example15 starts from the two explicit patch-created inputs."""
import json,pathlib
def starts(root):
 p=pathlib.Path(root)/'tree/examples/15-divisible-by-three'
 for i in (1,2):
  t=json.loads((p/'program.json').read_text());x=json.loads((p/f'input-{i}.json').read_text())
  d=dict(t)
  d['pool']=dict(t['pool']);d['pool']['input-word']=['tuple',['one' if b else 'zero' for b in x['data']]]
  d.update(batch='shelf15',start=f'input-{i}',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),admissions={'h':'input-word'},offered=['h'],grant=x['grant'],selection=['main','entry',1])
  yield d
