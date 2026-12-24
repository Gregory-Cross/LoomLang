"""Frozen draw of E4 operation / ruled-call meetings, not size."""
import draw,copy,json,sys
def meeting(i):
 d=draw.draw(i,'a4-pair');d['batch']='e4-meeting';d['start']=str(i);k=i%10
 # Keep prior structural variants but choose operation by seed group. Unique input number small.
 d['pool']['x']=2+(i//10)%31
 d['pool']['y']=10001
 d['grant']={'W':200000,'C':2000}
 d['context']['schedule']='no-external-interruption'
 s=d['program']['definitions']['d']['sites']
 s['aa']=['literal','x'];s['bb']=['literal','zero']
 op=['divmod','shl','shr','and','or','xor','mul','divmod','shl','divmod'][k]
 if k in [1,8]:d['grant']['W']=4 # two operands and entry, insufficient priced shift
 if k in [2,4,6]:s['bb']=['literal','y'] # far shr; large bitwise/mul
 if k==7: # first argument remains inner, E4 tail handover g→h fails on unwrapped natural
  pass
 s['b']=['prim',op,['aa','bb']]
 if k==9: # first operand with same value as second? division tuple argument to terminal
  d['admissions']['h']='inner'
 if i%37==36 and k not in (1,8):
  d['context']['schedule']=dict(selection=['d','b',1],after='commit',cause='planned stop')
 return d
def examples():
 return [meeting(i) for i in (0,1,2,7,8,9)]
if __name__=='__main__':print(json.dumps(examples(),ensure_ascii=False,indent=2))
