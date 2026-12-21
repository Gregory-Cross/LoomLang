#!/usr/bin/env python3
"""Bounded desk replay of two local meter histories and a third create/entry."""
import argparse
import json
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

PIN = '554bea9417426cbcedfb2d0117e2b274058d5a66'
MAX_REQUESTS, MAX_INSPECTIONS, MAX_VARIANTS = 9, 256, 12
EVENTS = {'A': ('Entry', 'Variable', 'Return', 'Call'),
          'B': ('Call', 'Return', 'Entry', 'Variable'), 'C': ('Entry',)}
ACTIVE_INVOICE = {'Entry': (0,0,0,1,1), 'Variable': (0,0,0,1,1),
                  'Call': (0,0,0,1,1), 'Return': (0,0,0,0,0)}
COSTS = {'A': (1,1,0,1), 'B': (1,0,1,1), 'C': (1,)}
DESCS = {
    'shared_cells': 'A and B share one slot; B initialization overwrites A.',
    'mutable_saved_balance': 'Positive debit updates the old balance container in place; prior accounting observations retain it.',
    'leaked_stop': 'The first stop globally rejects a request on any still-running meter, without latching there.',
    'global_callback_suppression': 'After any stop, later affordable payments still debit but return an empty result without calling build.',
    'lazy_observation': 'Capture a meter to reread later, rather than retaining its returned balance and stop.',
    'charge_return': 'Raise the Return work component to one.',
    'replace_first_failure': 'A request after a stop re-latches a zero-debit failure at the new event/location with its new invoice.',
    'reset_on_create': 'Creating a meter resets other live cells to their own original budget.',
    'copy_reads': 'Copy all exposed records at save time, preserving their mathematical field values.',
    'replace_equal_on_free': 'After a running, affordable free request, publish a newly made but equal accounting value.',
}
assert len(DESCS) <= MAX_VARIANTS
STAGES = ('AB.create',) + tuple(f'AB.pay{i}' for i in range(1, 9)) + ('C.create', 'C.pay1')
CODE = 'fuel.insufficient'


def loc(name, j):
    return (name, j)


def note_stop(event, invoice, site, balance):
    return (CODE, invoice, event, site, 0, balance)


def frozen_stop(stop):
    if stop is None:
        return None
    return stop[:-1] + (tuple(stop[-1]),)


@dataclass
class Cell:
    balance: object
    stop: object = None


class Direct:
    # A materialized transition/retention model of the displayed OCaml source.
    def __init__(self, variant):
        self.variant = variant
        self.cells, self.original = {}, {}
        self.first_global = None
        self.block_all_callbacks = False

    def account(self, budget, used, remaining):
        parts = (budget, used, remaining)
        return list(parts) if self.variant == 'mutable_saved_balance' else parts

    def create(self, name, budget):
        fresh = self.account(budget, 0, budget)
        if self.variant == 'reset_on_create':
            for old, b in self.original.items():
                self.cells[old].balance, self.cells[old].stop = self.account(b,0,b), None
        self.original[name] = budget
        if name == 'B' and self.variant == 'shared_cells':
            self.cells['A'].balance, self.cells['A'].stop = fresh, None
            self.cells[name] = self.cells['A']
        else:
            self.cells[name] = Cell(fresh)

    def getters(self, cell):
        if cell.stop is not None:
            return (cell.stop[-1], cell.stop)
        return (cell.balance, None)

    @staticmethod
    def freeze(shot):
        balance, stop = shot
        return (tuple(balance), frozen_stop(stop))

    def live(self,name):
        return self.freeze(self.getters(self.cells[name]))

    def save(self,name):
        cell = self.cells[name]
        if self.variant == 'lazy_observation':
            return cell
        shot = self.getters(cell)
        if self.variant == 'copy_reads':
            bal, stop = shot
            new_b = tuple(x for x in bal)
            new_s = None if stop is None else tuple(list(stop[:-1]) + [tuple(y for y in stop[-1])])
            return (new_b, new_s)
        return shot

    def reread(self,saved):
        return self.freeze(self.getters(saved) if isinstance(saved, Cell) else saved)

    def pay(self,name,i):
        cell = self.cells[name]
        event = EVENTS[name][i-1]
        invoice = (0,0,0,1,1) if self.variant == 'charge_return' and event == 'Return' else ACTIVE_INVOICE[event]
        site = loc(name,i)
        if cell.stop is not None:
            if self.variant == 'replace_first_failure':
                cell.stop = note_stop(event,invoice,site,cell.balance)
            return (invoice,'error',frozen_stop(cell.stop),0,None)
        if self.variant == 'leaked_stop' and self.first_global is not None:
            return (invoice,'error',frozen_stop(self.first_global),0,None)
        budget,used,remaining = cell.balance
        cost = invoice[-1]
        if remaining < cost:
            cell.stop = note_stop(event,invoice,site,cell.balance)
            if self.first_global is None:
                self.first_global = cell.stop
            self.block_all_callbacks = True
            return (invoice,'error',frozen_stop(cell.stop),0,None)
        if cost != 0:
            if self.variant == 'mutable_saved_balance':
                cell.balance[:] = (budget, used+cost, remaining-cost)
            else:
                cell.balance = self.account(budget, used+cost, remaining-cost)
        elif self.variant == 'replace_equal_on_free':
            cell.balance = tuple(x for x in cell.balance)
        if self.variant == 'global_callback_suppression' and self.block_all_callbacks:
            return (invoice,'ok',None,0,None)
        # Pure callback: observes the committed balance and returns its unique label.
        return (invoice,'ok',f'{name}{i}',1,self.live(name)[0])


def prefix_ref(name,budget,n):
    # Separate calculation: derive over-budget position from all prefix sums,
    # then construct failure and successful labels without a state transition.
    costs = COSTS[name]
    requested_sums = tuple(sum(costs[:i]) for i in range(n+1))
    failed = next((i for i,x in enumerate(requested_sums) if x > budget), None)
    paid = n if failed is None else failed-1
    used = requested_sums[paid]
    accounting = (budget, used, budget-used)
    stopped, last = None, None
    if failed is not None:
        failed_bill = (0,0,0,costs[failed-1],costs[failed-1])
        stopped = ('fuel.insufficient',failed_bill,EVENTS[name][failed-1],(name,failed),0,accounting)
    if n:
        this_bill = (0,0,0,costs[n-1],costs[n-1])
        last = ((this_bill,'ok',name+str(n),1,accounting) if failed is None
                else (this_bill,'error',stopped,0,None))
    return {'view': (accounting,stopped), 'pay': last,
            'callback_labels': tuple(name+str(j) for j in range(1,paid+1)),
            'paid_prefix': paid}


def all_schedules():
    for a_positions in combinations(range(8),4):
        yield ''.join('A' if j in a_positions else 'B' for j in range(8))


def make_reference():
    lookup = {}
    for scope,costs in COSTS.items():
        for budget in range(5):
            lookup[(scope,budget)] = [prefix_ref(scope,budget,i) for i in range(len(costs)+1)]
    return lookup


def run_one(variant,budget_a,budget_b,schedule,histories,stats=None):
    a = Direct(variant)
    a.create('A',budget_a)
    a.create('B',budget_b)
    saved, first, by_channel = [], None, set()
    inspected, fresh, requests = 0, 0, 0
    budgets, counts = {'A':budget_a,'B':budget_b,'C':budget_a}, dict.fromkeys('ABC',0)
    callback_counts = dict.fromkeys('ABC',0)

    def lookup(name):
        return histories[(name,budgets[name])][counts[name]]

    def diff(stage,channel,name,want,got,origin=None):
        nonlocal first
        if got == want:
            return
        by_channel.add(channel)
        if first is None:
            first = {'stage':stage,'boundary':STAGES[stage],'channel':channel,
                     'scope':name,'saved_at':origin,'expected':want,'observed':got}

    def observe(stage,names):
        nonlocal inspected, fresh
        for name in names:
            want = lookup(name)
            diff(stage,'fresh',name,want['view'],a.live(name))
            fresh += 1
            diff(stage,'callback_count',name,want['paid_prefix'],callback_counts[name])
            saved.append((stage,name,a.save(name),want['view']))
        for origin,name,value,expected_view in saved:
            diff(stage,'retained',name,expected_view,a.reread(value),origin)
            inspected += 1
            assert inspected <= MAX_INSPECTIONS, ('CAPPED: saved-pair inspections',inspected)

    def pay(stage,name):
        nonlocal requests
        counts[name] += 1
        requests += 1
        assert requests <= MAX_REQUESTS, ('CAPPED: requests',requests)
        i = counts[name]
        obs = a.pay(name,i)
        ref = lookup(name)
        callback_counts[name] += obs[3]
        diff(stage,'quote',name,ref['pay'][0],obs[0])
        diff(stage,'pay',name,ref['pay'][1:],obs[1:])
        if stats is not None:
            stats['requests'] += 1
            stats['requests_'+name] += 1
            if obs[1] == 'ok':
                assert obs[3] == 1 and obs[2] == ref['callback_labels'][-1]
                stats['callbacks'] += 1
                stats['callbacks_'+name] += 1
                if EVENTS[name][i-1] == 'Return' and obs[4][-1] == 0:
                    stats['free_at_running_zero'] += 1
            else:
                assert obs[3] == 0 and obs[2][-2] == 0
                if obs[2][3] == (name,i):
                    stats['first_stops'] += 1
                    stats['first_stops_'+name] += 1
                else:
                    stats['repeat_stops'] += 1
                    if EVENTS[name][i-1] == 'Return':
                        stats['free_after_stop'] += 1

    observe(0,'AB')
    for boundary,name in enumerate(schedule,1):
        pay(boundary,name)
        observe(boundary,'AB')
    a.create('C',budget_a)
    observe(9,'ABC')
    pay(10,'C')
    observe(10,'ABC')
    assert (requests,inspected,fresh)==(9,135,24)
    return first,by_channel,inspected,fresh


def experiment():
    histories = make_reference()
    stats = Counter()
    traces, controls = [], {}
    prefixes = list(all_schedules())
    assert len(prefixes)==70 and prefixes==sorted(set(prefixes))
    for variant,desc in DESCS.items():
        controls[variant] = {'semantics':desc,'first_stage_by_trace':[],
                             'minimum_witness':None,'differing_traces_by_channel':Counter()}
    for a in range(5):
        for b in range(5):
            for merge in prefixes:
                trace = (a,b,merge)
                traces.append(trace)
                mismatch, chans, retained, fresh = run_one('reference',a,b,merge,histories,stats)
                assert mismatch is None, ('reference discrepancy',trace,mismatch)
                stats['retained_inspections'] += retained
                stats['fresh_meter_observations'] += fresh
                for variant in controls:
                    obs, chans, _, _ = run_one(variant,a,b,merge,histories)
                    row = controls[variant]
                    stage = -1 if obs is None else obs['stage']
                    row['first_stage_by_trace'].append(stage)
                    row['differing_traces_by_channel'].update(chans)
                    if obs is not None:
                        cand = dict(trace=trace,requests_sent=stage if stage<9 else stage-1,
                                    prefix=merge[:stage] if stage<9 else merge,
                                    **obs)
                        prev = row['minimum_witness']
                        if prev is None or (cand['stage'],trace) < (prev['stage'],prev['trace']):
                            row['minimum_witness'] = cand
    assert len(traces)==1750 and len(set(traces))==1750
    assert stats['requests']==15750 and stats['callbacks']==10150
    assert stats['first_stops']==2450 and stats['repeat_stops']==3150
    assert stats['free_at_running_zero']==700 and stats['free_after_stop']==1050
    for k,c in controls.items():
        c['differing_traces'] = sum(x>=0 for x in c['first_stage_by_trace'])
        c['indistinguishable'] = not c['differing_traces']
        c['first_stage_histogram'] = dict(sorted(Counter(c['first_stage_by_trace']).items()))
        assert c['indistinguishable'] == (k in ('copy_reads','replace_equal_on_free')), k
    return {'schema':'loom-desk-meter-snapshots/1',
            'pin':PIN,
            'scope':'Serial structural known-bill desk model only, no native or OS run.',
            'events':EVENTS,
            'boundaries':STAGES,
            'limits':{'requests_per_trace':MAX_REQUESTS,'retained_pair_inspections_per_trace_per_model':MAX_INSPECTIONS,
                      'variant_models':MAX_VARIANTS},
            'used':{'traces':len(traces),'requests_per_trace':9,'retained_pair_inspections_per_trace_per_model':135,
                    'fresh_meter_observations_per_trace_per_model':24,'variant_models':len(controls),
                    'variant_trace_comparisons':len(controls)*len(traces),'capped':False},
            'legend':{'trace_key':'[budgetA,budgetB,schedule]; budgetC = budgetA',
                      'join':'A/B local index = number of occurrences of its letter in schedule[:boundary] at boundaries 0..8. At boundary 9 both indices are 4 and C index is 0; at boundary 10 C index is 1. Use local_histories[scope][budget][local_index].',
                      'view':'[[budget,used,remaining], option(stop)]',
                      'stop':'[code,[A,R,T,W,total],event,[scope,local_index],failed_debit,accounting]',
                      'pay':'[[A,R,T,W,total], status, label on success or full stop, callback_count, callback balance or null]',
                      'stage_by_trace':'-1 = complete agreement, other number indexes boundaries; arrays align with trace_keys.',
                      'minimum_witness_order':'Fewest boundary advances first; ties by budget A, budget B, lexicographic complete schedule.',
                      'retained_inspection':'One saved accounting/stop pair for one meter at one later or same boundary, 135 per trace including C creation and C pay.'},
            'local_histories':{name:{str(b):histories[(name,b)] for b in range(5)} for name in 'ABC'},
            'trace_keys':traces,'baseline_counts':dict(sorted(stats.items())),
            'mutations':controls}


def main():
    p=argparse.ArgumentParser()
    q=p.add_mutually_exclusive_group(required=True)
    q.add_argument('--write',type=Path)
    q.add_argument('--verify',type=Path)
    a=p.parse_args()
    result=experiment()
    encoded=json.dumps(result,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n'
    if a.write:
        a.write.write_bytes(encoded.encode('ascii'))
    else:
        assert a.verify.read_bytes()==encoded.encode('ascii'), 'serialized replay differs'
    print('Baseline:',json.dumps(result['baseline_counts'],sort_keys=True))
    for key,row in result['mutations'].items():
        first=row['minimum_witness']
        print(key,row['differing_traces'],dict(sorted(row['differing_traces_by_channel'].items())),
              None if first is None else (first['stage'],first['trace'],first['channel'],first['scope'],first['saved_at']))
    print('PASS: 1,750 baseline traces; 17,500 altered/control traces; byte-replay when requested. No caps.')

if __name__=='__main__':
    main()
