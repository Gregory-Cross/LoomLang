"""Map observed first refusal to explicit rule family."""
import re,json,pathlib,sys,collections
D={
 'shape.object':r'expected an object',
 'shape.array':r'expected an array',
 'shape.string':r'expected a string',
 'shape.natural':r'expected a natural',
 'shape.required':r'missing member',
 'shape.closed':r'unknown member',
 'shape.vector':r'expected [0-9]+ elements',
 'shape.form':r'missing form|unknown site form|unknown pattern form|unknown pool entry form',
 'definition.shape':r'has either a root site or a list of rules',
 'declaration.form':r'declarations is an object or a list of pairs',
 'schedule.shape':r'expected a schedule string or intervention',
 'catalogue.unique':r'two pool references hold one',
 'site.reference':r'unknown site',
 'entry.cardinality':r'unary entry with one offered handle',
 'catalogue.admission-target':r'admission to an unknown pool reference',
 'definition.nonempty':r'no definition',
 'scope.local':r'unbound local',
 'definition.reference':r'unknown definition',
 'context.export':r'defines export b only',
 'context.schedule':r'defines the schedule with no external interruption only',
 'context.scope':r'defines the serial root scope only',
 'offer.unique':r'a handle is offered twice',
 'parameter.unique':r'repeated parameter',
 'call.arity':r'argument count',
 'ground.multiple':r'the start has [0-9]+ pre-entry faults',
 'route.e3.root-field':r'expected reserved roots',
 'descriptor.labels':r'this edition defines the label',
 'primitive.tag':r'unknown (B8|E3|B13) primitive',
 'fixture.key':r'family or edition of the fixture key',
 'literal.reference':r'literal outside the pool',
 'site.reachable':r'unreachable site',
 'mode.value':r'admission_mode, when present',
 'binary.width':r'width differs from the supplied digit extent',
 'catalogue.edge':r'unknown pool reference',
 'b8.reserved':r'missing B8 root|B8 descriptor requires the empty tuple and none',
 'analysis.else':r'an else is a site or null',
 'fueled.unary':r'a definition of a (b13|a1-add)-pair start takes one parameter',
 'declaration.empty':r'requires an empty declaration object',
 'fueled.reading':r'a reading is metered',
 'statement.codes':r'one code for both answers',
 'route.guard-member':r'fixture_key belongs to a supplied-membership start',
 'catalogue.compound-mode':r'compound pool entry .* needs admission_mode',
 'catalogue.reserved':r'unknown reserved root',
 'site.unique-parent':r'has two parents',
 'route.statement':r'statement belongs to a start with a reading',
}
SOURCES={
 'shape':'PI 18–51; REF Input 403–510/decode 687–1104',
 'definition':'PI 36,54–56; REF structure 1558–1746',
 'site':'PI 54–56; REF structure 1558–1730',
 'declaration':'PI 35–36,59–65,89–112; REF decode 786–851/structure 1480–1556',
 'schedule':'PI 25,132,177–214; REF decode 1007–1028',
 'catalogue':'PI 27–29,54–65,89–115; REF check_tuple_input 1207–1278/structure 1430–1556/grounds 2407–2984',
 'entry':'PI 30,54–56; REF structure 1727–1746',
 'scope':'PI 54–56; REF structure 1558–1730',
 'context':'PI 25; REF structure 1280–1300',
 'offer':'PI 30,54–56; REF structure 1480–1556',
 'parameter':'PI 54–56; REF structure 1558–1730',
 'call':'PI 54–56; REF structure 1558–1730',
 'ground':'PI 58–76; E3-d; REF grounds 2407–2984/decide 2168–2188',
 'route':'PI 25–38,89–112,163–214; REF decode 687–776',
 'descriptor':'E3-a; REF structure 1280–1300',
 'primitive':'PI 40–51,89–138,177–214; REF node 590–686',
 'fixture':'PI 10,185–214; REF evaluate 6954–7006',
 'literal':'PI 54–56; REF structure 1558–1730',
 'mode':'PI 25–38; REF decode 746–776',
 'binary':'PI 112–115,177–181; REF binary_natural 936–960',
 'b8':'PI 177–183; REF B8 admission',
 'analysis':'PI 43–51; REF node 590–686',
 'fueled':'PI 185–214; REF structure 1362–1420',
 'statement':'PI 185–214; REF decode 1029–1060',
 'pre':'PI 58–76; E3-d; REF grounds 2407–2984',
}
def label(r):
    k=r.get('status','GEN')
    if k.startswith('PRE:'):return 'pre.'+k[4:]
    if k!='TOOL':return k
    for a,b in D.items():
        if re.search(b,r['stderr']):return a
    return 'UNCLASSIFIED'
def main():
    rows=[json.loads(l)for p in sorted(pathlib.Path(sys.argv[1]).glob('mut*.jsonl'))for l in p.open()]
    groups=collections.defaultdict(list)
    for r in rows:groups[label(r)].append(r)
    out=pathlib.Path(sys.argv[2]);table=['class\tcount\tfirst_case\tfirst_diagnostic\tsource']
    for k,rr in sorted(groups.items()):
        x=rr[0];table.append('\t'.join([k,str(len(rr)),x['id'],x.get('stderr','').strip().replace('\n',' ').replace('\t',' '),SOURCES.get(k.split('.')[0],'-')]))
    out.write_text('\n'.join(table)+'\n')
    print(len(rows),len(groups),'unclassified',len(groups['UNCLASSIFIED']))
    for r in groups['UNCLASSIFIED'][:10]:print(r['id'],r.get('stderr'))
if __name__=='__main__':main()
