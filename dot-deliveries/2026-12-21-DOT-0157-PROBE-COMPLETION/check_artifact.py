"""Check published trace positions independently of the synthetic interpreter."""
from collections import Counter
import json
from pathlib import Path

data = json.loads(Path('COMPLETION.json').read_text(encoding='utf-8'))
rows = data['traces']
assert len(rows) == 180 and len({r['id'] for r in rows}) == 180
groups = Counter((r['case']['probe'], r['case']['requests']) for r in rows)
assert sorted(groups.values()) == [4]*5 + [8]*5 + [10]*5 + [14]*5
for r in rows:
    es = r['events']
    c = r['case']
    close = es.index('answer.close:return') if 'answer.close:return' in es else None
    markers = [i for i, e in enumerate(es) if e.startswith('stdout.marker.')]
    if markers:
        assert close is not None and close < markers[0]
        if c['probe'] == 'natural':
            assert markers[-1] < es.index('requests.finalizer:explicit-close_in_noerr')
        else:
            assert es.index('requests.wrapper:return') < markers[0]
    writes = sum(e.startswith('answer.write.') and e.endswith(':return') for e in es)
    assert writes == r['rows_counted'] == r['answer_rows_with_write_return']
    for i in range(1, writes+1):
        assert es.index(f'answer.write.{i}:return') < es.index(f'count.increment.{i}')
    if 'answer.raise_with_backtrace' in es:
        assert es.index('answer.backtrace:capture') < es.index('answer.close_noerr:attempt') < es.index('answer.raise_with_backtrace')
        assert r['helper_escape'] == r['outer_handler_receives']
    if c['fault'] == 'marker':
        assert r['answer_normal_close_returned'] and r['marker_completed_count'] is None
    if c['fault'] == 'none' and c['requests'] == 0:
        assert r['marker_completed_count'] == 0 and r['explicit_exit'] == 2 and r['diagnostic'] is None
    if c['fault'] == 'open-answer':
        assert 'answer.close_noerr:attempt' not in es and not r['answer_normal_close_returned']
assert sum(r['answer_cleanup'] == 'suppresses-E_CLEANUP_CLOSE' for r in rows) == 60
assert all(v['traces_changed'] > 0 for v in data['mutations'].values())
print('180 positional artifact checks, all pass.')
