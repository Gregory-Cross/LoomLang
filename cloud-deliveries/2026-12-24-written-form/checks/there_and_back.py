"""there_and_back.py DOCUMENTS-FOLDER|draw [FROM TO]: document -> text -> document, byte for byte. With `draw`: drawn documents."""
import collections, json, pathlib, sys
sys.dont_write_bytecode = True
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here.parent / 'tool'), str(here)]
import loomtext as L
def kinds(doc):
    for d in doc['program']['definitions'].values():
        yield 'rules' if 'rules' in d else 'root'
        for s in d['sites'].values(): yield s[1] if s[0] == 'prim' else s[0]
def trip(doc):
    text = L.write(doc); assert L.raw(L.Program(text).doc) == L.raw(doc), 'other bytes'
    assert L.write(L.Program(text).doc) == text, 'the second text differs from the first'
    try:                                          # without the old names: the text has to be stable too
        plain = L.write(doc, True); again = L.Program(plain).doc; same = L.write(again, True) == plain
    except L.Refused as e: return 'plain: ' + ('an old name is one of my names' if 'already' in str(e) else str(e))
    return 'plain: the same text again' if same else 'plain: another text'
if __name__ == '__main__':
    seen, ends, bad = collections.Counter(), collections.Counter(), 0
    if sys.argv[1] == 'draw':
        import draw; docs = ((i, draw.draw(i)) for i in range(int(sys.argv[2]), int(sys.argv[3])))
    else: docs = ((p.parent.name, json.loads(p.read_text())) for p in sorted(pathlib.Path(sys.argv[1]).glob('*/program.json')))
    n = 0
    for name, doc in docs:
        n += 1
        try: ends[trip(doc)] += 1; seen.update(kinds(doc))
        except (L.Refused, AssertionError) as e: bad += 1; print('FAILED', name, e)
    print(n, 'documents,', bad, 'failed'); print(dict(ends)); print(dict(seen)); sys.exit(bad > 0)
