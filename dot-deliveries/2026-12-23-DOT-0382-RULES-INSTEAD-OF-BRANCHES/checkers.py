from starts import *
import sys
def main():
 p=folder('0353');old=load(p/'PROGRAM.json');new=checker_new(old)
 panel=load(p/'PANEL.json')
 with open(P/'CHECKER-COMPARE.jsonl','w') as out:
  for k,name,s in gallery():
   b=checker_new(s);a=modelstart(s);z=modelstart(b)
   print(json.dumps({'family':k,'key':name,'old':a,'new':z,'same':a[0]==z[0] and not a[2] and not z[2],'price_exact':z[1][0]==a[1][0]+2+z[3] and z[1][1]==a[1][1]}),file=out,flush=True)
  def conv(x):return x if type(x)==int else Case(x['case'][0],x['case'][1],conv(x['case'][2])) if type(x)==dict else tuple(map(conv,x))
  for r in panel:
   s=start(old,conv(r['input']),r['key']);b=start(new,conv(r['input']),r['key']);a=modelstart(s);z=modelstart(b)
   print(json.dumps({'family':'pell-panel','key':r['key'],'old':a,'new':z,'same':a[0]==z[0] and not a[2] and not z[2],'price_exact':z[1][0]==a[1][0]+2+z[3] and z[1][1]==a[1][1],'expected':r['expected']}),file=out,flush=True)
if __name__=='__main__':main()
