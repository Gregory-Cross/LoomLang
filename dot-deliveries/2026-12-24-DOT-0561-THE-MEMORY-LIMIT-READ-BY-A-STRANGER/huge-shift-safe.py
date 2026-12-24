"""No large shift executed: use a bound that necessarily refuses before allocation."""
import sys,json
sys.path.insert(0,sys.argv[1]);from alive import Run
# For b<=64 alive uses formula below, continued as an exact natural formula.
# No arithmetic result is constructed. c is symbolic exact width.
y=2**64; b=y.bit_length();a=1;r=a+2**b-1
W=a+b+r+4*(2*(r+2)).bit_length()+b+1+r
rows=[]
for x in [0,1]:
  c=1 if x==0 else a+y
  for C,L in [(0,1),(c,1)]:
    doc={'grant':{'W':W+3,'C':C,'L':L},'declarations':{},'pool':{'x':x,'y':y},'program':{'entry':'main','definitions':{'main':{'parameters':['p'],'root':'s','sites':{'s':['prim','shl',['a','b']],'a':['local','main.p'],'b':['literal','y']}}}},'admissions':{'h':'x'},'offered':['h'],'context':{'schedule':'none'}}
    got=Run(doc).run()
    rows.append({'x':x,'y':y,'b':b,'r':r,'work':W,'construction':c,'grantC':C,'L':L,'expected_axis_conditional_formula':'construction' if C<c else 'live','author_axis':got.end['stop']['axis'],'paid':got.paid,'peak':got.largest})
print(json.dumps(rows,indent=2))
