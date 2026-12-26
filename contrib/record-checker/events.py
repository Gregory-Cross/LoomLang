"""One event: from the moment its site is reached to its payment, its refusal or its interruption.

The order of the steps is EDITION.md, E3-b ("For a known request (w,c) ...", "Natural arithmetic alone
measures ...") and E3-e (the three boundaries of an interruption). The members of the line that no page
names follow what the reference prints (GAPS.md, A1 to A6, A14).
"""
import evidence

ZERO = [0, 0]


class Account:
    """The two allowances. EDITION.md, E3-e: committed_prefix counts Commits, committed_pair sums their debits."""

    def __init__(self, grant):
        self.initial = [grant['W'], grant['C']]
        self.available = self.initial
        self.commits, self.paid, self.latest_debit = 0, ZERO, ZERO

    def pay(self, debit):
        self.available = [self.available[0] - debit[0], self.available[1] - debit[1]]
        self.paid = [self.paid[0] + debit[0], self.paid[1] + debit[1]]
        self.commits += 1
        self.latest_debit = debit


class Event:
    """`activation` is the number of the activation in which the site stands, None for the entry.
    `source` says where the values of the event come from (GAPS.md, A11). `extra` has the members that
    only some events have. `phase` is the last step that was reached, not counting a release."""

    def __init__(self, name, site, visit, activation):
        self.name, self.place, self.visit, self.activation = name, evidence.place(site), visit, activation
        self.source = self.phase = None
        self.fragments, self.holds, self.released = [], [], []
        self.requested = self.deficits = self.debit = None
        self.is_funded = False
        self.terminal, self.extra = {}, {}

    @property
    def stop(self):
        """None after a payment that lets the run go on."""
        return self.terminal.get('stop')

    # The steps

    def quote(self, quote, shown):
        self.requested = [quote.work, quote.construction]
        self.deficits = ZERO
        self.add('Quote', requested=self.requested, **shown)

    def is_refused(self, quote, account, scope, bound_to):
        """Work is tested first, and names the axis also when construction is short too."""
        work, construction = account.available
        self.deficits = [max(0, quote.work - work), max(0, (quote.construction or 0) - construction)]
        if quote.check == 'pair':
            self.add('PairCheck', work_affordable=not self.deficits[0], construction_affordable=not self.deficits[1])
        elif quote.work <= work:
            self.add('WorkCheck', affordable=True)
        elif quote.check == 'work':
            self.add('WorkCheck', affordable=False)
        else:
            widths = evidence.width_evidence(self.name, quote, construction, bound_to)
            self.requested = [quote.work, widths['exact_width']]
            self.deficits = [self.deficits[0], widths['exact_deficit']]
            self.add('WorkCheck', affordable=False, size_pass='unreached', width_evidence=widths)
        if self.deficits == ZERO:
            return False
        self.refuse('work' if self.deficits[0] else 'construction', scope)
        return True

    def is_too_large(self, quote, account, values, size, scope):
        """Add and sub of naturals: with the work held, the digits are read and the size is measured, also
        at C=0. A size that fits writes no ConstructionCheck. A short one gives back the work hold."""
        work, construction = account.available
        held = [quote.work, 0]
        self.holds.append(held)
        self.add('WorkHold', pair=held, unreserved=[work - quote.work, construction])
        self.add('SizePass', construction=size, digit_reads=evidence.size_pass(values))
        self.requested = [quote.work, size]
        if size <= construction:
            return False
        self.deficits = [0, size - construction]
        self.add('ConstructionCheck', affordable=False, deficit=size - construction)
        self.release(held)
        self.refuse('construction', scope)
        return True

    def hold(self, account):
        """The one full hold. It replaces a hold of the work alone, if there is one."""
        replaces = {'replaces': self.holds[0]} if self.holds else {}
        self.holds.append(self.requested)
        self.is_funded = True
        self.add('FullHold', pair=self.requested, unreserved=[have - held for have, held in zip(account.available, self.requested)], **replaces)

    def commit(self, account, stage, activation):
        """Payment and effect together. `activation` is the one that the record names for this event:
        its own, or the first one for the entry (EDITION.md, E3-e, "The top entry event has activation null")."""
        self.debit = self.requested
        account.pay(self.debit)
        paid_event = {**self.place, 'visit': self.visit, 'activation': activation, 'commit_ordinal': account.commits}
        self.add('Stage', **stage)
        self.add('Commit', debit=self.debit, paid_event=paid_event, publication=stage)
        self.terminal['commit'] = paid_event
        return paid_event

    # The ways to stop

    def refuse(self, axis, scope):
        self.terminal['stop'] = {**self.place, 'visit': self.visit, 'phase': self.phase, 'axis': axis, 'limiting_scope': scope}

    def interrupt(self, schedule, account):
        """EDITION.md, E3-e, "The exact after strings are ..."; the stop is BYTE-CASES.md's, member for member."""
        after = schedule['after']
        outstanding = self.requested if after == 'hold' else ZERO
        stop = {**self.place, 'visit': self.visit, 'phase': 'HostStop', 'after': after, 'cause': schedule['cause'],
                'committed_prefix': account.commits, 'committed_pair': account.paid, 'outstanding_at_stop': outstanding}
        if after == 'before-quote':
            self.phase = 'HostStop'         # no fragment, also none for the reads of a formation (GAPS.md, F1)
            self.extra = {'pending_loops': [], 'pending_primitives': []}        # here also if they are empty (GAPS.md, E3)
        elif after == 'hold':
            stop['scheduled_stage'] = 'after_full_hold'
            self.add('HostStop', after=after, cause=schedule['cause'], outstanding=outstanding)
            self.release(outstanding)
        else:
            stop['scheduled_stage'] = 'after_commit'
        self.terminal['stop'] = stop

    def release(self, pair):
        """The last fragment. The event still ended in the phase before it."""
        self.released.append(pair)
        self.fragments.append({'phase': 'Release', 'pair': pair})

    def add(self, phase, **shown):
        self.fragments.append({'phase': phase, **shown})
        self.phase = phase

    def line(self, account, pending):
        """The members of the event line. After every event nothing is held, so `outstanding` is zero."""
        paid = self.debit is not None
        before = [have + debit for have, debit in zip(account.available, self.debit)] if paid else account.available
        return {
            'kind': 'private-event', 'event': self.name, **self.place, 'visit': self.visit, 'activation': self.activation,
            'source': self.source, 'initial': account.initial, 'balances_before': before, 'settled': account.available,
            'committed_prefix_before': account.commits - paid, 'committed_prefix_after': account.commits, 'committed_pair': account.paid,
            'requested': self.requested, 'deficits': self.deficits,
            'debit_attempted': paid, 'attempted_debit': self.debit, 'event_debit': self.debit or ZERO, 'latest_debit': account.latest_debit,
            'holds_reached': self.holds, 'holds_consumed': [self.debit] if paid else [], 'holds_released': self.released, 'outstanding': ZERO,
            'fragments': self.fragments, 'phase': self.phase, 'terminal': self.terminal,
            'held_account': [], 'request_prefix': [], 'trail_prefix': [], **self.extra, **pending}
