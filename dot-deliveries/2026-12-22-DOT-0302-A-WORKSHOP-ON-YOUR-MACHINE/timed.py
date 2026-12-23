import resource,subprocess,sys,time,json
start=time.monotonic()
p=subprocess.run(["timeout","--kill-after=15",sys.argv[1],*sys.argv[2:]],check=False)
r=resource.getrusage(resource.RUSAGE_CHILDREN)
print(json.dumps({"exit":p.returncode,"wall_s":round(time.monotonic()-start,3),"max_rss_KiB":r.ru_maxrss,"user_s":round(r.ru_utime,3),"sys_s":round(r.ru_stime,3)}),flush=True)
raise SystemExit(p.returncode)
