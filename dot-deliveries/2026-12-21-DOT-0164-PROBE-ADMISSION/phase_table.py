"""Frozen desk phase-table predictions for the fixed 120-row panel."""
from itertools import product
from pathlib import Path
import argparse
import json

SOURCES = {'identity.loom':'def main[x]=x\n', 'missing.loom':'def main[x]=missing\n',
           'syntax.loom':'def main[x]=\n'}
ORDERS = (tuple(SOURCES), ('main','absent'), ('0','00','','q'), ('0','1','2','','q'))
CLASSES = ('fuel-empty','fuel-nondigit','reader-syntax','body-refused','entry-refused',
           'argument-empty','argument-nondigit','entry-stop','variable-stop','returned')
PHASES = ('fuel_conversion','source_read','reader','checker','argument_conversion',
          'run','entry','variable','return')
PREFIX = (1,1,3,4,4,5,5,7,8,9)
EMPTY = 'empty decimal natural'
NONDIGIT = 'expected only ASCII decimal digits'


def fixtures():
    return [[f'r{i:03}', 'primitives', *coords, '-'] for i, coords in
            enumerate(product(*ORDERS), 1)]


def phase_table(fields):
    ident, mode, source, selected, argument, fuel, preload = fields
    assert (mode, preload) == ('primitives','-')
    if fuel == '':             idx = 0
    elif fuel == 'q':          idx = 1
    elif source == 'syntax.loom':   idx = 2
    elif source == 'missing.loom':  idx = 3
    elif selected == 'absent': idx = 4
    elif argument == '':       idx = 5
    elif argument == 'q':      idx = 6
    else:                     idx = 7 + int(fuel)
    error = {0:EMPTY,1:NONDIGIT,2:'read.syntax',5:EMPTY,6:NONDIGIT}.get(idx)
    kind = None if error is None else ('Failure' if idx == 2 else 'Invalid_argument')
    reached = list(PHASES[:PREFIX[idx]])
    budget = None if idx in (0,1) else int(fuel)
    used = None if budget is None else (0 if idx < 8 else idx-7)
    tally = None if budget is None else [used,budget-used]
    public, refusal, written = None,None,None
    if idx == 3:
        refusal = {'code':'resolve.unbound_variable','facts':[['name','missing']],
                   'location':'0:[]@12'}
        public = ['refused','resolve.unbound_variable:name=missing','0:[]@12','-','-',f'0,{budget}','0','-']
    elif idx == 4:
        refusal = {'code':'invoke.entry_missing','facts':[['name','absent']], 'location':'entry'}
        public = ['refused','invoke.entry_missing:name=absent','entry','-','-',f'0,{budget}','0','-']
    elif idx == 7:
        public = ['fuel.insufficient','entry','0:-@-','0,0,0,1,1','0','0,0','1','-']
    elif idx == 8:
        public = ['fuel.insufficient','variable','0:[]@12','0,0,0,1,1','0','1,0','1','-']
    elif idx == 9:
        public = ['returned','N0','-','-','-','2,0','1','-']
    if public is not None:
        written = ident + '\t' + '|'.join(public) + '\n'
    reader_refusal = None if idx!=2 else {'code':'read.syntax','expected':'expression',
                                           'actual':'end_of_source','position':[13,2,1]}
    return {'class':CLASSES[idx], 'reached':reached, 'balance':tally, 'fields':public,
            'refusal':refusal, 'reader_refusal':reader_refusal, 'construction_writes':[],
            'line':written, 'exception':None if kind is None else [kind,error]}


def frozen_rows():
    return [{'fields':args, 'prediction':phase_table(args)} for args in fixtures()]


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--freeze',action='store_true')
    args=parser.parse_args()
    assert args.freeze
    out=Path(__file__).with_name('PREDICTIONS.json')
    assert not out.exists()
    out.write_text(json.dumps(frozen_rows(),separators=(',',':'))+'\n',encoding='utf-8')
