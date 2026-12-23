import run,generate,resource
old=run.make
def make(f,n):
 d,_,w,v=old('reserved-grounds',2)
 d['batch']='B';d['start']=str(n)
 d['context'].update(admission='',admission_map='',build='',program='')
 d['pool']={'a':1,'b':['case','c',2,0,'a']}
 d['admissions']={'h':'a'};d['offered']=['h'];d['declarations']=[['c',1]]
 p=d['pool'];prev='b';powers=['b']
 for i in range(1,n.bit_length()):
  label=chr(ord('d')+i-1);p[label]=['tuple',[prev,prev]];prev=label;powers.append(label)
 p['t']=['tuple',[powers[i] for i in range(len(powers)) if n>>i&1]]
 d['program']={'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}}}};d['selection']=['d','entry',1];d['builtin_pool']=['t']
 return d,generate.canonical(d),w,v
if __name__=='__main__':
 run.make=make;resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 for n in [100000,100001]:run.emit(run.trial('reserved-short',n))
