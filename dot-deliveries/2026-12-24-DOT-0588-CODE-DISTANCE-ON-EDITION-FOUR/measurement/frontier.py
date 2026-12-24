from measure import *
if __name__=='__main__':
 a=certificate([[1]]);a['data']['question']['d']=0
 for arm in templates: print(json.dumps(run(arm,'early-zero-d',a,False),ensure_ascii=False),flush=True)
 for n in (64,128,256,512,1024):
  a=certificate([[int(j==i) for j in range(n)] for i in range(4)])
  rows=[run(arm,f'n{n}m4',a,True) for arm in templates]
  for row in rows: print(json.dumps(row,ensure_ascii=False),flush=True)
  if all(not x['complete'] for x in rows) or any(x['reason']=='stream cap' for x in rows):break
