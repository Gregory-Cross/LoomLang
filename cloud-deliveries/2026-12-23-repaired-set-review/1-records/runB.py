import sys, json, glob, os, threading, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk
def main():
    out = open(sys.argv[2], 'w')
    for f in sorted(glob.glob(sys.argv[1] + '/*.json')):
        raw = open(f, 'rb').read()
        for ob in ('ordinary', 'linked-exact'):
            a, M = desk.answer(raw, ob)
            r = {k: a[k] for k in ('ending', 'exit', 'stage', 'byte', 'count', 'reason', 'cause') if k in a}
            if a['ending'] != 'refusal':
                r['text'] = a.get('line') or ''.join(desk.render(M)); r['lines'] = r['text'].count('\n'); r['sha256'] = hashlib.sha256(r['text'].encode()).hexdigest()
            out.write(json.dumps([os.path.basename(f)[:-5], ob, r], ensure_ascii=False, separators=(',', ':')) + '\n')
threading.stack_size(512 * 1024 * 1024); t = threading.Thread(target=main); t.start(); t.join()
