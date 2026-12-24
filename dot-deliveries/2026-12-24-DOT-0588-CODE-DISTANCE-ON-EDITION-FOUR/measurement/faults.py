from measure import *
orig=copy.deepcopy(templates['E4'])
def mutate(case):
 p=copy.deepcopy(orig);ds=p['program']['definitions']
 if case=='D1':ds['xor']['sites']['s0'][1]='or'
 if case=='D2':ds['xor']['sites']['s0'][1]='and'
 if case=='D3':
  s=ds['colParity']['sites'];s['s19']=['local','colParity.p']
  for i in range(20,26):del s['s'+str(i)]
 if case=='D4':
  s=ds['plainWord']['sites'];s['s9']=['literal','true']
  for i in range(10,18):del s['s'+str(i)]
 return p
def go(k,a,exp,mut=None):
 templates['E4']=orig
 x=run('E4',k+'-healthy',a,exp);print(json.dumps(x,ensure_ascii=False),flush=True)
 if mut:
  templates['E4']=mutate(mut)
  x=run('E4',k+'-mutant',a,not exp);print(json.dumps(x,ensure_ascii=False),flush=True)
 templates['E4']=orig
if __name__=='__main__':
 go('D1',certificate([[1,1],[1,1]]),True,'D1')
 go('D2',certificate([[1,1,1]]),True,'D2')
 go('D3',certificate([[1,1,1]]),True,'D3')
 a=certificate([[1,0]]);a['data']['evidence']['lower'][1]=[0,1];go('D4',a,False,'D4')
 # D4 expected positive mutant uses expect_yes=True via negation.
 fresh=certificate([[1,0]]);go('input-control',fresh,True)
 a=copy.deepcopy(fresh);a['data']['evidence']['witness'][1]=[0,1];go('I1',a,False)
 a=copy.deepcopy(fresh);a['data']['evidence']['lower'].pop();go('I2',a,False)
 a=copy.deepcopy(fresh);a['data']['question']['d']=2;go('I3',a,False)
 a=copy.deepcopy(fresh);a['data']['question']['G']=[[0,0]];go('I4',a,False)
