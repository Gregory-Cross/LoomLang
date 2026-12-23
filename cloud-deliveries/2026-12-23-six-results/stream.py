"""stream.py IMAGE EXPECT.jsonl... -- STARTFILE...: runs each start (ordinary observer), hashes the record line by line,
and prints name, exit, result, W, C, events, bytes, sha256, seconds. Nothing of the contributor is imported."""
import sys, json, subprocess, hashlib, time, threading, pathlib
def go(image, path):
    raw = pathlib.Path(path).read_bytes(); d = json.loads(raw); t = time.time(); h = hashlib.sha256(); n = 0; W = C = E = 0; res = None; stop = None
    p = subprocess.Popen([image, d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    threading.Thread(target=lambda: (p.stdin.write(raw), p.stdin.close()), daemon=True).start()
    for line in p.stdout:
        h.update(line); n += len(line)
        i = line.find(b'"committed_pair":[')
        if i >= 0: W, C = map(int, line[i+18:line.index(b']', i)].split(b','))
        i = line.find(b'"committed_prefix_after":')
        if i >= 0:
            j = i + 25; k = j
            while line[k:k+1].isdigit(): k += 1
            E = int(line[j:k])
        if b'"public-projection"' in line: q = json.loads(line)['projection']; res = q.get('result'); stop = q.get('stop')
    err = p.stderr.read().decode()[:200]; p.wait()
    return dict(name=pathlib.Path(path).stem, exit=p.returncode, result=res, stop=stop, W=W, C=C, E=E, bytes=n, sha256=h.hexdigest(), seconds=round(time.time() - t, 2), err=err)
if __name__ == '__main__':
    for f in sys.argv[2:]: print(json.dumps(go(sys.argv[1], f), ensure_ascii=False), flush=True)
