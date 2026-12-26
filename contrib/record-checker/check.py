"""Checks a record of edition 3 of Loom against its start document.

    python3 -I check.py START RECORD [--names today]

RECORD may be - for standard input. Exit 0: accepted. Exit 1: rejected, with the first wrong line and
the rule that it breaks. Exit 2: no answer, because the files could not be used. Without --names today the names of formed
values are the new ones.

A start and an observer leave no choice: at every point exactly one next line is right. So the checker
follows the run from the document (machine.py) and compares the record with it, line by line, from
front to back. It keeps no line, and reads none much further than it can be right. It was written from the pages of the edition, not from an evaluator.

  document.py    reads and checks the start document
  admission.py   the grounds of a refusal before entry, its report, and the screen of the operands
  machine.py     the order of the run: what is evaluated next, and which line comes next
  events.py      one event, from its quote to its payment or its stop
  prices.py      what each operation costs and what it returns
  evidence.py    what an event shows of its operands, its price and its result
  matching.py    the heads of rules
  structure.py   the lines between the events
  projection.py  the last line
  context.py     start_context
  values.py      values and widths
  names.py       everything about the names of values
  compare.py     a given line against the right one
  rules.py       the names of the rules and their pages
"""
import os
import sys
import traceback
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # python3 -I leaves it out
import admission    # noqa: E402
import compare      # noqa: E402
import document     # noqa: E402
import rules        # noqa: E402
from context import start_context   # noqa: E402
from machine import Machine         # noqa: E402

OBSERVERS = ('ordinary', 'linked-exact')
SPARE = 10_000      # bytes that are read beyond the longest line that could be right


class Verdict:
    """`line` is the first wrong line, counted from 1, or one past the end if the record is only too
    short. It is None if the record is accepted, and also if the start could not be used at all.
    `problem` says what is wrong, or for an accepted empty record why nothing is printed."""

    def __init__(self, accepted, line=None, rule=None, problem=None):
        self.accepted, self.line, self.rule, self.problem = accepted, line, rule, problem
        self.source = rules.SOURCES[rule] if rule else None


class NoRecord(Exception):
    """The evaluator prints nothing for this start and observer."""


def next_line(record, form):
    """The next given line, but not much more of it than can be right, so that a line without an end gets
    an answer too. `form(size)` gives the right line. If that is longer than `size` it may be cut, but not
    before that many bytes."""
    size = 2 * len(form(0)) + SPARE
    given = record.readline(size)
    while len(given) == size and not given.endswith(b'\n') and form(size).startswith(given):
        given += record.readline(size)
        size *= 2
    return given


def check(document_bytes, record, names='new'):
    """`record` is a file that is open for reading bytes. It is read once, from front to back."""
    with numerals_of_any_length():
        # The first line holds every part of the document a few times at most, whoever observes.
        first = record.readline(30 * len(document_bytes) + SPARE)
        try:
            start = document.read(document_bytes)
        except document.OtherEdition as error:
            return Verdict(False, problem='The start asks for the profile %s, and this checker knows only those of edition 3.' % error)
        except document.DocumentError as error:
            reason = 'The start document has an error: %s.' % error
            return no_line_is_right(reason) if first else Verdict(True, problem='An empty record is right. ' + reason)
        if not first:
            return empty_record(start)
        named = compare.observer_of(first)
        for observer in [named] if named in OBSERVERS else OBSERVERS:       # if it names none, the comparison says so
            try:
                return follow(record, first, right_lines(start, observer, names))
            except NoRecord as error:
                reason = str(error)
        return no_line_is_right(reason, ' for the observer ' + named if named in OBSERVERS else '')


@contextmanager
def numerals_of_any_length():
    """Python refuses to read or write a number of more than 4300 digits unless it is told otherwise."""
    before = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(0)
    try:
        yield
    finally:
        sys.set_int_max_str_digits(before)


def right_lines(start, observer, names):
    """For each line a function that forms it, see next_line. EDITION.md, E3-d, for the order: the walks
    of the roots, then the grounds, then the screen."""
    try:
        grounds = admission.grounds(start, observer)
    except document.DocumentError as error:
        raise NoRecord('The start document has an error: %s.' % error) from None
    if len(grounds) > 1:
        raise NoRecord('The start is refused on several grounds, among them %s and %s.' % (grounds[0].cause, grounds[1].cause))
    if grounds:
        return iter([lambda size: compare.canonical(admission.report(start, observer, grounds[0]))])
    screened = admission.analysis_below_an_operand(start)
    if screened:
        raise NoRecord('The start is refused because an operand of %s is an analysis.' % screened)
    return lines_of_a_run(start, observer, names)


def lines_of_a_run(start, observer, names):
    machine = Machine(start, observer, names)
    common = {'batch': start.batch, 'start': start.start, 'observer': observer}
    context = start_context(start, machine.catalogue)
    for line in machine.private_lines():
        right = compare.canonical({**common, 'start_context': context, **line})
        yield lambda size, right=right: right
    yield lambda size: compare.canonical({**common, **machine.last_line(size)})


def follow(record, first, forms):
    """Compares line by line. The first line has been read already."""
    number = 0
    for number, form in enumerate(forms, 1):
        given = first if number == 1 else next_line(record, form)
        right = form(len(given))
        if not given:
            return Verdict(False, number, 'too-short', 'The record ends here, but %s must still come.' % compare.summary(compare.read(right.decode())))
        if given != right:
            return Verdict(False, number, *compare.examine(given, right))
    if record.read(1):
        return Verdict(False, number + 1, 'after-the-end', 'The run has ended, but the record goes on.')
    return Verdict(True)


def no_line_is_right(reason, for_whom=''):
    return Verdict(False, 1, 'no-record', 'No line can be right%s. %s' % (for_whom, reason))


def empty_record(start):
    """Nothing tells for which observer an empty record is. It is accepted if it is right for one."""
    reasons = {}
    for observer in OBSERVERS:
        try:
            right_lines(start, observer, 'new')
        except NoRecord as reason:
            reasons[observer] = str(reason)
    if not reasons:
        return Verdict(False, 1, 'too-short', 'The record is empty, but for this start there is one for each observer.')
    return Verdict(True, problem='An empty record is right for the observer %s. %s' % (' and for '.join(reasons), list(reasons.values())[0]))


def main(arguments):
    sys.stdout.reconfigure(errors='backslashreplace')       # a wrong line can hold text that is not Unicode
    names = 'new'
    if arguments[-2:] == ['--names', 'today']:
        names, arguments = 'today', arguments[:-2]
    if len(arguments) != 2:
        print('usage: python3 -I check.py START RECORD [--names today]', file=sys.stderr)
        return 2
    try:
        with open(arguments[0], 'rb') as file:
            start = file.read(document.LARGEST + 1)
        with sys.stdin.buffer if arguments[1] == '-' else open(arguments[1], 'rb') as record:
            verdict = check(start, record, names)
    except OSError as error:
        print(error, file=sys.stderr)
        return 2
    if verdict.accepted:
        print(' '.join(['accepted'] + ([verdict.problem] if verdict.problem else [])))
        return 0
    if verdict.line is None:
        print(verdict.problem, file=sys.stderr)
        return 2
    print('rejected at line %d, rule %s: %s' % (verdict.line, verdict.rule, verdict.problem))
    print('  see ' + verdict.source)
    return 1


if __name__ == '__main__':
    try:
        status = main(sys.argv[1:])
    except Exception:       # such as too little memory: that is no answer, and must not look like one
        traceback.print_exc()
        status = 2
    sys.exit(status)
