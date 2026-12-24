# Run in scratch with a materialized patch tree; existing E3 imports are available via LEAN_PATH.
import pathlib,subprocess,os,resource,sys
root=pathlib.Path(sys.argv[1]).resolve(); lean=pathlib.Path(sys.argv[2]).resolve(); out=pathlib.Path(sys.argv[3]).resolve();out.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(8<<30,8<<30))
prefix='LoomE3/Programs/Shortest/'
names=['WalkMath','ShortestShelf','Helpers','Join','FiniteLoop','MaskLocal','JoinR1','LocalEdge','WalkInvariant','JoinR2','WalkLoop','Fields','OuterGuards','ArrayGuards','FiniteGuards','ShelfSound']
env={**os.environ,'LEAN_PATH':str(out)+':'+os.environ['LEAN_PATH'],'LEAN_NUM_THREADS':'1'}
for name in names:
 f=prefix+name; dest=out/(f+'.olean');dest.parent.mkdir(parents=True,exist_ok=True)
 print('BUILD',f,flush=True)
 subprocess.run([str(lean),'-j1','-s131072','-o',str(dest),f+'.lean'],cwd=root,env=env,timeout=120,check=True)
