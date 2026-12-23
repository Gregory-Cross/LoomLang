"""Page-only fixed-record vocabulary candidates, plus provenance.
Quoted short identifiers are deliberately overinclusive; manual unquoted member names added.
Exclude legacy PI sections except current E3 interface/record statements.
"""
import re,json,pathlib
P=pathlib.Path
def inventory(e,p):
 docs={'EDITION.md':e.read_text().splitlines(),'PROGRAM-INPUT.md':p.read_text().splitlines()}
 out={}
 def add(w,f,n,why):
  if not w:return
  ref={'file':f,'line':n,'basis':why}
  if ref not in out.setdefault(w,[]):out[w].append(ref)
 # Candidate lexical annotations: include quoted tokens and descriptor row words; some are input-only/qualified legacy.
 pattern=re.compile(r'(?<![A-Za-z0-9])(?:`([A-Za-z_][A-Za-z0-9_.-]*)`|"([A-Za-z_][A-Za-z0-9_.-]*)")')
 ranges={'EDITION.md':[(3,19),(23,51),(53,77),(83,104),(116,150)],'PROGRAM-INPUT.md':[(14,33),(74,88),(114,147),(222,234)]}
 for f,rs in ranges.items():
  for lo,hi in rs:
   for n in range(lo,hi+1):
    for m in pattern.finditer(docs[f][n-1]):add(m[1] or m[2],f,n,'quoted short token (candidate)')
 # Unquoted record field/value words, from explicit enumerations and table headings.
 fields={
  3:'site visit activation ticket Commit purchase projection',
  63:'formed builtin canonical natural-zero empty-tuple none interned tuple case natural',
  71:'bound_at_prefix bound_by_commit',
  83:'batch start observer kind report category cause detail phase pre-entry subject program locus configuration admission ordinary linked-exact',
  87:'missing-required-grant export',
  88:'visit-zero selection',
  89:'unknown-occurrence',
  90:'structural-selection',
  91:'unadmitted-handle handle admission_map offered',
  92:'built-in-choice-redeclared duplicate-choice-declaration declaration declaration_position choice',
  93:'choice-descriptor-outside-program root-case-number-out-of-range input literal builtin alternative catalogue_reference count path reference',
  94:'undeclared-choice constructor definition occurrence',
  95:'case-number-out-of-range',
  96:'undeclared-analysis-choice',
  97:'duplicate-branch-number branch-number-out-of-range position',
  98:'incomplete-case-coverage',
  99:'empty-rule-definition',
  100:'rule-head-arity rule-head rule expected observed',
  101:'duplicate-pattern-variable parameter_position payload_depth variable',
  102:'undeclared-pattern-choice',
  103:'pattern-alternative-out-of-range',
  104:'missing-operation-row profile operation analysis rule-selection',
  122:'private-event public-projection private_projection_accesses ordinary linked-exact projection start_context offered selection choices entry grant admitted_input canonical_zero meaning_manifest public_actions later_readable_state result stop axis cause failure held payload definition arguments natural-payload construction-header construction-slot failure_argument selected_debit available work construction return W C',
  124:'FullHold Hold PairCheck WorkCheck construction_affordable builtin_none replaces WorkHold',
  126:'no-external-interruption selection after cause',
  128:'before-quote hold commit HostStop scheduled_stage after_full_hold after_commit site definition occurrence visit committed_prefix committed_pair outstanding_at_stop Stage Commit WorkCheck unreached',
  130:'requested deficits attempted_debit debit_attempted request_prefix fragments event_debit Release terminal commit stop true false null',
  134:'canonical natural-zero head_coverage all-variable-head coverage-unestablished possible_effects unmatched-call option order truth',
  140:'batch start observer kind private-structure start_context transition available committed_prefix activation definition occurrence site',
  144:'let-extension binder bound_at_prefix let_site reference initializer_paid_event initializer_origin',
  145:'analysis-enter visit choice subject_site subject_prefix_before',
  146:'analysis-select accesses selection subject_header subject_origin subject_reference',
  147:'analysis-subject-cut stop',
  148:'rule-selection target phase ready_arguments selection matched unmatched unreached callee_activation call_commit_ordinal rejected selected failure',
  150:'WorkCheck RuleSelection definition target argument_references held rule failing_position accesses discarded_bindings failure payload_depth reason non-case different-tag non-empty-payload expected observed selected body substitution argument_origin argument_paid_event kind branch position binding else Q-CaseNone reference terminal.stop'
 }
 for n,words in fields.items():
  for w in words.split():add(w,'EDITION.md',n,'explicit named field/tag in prose/table')
 for n in range(27,52):
  if docs['EDITION.md'][n-1].startswith('|'):
   w=docs['EDITION.md'][n-1].split('|')[1].strip();add(w,'EDITION.md',n,'descriptor row label (may not appear as a record string)')
 return out
if __name__=='__main__':
 import sys
 print(json.dumps(inventory(P(sys.argv[1]),P(sys.argv[2])),indent=2,ensure_ascii=False,sort_keys=True))
