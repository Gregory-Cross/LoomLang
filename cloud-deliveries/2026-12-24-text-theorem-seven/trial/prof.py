import j4,time,joint,sys
t=time.time(); c=j4.cases(int(sys.argv[1]),int(sys.argv[2])); print("made",len(c),round(time.time()-t,1),j4.REF); t=time.time()
import os; os.environ["EV"]="40"
B=int(sys.argv[3]) if len(sys.argv)>3 else 60
tot=0; bad=[]
for i in range(0,len(c),B): bad+=joint.go(c[i:i+B],quiet=i>0); tot+=len(c[i:i+B]); print("  ..",tot,"different",len(bad),round(time.time()-t,1),flush=True)
for b in bad[:6]: print(b)
