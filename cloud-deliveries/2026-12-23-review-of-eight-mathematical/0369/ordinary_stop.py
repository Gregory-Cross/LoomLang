"""python3 ordinary_stop.py AUTHOR_FOLDER TOOLS_FOLDER : x + y and x - y with one work too little and ample construction, x,y in 0..15."""
import sys,os,importlib.util; sys.dont_write_bytecode=True; from collections import Counter
sys.path.insert(0,sys.argv[2]); from capture import capture; from e3 import start
def load(n):
    sp=importlib.util.spec_from_file_location(n[:4],os.path.join(sys.argv[1],n)); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
new,old=load('draw.py'),load('peer-draw.py'); K=Counter()
for op in('add','sub'):
    for x in range(16):
        for y in range(16):
            pr={'entry':'main','definitions':{'main':{'parameters':['x'],'root':'s','sites':{'s':['prim',op,['l','r']],'l':['local','main.x'],'r':['literal','y']}}}}
            d=start(pr,{'y':y},[],x,10,100); raw,e=capture(d); assert raw,e; w='same width' if max(x.bit_length(),1)==max(y.bit_length(),1) else 'different widths'
            for t,m in(('draw.py',new),('peer-draw.py',old)):
                try: m.parse(raw,'E3'); r='drawn'
                except ValueError as z: r='REFUSED: '+str(z)
                K[op,w,t,r]+=1
for k,v in sorted(K.items()): print(v,*k,sep=' | ')
