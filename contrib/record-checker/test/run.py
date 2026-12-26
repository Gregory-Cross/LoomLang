"""Tests the checker against records of the reference evaluator.

    python3 -I test/run.py EVALUATOR [PROGRAMS [PART ...]]

EVALUATOR is the built reference (reference/ocaml/README.md says how to build it), PROGRAMS
the number of random programs, 5000 if left out. The parts are true, members, lines and neighbours,
and all of them if none is named. They don't depend on each other, so they can run side by side.
Exit 0 if every true record was accepted and every wrong one rejected at its first wrong line.
What was not is listed. Records of more than 60 lines or 1 MB are not altered.

True records come from the reference, with today's names. With the new names they come from
rename.py, because no evaluator prints them yet.
"""
import collections
import io
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import alter        # noqa: E402
import reference    # noqa: E402
import rename       # noqa: E402
import starts       # noqa: E402
from check import check  # noqa: E402

OBSERVERS = ('ordinary', 'linked-exact')
NAMES = ('today', 'new')
LONGEST = 60        # lines of a record that is altered
LARGEST = 1000000   # its bytes
OFTEN = 3           # how often one kind of change of one member is tried
evaluator = None


def begin(path):
    global evaluator
    evaluator = path


def lines_of(record):
    return record.splitlines(keepends=True)


def joined(lines):
    return b''.join(alter.canonical(line) + b'\n' for line in lines)


def true_for_both(document):
    """The true records by observer, if they are small enough to be altered. A start with nothing to alter has none."""
    records = {observer: reference.record(evaluator, document, observer)[1] for observer in OBSERVERS}
    return records if all(r.count(b'\n') <= LONGEST and len(r) <= LARGEST for r in records.values()) else {}


def versions(document, record):
    """The true record under both namings."""
    yield 'today', record
    if record:
        yield 'new', joined(rename.forward(document, [json.loads(line) for line in record.splitlines()]))
    else:
        yield 'new', record


def first_difference(record, truth):
    """The number of the first line that differs. One past the end if the record is only too short."""
    ours, true = lines_of(record), lines_of(truth)
    for number, line in enumerate(ours):
        if number >= len(true) or line != true[number]:
            return number + 1
    return len(ours) + 1


def verdict(document, record, names):
    try:
        return check(document, io.BytesIO(record), names)
    except Exception as error:      # a checker must answer, whatever it is given
        return error


def true_records(item):
    """Every true record must be accepted."""
    name, document = item
    results = []
    for observer in OBSERVERS:
        status, record, _ = reference.record(evaluator, document, observer)
        end = reference.ending(status, record)
        for names, truth in versions(document, record):
            v = verdict(document, truth, names)
            wrong = None if getattr(v, 'accepted', False) else '%s, %s, %s names: %s' % (name, observer, names, describe(v))
            if names == 'new' and record and joined(rename.back(document, [json.loads(line) for line in truth.splitlines()])) != record:
                wrong = '%s, %s: rename.py does not lead back to the record' % (name, observer)
            results.append((end, names, truth.count(b'\n'), wrong))
    return results


def describe(v):
    return 'crash: %r' % v if isinstance(v, Exception) else 'accepted' if v.accepted else 'line %s, %s: %s' % (v.line, v.rule, v.problem)


def judge(document, wrong, truths, names, family, what):
    """(family, what, outcome): noticed at the first wrong line, noticed elsewhere, or not noticed.
    None if nothing is wrong: the start does not say who observes, so a change can lead to the record
    of the other observer. For the same reason the first wrong line is the one up to which the record
    is right for one of the two."""
    if wrong in truths:
        return None
    v = verdict(document, wrong, names)
    if isinstance(v, Exception):
        return family, what, 'crash', describe(v)
    if v.accepted:
        return family, what, 'not noticed', ''
    where = max(first_difference(wrong, truth) for truth in truths)
    return family, what, 'noticed' if v.line == where else 'other line', '' if v.line == where else 'wrong is line %d, but: %s' % (where, describe(v))


def places_to_change(item):
    """What could be changed in the records of one start, to choose from."""
    name, document = item
    found = {}
    for observer, record in true_for_both(document).items():
        for names, truth in versions(document, record):
            lines = [json.loads(line) for line in truth.splitlines()]
            for number, (what, _, _) in enumerate(list(alter.members(lines)) + list(alter.references(lines))):
                found.setdefault((names, what), (name, observer, number))
    return found


def altered_members(task):
    (name, document), wanted = task
    results = []
    records = true_for_both(document)
    truths = both_versions(document, records)
    for observer in OBSERVERS:
        chosen = {(names, number): what for names, what, o, number in wanted if o == observer}
        if not chosen:
            continue
        for names, truth in versions(document, records[observer]):
            lines = [json.loads(line) for line in truth.splitlines()]
            for number, (what, index, wrong) in enumerate(list(alter.members(lines)) + list(alter.references(lines))):
                if (names, number) in chosen:
                    given = joined(lines[:index] + [wrong()] + lines[index + 1:])
                    results.append((names, name, judge(document, given, truths[names], names, 'member', ' '.join(what))))
    return results


def both_versions(document, records):
    """{names: the true records of both observers}"""
    made = {observer: dict(versions(document, record)) for observer, record in records.items()}
    return {names: [made[observer][names] for observer in made] for names in NAMES}


def altered_wholes(item):
    name, document = item
    results = []
    records = true_for_both(document)
    truths = both_versions(document, records)
    for names in NAMES:
        for truth in truths[names]:
            for what, wrong in alter.whole(truth.splitlines()) if truth else ():
                results.append((names, name, judge(document, wrong, truths[names], names, 'line', what)))
            wrong = joined(alter.renamed([json.loads(line) for line in truth.splitlines()]))
            results.append((names, name, judge(document, wrong, truths[names], names, 'line', 'all formed values renamed alike')))
        if truths[names] and all(truths[names]):
            ours, others = map(lines_of, truths[names])
            results.append((names, name, judge(document, b''.join(ours[:-1] + others[-1:]), truths[names], names, 'line', 'the ending for the other observer')))
    return results


def in_context_of(truth, record):
    """The record with the true start_context, so that it doesn't differ in its first line only because of that."""
    if not truth or not record:
        return record
    context = json.loads(lines_of(truth)[0]).get('start_context')
    return joined([{**line, 'start_context': context} if context and 'start_context' in line else line for line in map(json.loads, record.splitlines())])


def neighbour_records(item):
    name, document = item
    results = []
    records = true_for_both(document)
    truths = both_versions(document, records)
    reached = {(line.get('definition'), line.get('occurrence')) for record in records.values() for line in map(json.loads, record.splitlines())}
    seen = set()
    for what, other in alter.neighbours(document, reached) if records else ():
        for at, record in enumerate(true_for_both(other).values()):
            if record not in seen:
                seen.add(record)
                for names, wrong in versions(other, record):
                    results.append((names, name, judge(document, in_context_of(truths[names][at], wrong), truths[names], names, 'neighbour', what)))
    return results


def report(title, results):
    """One paragraph per family. Everything that was not noticed, or noticed at another line, is listed.
    True if there is nothing to list, and something was tested."""
    fine = True
    for names in NAMES:
        mine = [r[:2] + r[2] for r in results if r[0] == names and r[2]]
        kinds = {r[3] for r in mine}
        count = collections.Counter(r[4] for r in mine)
        fine &= bool(mine) and set(count) == {'noticed'}
        print('%s, %s names: %d wrong records from %d starts, %d kinds of change. %s' % (title, names, len(mine), len({r[1] for r in mine}), len(kinds), ', '.join('%s %d' % (k, count[k]) for k in ('noticed', 'other line', 'not noticed', 'crash') if count[k])))
        for outcome in ('not noticed', 'other line', 'crash'):
            by_kind = collections.defaultdict(list)
            for r in mine:
                if r[4] == outcome:
                    by_kind[r[3]].append((r[1], r[5]))
            for kind, where in sorted(by_kind.items()):
                print('  %s: %s (%d, such as %s)%s' % (outcome, kind, len(where), where[0][0], ' ' + where[0][1][:300] if where[0][1] else ''))
        print('  not counted: %d changes that gave a true record again' % sum(r[0] == names and not r[2] for r in results))
    return fine


def true_part(pool, edition, random_ones):
    fine = True
    for title, items in (('Starts of edition 3', edition), ('Starts at and just beyond a limit', list(starts.at_the_limits())), ('Random programs', random_ones)):
        results = [r for some in pool.map(true_records, items, chunksize=4) for r in some]
        print('%s: %d, each for both observers and under both namings: %d records, %d lines' % (title, len(items), len(results), sum(r[2] for r in results)))
        print('  how the runs end: ' + ', '.join('%s %d' % (k, n // 2) for k, n in sorted(collections.Counter(r[0] for r in results).items())))
        print('  accepted %d, rejected %d' % (sum(r[3] is None for r in results), sum(r[3] is not None for r in results)))
        for wrong in [r[3] for r in results if r[3]][:20]:
            print('  REJECTED ' + wrong[:600])
        fine &= bool(results) and all(r[3] is None for r in results)
    return fine


def members_part(pool, edition, random_ones):
    some = edition + random_ones[:400]
    chosen, times = collections.defaultdict(list), collections.Counter()
    for (name, _), found in zip(some, pool.map(places_to_change, some, chunksize=4)):
        for (names, what), (_, observer, number) in found.items():
            if times[names, what] < OFTEN:
                times[names, what] += 1
                chosen[name].append((names, what, observer, number))
    tasks = [(item, chosen[item[0]]) for item in some if item[0] in chosen]
    return report('One member changed', [r for some_ in pool.map(altered_members, tasks) for r in some_])


def lines_part(pool, edition, random_ones):
    return report('Lines or bytes changed', [r for some in pool.map(altered_wholes, edition[::5] + random_ones[:60]) for r in some])


def neighbours_part(pool, edition, random_ones):
    return report('Record of a neighbouring start', [r for some in pool.map(neighbour_records, edition + random_ones[:400], chunksize=2) for r in some])


PARTS = {'true': true_part, 'members': members_part, 'lines': lines_part, 'neighbours': neighbours_part}


def main():
    begin(sys.argv[1])
    programs = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
    edition = list(starts.of_the_edition())
    random_ones = [('random %d' % seed, starts.at_random(seed)) for seed in range(programs)]
    with ProcessPoolExecutor(initializer=begin, initargs=(evaluator,)) as pool:
        fine = {part: PARTS[part](pool, edition, random_ones) for part in sys.argv[3:] or PARTS}
    for part in fine:
        print('%s: %s' % (part, 'as it must be' if fine[part] else 'SOMETHING IS WRONG, see above'))
    return 0 if all(fine.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
