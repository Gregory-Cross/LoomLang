"""Damaged start documents: one member of a good start is changed, left out or added.

    python3 -I test/damaged.py EVALUATOR [HOW MANY]

Many of them are no start at all, and the evaluator prints nothing. Others are refused before
entry, and some still run. Whatever the evaluator prints, the checker must accept it, and for
a start that has a record for each observer it must reject an empty one.
"""
import collections
import io
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import alter        # noqa: E402
import reference    # noqa: E402
import run          # noqa: E402
import starts       # noqa: E402


def damage(seed, documents):
    """(what was changed, the damaged document)"""
    draw = random.Random(seed).random
    start = json.loads(documents[int(draw() * len(documents))])
    places = [p for p in alter.places(start) if p[0] not in (('batch',), ('start',))]     # the evaluator is asked by these two
    path, value = places[int(draw() * len(places))]
    kinds = list(alter.changes(value)) + [('left out', alter.LEFT_OUT)] * isinstance(path[-1], str)
    labels = list(start['pool'])
    if isinstance(value, str) and draw() < .5:
        kinds = [('another label', labels[int(draw() * len(labels))])]
    what, wrong = kinds[int(draw() * len(kinds))]
    return '%s %s' % (alter.name_of(path), what), starts.text(alter.put(start, path, wrong))


def try_one(item):
    """(what was changed, how the runs end, wrong answers)"""
    what, document = item
    records = {observer: reference.record(run.evaluator, document, observer) for observer in run.OBSERVERS}
    ends = [reference.ending(status, record) for status, record, _ in records.values()]
    wrong = []
    for observer, (_, record, _) in records.items():
        for names, truth in run.versions(document, record):
            v = run.verdict(document, truth, names)
            if not getattr(v, 'accepted', False) and not (asks_for_another_edition(document) and v.line is None):
                wrong.append('%s, %s names: %s' % (observer, names, run.describe(v)))
    if all(record for _, record, _ in records.values()) and run.check(document, io.BytesIO()).accepted:
        wrong.append('an empty record was accepted, but there is one for each observer')
    return what, ends, wrong


def asks_for_another_edition(document):
    """The evaluator knows more profiles than edition 3 has. The checker answers that it does not."""
    try:
        return json.loads(document)['context']['descriptors']['profile'] not in ('a3a-pair', 'a3b-pair')
    except (KeyError, TypeError):
        return False


def main():
    documents = [document for _, document in starts.of_the_edition()] + [starts.at_random(seed) for seed in range(300)]
    items = [damage(seed, documents) for seed in range(int(sys.argv[2]) if len(sys.argv) > 2 else 5000)]
    with ProcessPoolExecutor(initializer=run.begin, initargs=(sys.argv[1],)) as pool:
        results = list(pool.map(try_one, items, chunksize=8))
    print('Damaged start documents: %d, each for both observers and under both namings' % len(items))
    print('  how the runs end: ' + ', '.join('%s %d' % pair for pair in sorted(collections.Counter(end for _, ends, _ in results for end in ends).items())))
    print('  of another edition, where the checker only says so: %d' % sum(asks_for_another_edition(document) for _, document in items))
    bad = [(what, wrong) for what, _, wrong in results if wrong]
    print('  starts with a wrong answer: %d' % len(bad))
    for what, wrong in bad[:40]:
        print('  WRONG %s: %s' % (what, wrong[0][:400]))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
