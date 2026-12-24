"""R3 static checker cost; compiler emission outside timing."""
import pathlib,sys,json,importlib.util,time,statistics,tracemalloc,resource
q=pathlib.Path(sys.argv[1]).resolve();sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine'),str(q/'delivery')]
import checker,a1_emit
spec=importlib.util.spec_from_file_location('ep',q/'delivery/extra-panel.py');ep=importlib.util.module_from_spec(spec);spec.loader.exec_module(ep)
for n,d in ep.docs():
 raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode();c,_=a1_emit.emit(raw,'production')
 times=[]
 for _ in range(3):
  s=time.monotonic();m,e=checker.relation(c,d);times.append(time.monotonic()-s);assert m,e
 tracemalloc.start();m,e=checker.relation(c,d);_,peak=tracemalloc.get_traced_memory();tracemalloc.stop();assert m,e
 print(json.dumps(dict(name=n,text_bytes=len(c),median_seconds=statistics.median(times),times=times,python_peak_bytes=peak,process_maxrss_kb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)
