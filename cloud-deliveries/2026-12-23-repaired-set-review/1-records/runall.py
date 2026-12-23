import sys, json, glob, os, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk
def main():
    out = open(sys.argv[2], 'w')
    for f in sorted(glob.glob(sys.argv[1] + '/*.json')):
        raw = open(f, 'rb').read()
        for ob in ('ordinary', 'linked-exact'):
            try: a, _ = desk.answer(raw, ob)
            except AssertionError as e: a = {'ending': 'INTERNAL', 'reason': repr(e)}
            out.write(json.dumps([os.path.basename(f)[:-5], ob, a], ensure_ascii=False, separators=(',', ':')) + '\n')
threading.stack_size(512 * 1024 * 1024); t = threading.Thread(target=main); t.start(); t.join()
