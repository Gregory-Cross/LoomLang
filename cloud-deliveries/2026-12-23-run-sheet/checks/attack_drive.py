import sys,os,pathlib,time,io,contextlib
which,start,folder,player,secs=sys.argv[1:6]; P=pathlib.Path
sys.path.insert(0,which); import run_sheet as r
if len(sys.argv)>6: r.MOST=int(sys.argv[6])
t0=time.time(); buf=io.StringIO()
try:
    if which.endswith('old'):
        with contextlib.redirect_stdout(buf): s,l=r.run(P(folder),P(start),'ordinary',[sys.executable,'{key}','{observer}','program-stdin','{bytes}'],player,float(secs))
        v=s['ending']
    else: r.LEAD[:]=[sys.executable]; r.SECONDS=float(secs); s,why,_=r.run(start,folder,player); v=s['ended']+' | '+why[-90:]
except (OSError,ValueError,KeyError,TypeError,RecursionError) as e: v='NO SHEET | '+str(e)[-90:]
took=time.time()-t0
wait=float(os.environ.get('LATER','0')); time.sleep(wait)
try:
    with contextlib.redirect_stdout(buf): c=r.check(P(folder)); c=c if type(c) is int else c[0]['ended']
except Exception as e: c='NO: '+str(e)[:60]
print(f"{v} || check: {c} || {took:.1f}s")
