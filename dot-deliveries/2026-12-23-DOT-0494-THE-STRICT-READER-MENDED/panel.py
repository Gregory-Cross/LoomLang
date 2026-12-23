import copy,json
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
base={"batch":"D494","start":"baseline","context":{"admission":"A","admission_map":"AM","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"two":2,"three":3},"admissions":{"h":"two"},"offered":["h"],"grant":{"W":1000,"C":100},"declarations":{},"builtin_pool":[],"program":{"entry":"d","definitions":{"d":{"parameters":["x"],"sites":{"l":["local","d.x"]},"root":"l"}}},"selection":["d","l",1]}
def six(i):
 x=copy.deepcopy(base);x['start']=f'six{i}';f=x['program']['definitions'];s=f['d']['sites']
 if i in (1,4):
  f['g']={'parameters':['a'],'sites':{'n':['local','g.r0.entry'] if i==1 else ['literal','two']},'rules':[{'patterns':[['var','entry'] if i==1 else ['con','X.Y',0,[]]],'body':'n'}]}
 if i==2:s['r']=['case','X.Y',0,'l'];f['d']['root']='r'
 if i==3:s.update(r=['case_of','l','X.Y',[[0,'b']],'e'],b=['literal','two'],e=['literal','three']);f['d']['root']='r'
 if i in (5,6):x['pool']['bad']=['case','X.Y',1,0,'two']
 if i==6:x['admissions']['h']='bad'
 return x
