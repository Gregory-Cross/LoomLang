"""runs.py IMAGE STARTDIR OUTFILE KEY...: run whole starts, stream the record (never stored), own reading of price, answer, digest.
Peak memory is VmHWM of the evaluator process itself (read from /proc), not the ru_maxrss of a wait, which also counts the launcher's image before exec."""
import sys, json, hashlib, subprocess, time, threading, os
if __name__ == '__main__': image, sd, of = sys.argv[1:4]
def go(key):
    raw = open(f'{sd}/{key}.json', 'rb').read(); d = json.loads(raw); t = time.time()
    p = subprocess.Popen([image, d['batch']+'/'+d['start'], 'ordinary', 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1 << 20)
    hwm = [0]; stop = threading.Event()
    def watch():
        while not stop.is_set():
            try:
                s = open(f'/proc/{p.pid}/status').read()
                if 'VmHWM' in s: hwm[0] = max(hwm[0], int(s.split('VmHWM:')[1].split()[0]))
            except OSError: return
            stop.wait(.01 if time.time()-t < 5 else .5)
    w = threading.Thread(target=watch); w.start()
    def feed(): p.stdin.write(raw); p.stdin.close()
    threading.Thread(target=feed).start()
    h = hashlib.sha256(); n = b = ev = 0; last = lastev = None
    for l in p.stdout:
        h.update(l); n += 1; b += len(l); last = l
        if l.startswith(b'{') and b'"kind":"private-event"' in l: ev += 1; lastev = l
    rc = p.wait(); err = p.stderr.read(); stop.set(); w.join()
    r = dict(key=key, exit=rc, doc=hashlib.sha256(raw).hexdigest(), record=h.hexdigest(), bytes=b, lines=n, events=ev, seconds=round(time.time()-t, 1), hwm_kib=hwm[0], stderr=err.decode()[:200])
    try:
        x = json.loads(last); r['answer'] = x['projection'].get('result', x['projection']) if 'projection' in x else x.get('kind')
        r['WC'] = json.loads(lastev)['committed_pair']
    except Exception as e: r['note'] = repr(e)[:80]
    return r
if __name__ == '__main__':
    with open(of, 'a', buffering=1) as f:
        for k in sys.argv[4:]:
            r = go(k); f.write(json.dumps(r)+'\n'); print(r['key'], r['exit'], r.get('answer'), r.get('WC'), r['bytes'], r['seconds'], r['hwm_kib'], flush=True)
