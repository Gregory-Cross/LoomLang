from machines import machines,compile
import copy
for label,edit in [
 ('zero arity',lambda x:x['states'][0].__setitem__('arity',0)),
 ('unknown target',lambda x:x['states'][0].__setitem__('target',999)),
 ('bad parameter',lambda x:x['states'][0].__setitem__('result',['p',999])),
 ('wrong initial',lambda x:x['initial'].append(1)),
 ('wrong countdown',lambda x:x['states'][0]['args'].__setitem__(0,['lit',1])),
]:
 m=copy.deepcopy(machines()[0]);edit(m)
 try:compile(m,'dispatch')
 except ValueError as e:print(label,'refused:',e)
 else:raise AssertionError(label)
