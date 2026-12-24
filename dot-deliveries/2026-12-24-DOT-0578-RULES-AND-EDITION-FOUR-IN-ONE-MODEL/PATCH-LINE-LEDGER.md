# Reviewer line ledger — original 0575 patch, author regression targets
Each changed line (old/new line number) belongs to bound patch. Target indicates behavioral obligation or shared hunk coverage, not a per-line deletion proof. No independent review of own patch. 30 actual mutants separately measured.

## compiler/m2/machine/choices.py
| Before / after | Edit | Target run(s) |
|---|---|---|
| 191 / – | -     A definition by rules needs a head of variables only, since no patch lowers the failure of a call that matches no head. The evaluator | 07 inputs both; new uncovered 12 stored |
| 192 / – | -     takes a case's number of any size, and an image holds it in a machine word: a limit of this tool, as for a case of the pool.""" | 07 inputs both; new uncovered 12 stored |
| – / 191 | +     The evaluator takes a case's number of any size, and an image holds it in a machine word: a limit of this tool, as for a case of the pool.""" | 07 inputs both; new uncovered 12 stored |
| 197 / – | -         ("a definition by rules that may not match", any(all(any(tags for tags, _ in head) for head in rules) for rules in heads)), | 07 inputs both; new uncovered 12 stored |

## compiler/m2/runtime/a1.h
| Before / after | Edit | Target run(s) |
|---|---|---|
| 213 / – | - typedef enum { PAID,WORK,CONSTRUCTION,HOST,AFTER } outcome; | stored failure + handover meeting7; balanced live |
| – / 213 | + typedef enum { PAID,WORK,CONSTRUCTION,HOST,AFTER,FAILED_CALL } outcome; | stored failure + handover meeting7; balanced live |
| – / 274 | +     cell *failure;     /* original parameter tickets, moved here only after unmatched line sends */ | stored failure + handover meeting7; balanced live |
| – / 275 | +     size_t failure_count; | stored failure + handover meeting7; balanced live |
| – / 276 | +     const char *failure_definition; | stored failure + handover meeting7; balanced live |

## compiler/m2/runtime/a1_records.c
| Before / after | Edit | Target run(s) |
|---|---|---|
| 618 / – | -     /* Every definition by rules in an image has a head of variables only, so no call can be unmatched. */ | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 618 | +     /* Coverage is a syntactic all-variable-head test, not a promise of termination. */ | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 625 / – | -         for (size_t n=0;n&lt;r-&gt;im-&gt;ruled_count;++n) { if (n) P(","); S(r-&gt;im-&gt;nodes[r-&gt;im-&gt;ruled[n]].definition); P(":\"all-variable-head\""); } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 626 / – | -         P("},\"possible_effects\":[]}"); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 625 | +         bool possible=false; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 626 | +         for (size_t n=0;n&lt;r-&gt;im-&gt;ruled_count;++n) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 627 | +             const node *s=r-&gt;im-&gt;nodes+r-&gt;im-&gt;ruled[n]; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 628 | +             bool always=false; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 629 | +             for (size_t k=0;k&lt;s-&gt;alternative;++k) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 630 | +                 bool open=true; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 631 | +                 for (size_t j=0;j&lt;s-&gt;choice;++j) open&=!s-&gt;heads[k*s-&gt;choice+j].depth; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 632 | +                 always&#124;=open; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 633 | +             } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 634 | +             possible&#124;=!always; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 635 | +             if (n) P(","); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 636 | +             S(s-&gt;definition); P(":"); S(always?"all-variable-head":"coverage-unestablished"); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 637 | +         } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 638 | +         P("},\"possible_effects\":["); if (possible) S("unmatched-call"); P("]}"); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 931 / – | - static void access_value(line *l,run *r,block *b) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 932 / – | -     P("{\"access\":\"natural-payload\",\"observer\":"); S(r-&gt;o-&gt;observer); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 943 | + static void access_value_argument(line *l,run *r,block *b,size_t argument) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 944 | +     P("{\"access\":\"natural-payload\""); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 945 | +     if (argument) { P(",\"failure_argument\":"); N(argument); } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 946 | +     P(",\"observer\":"); S(r-&gt;o-&gt;observer); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 949 | + static void access_value(line *l,run *r,block *b) { access_value_argument(l,r,b,0); } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 963 / – | - static void access_tuple(line *l,run *r,const block *t,size_t position) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 964 / – | -     P("{\"access\":"); S(position?"construction-slot":"construction-header"); P(",\"observer\":"); S(r-&gt;o-&gt;observer); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 978 | + static void access_tuple(line *l,run *r,const block *t,size_t position,size_t argument) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 979 | +     P("{\"access\":"); S(position?"construction-slot":"construction-header"); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 980 | +     if (argument) { P(",\"failure_argument\":"); N(argument); } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 981 | +     P(",\"observer\":"); S(r-&gt;o-&gt;observer); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 973 / – | - static void walk_value(line *l,line *text,run *r,block *v) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 990 | + static void walk_value(line *l,line *text,run *r,block *v,size_t argument,size_t *accesses) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 975 / – | -     size_t depth=0,capacity=0,accesses=0,deepest=A1_PROJECTION_DEPTH,most=A1_PROJECTION_ACCESSES; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 992 | +     size_t depth=0,capacity=0,deepest=A1_PROJECTION_DEPTH,most=A1_PROJECTION_ACCESSES; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 984 / – | -         if (accesses==most) { stop_at(l,"projection accesses"); break; } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 985 / – | -         if (accesses++) P(","); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1001 | +         if (*accesses==most) { stop_at(l,"projection accesses"); break; } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1002 | +         if ((*accesses)++) P(","); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 989 / – | -             access_tuple(l,r,c-&gt;tuple,c-&gt;next); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1006 | +             access_tuple(l,r,c-&gt;tuple,c-&gt;next,argument); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 992 / – | -         if (v-&gt;kind==A1_NATURAL) { access_value(l,r,v); natural(text,&v-&gt;n); v=NULL; continue; } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1009 | +         if (v-&gt;kind==A1_NATURAL) { access_value_argument(l,r,v,argument); natural(text,&v-&gt;n); v=NULL; continue; } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 999 / – | -         access_tuple(l,r,v,0); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1016 | +         access_tuple(l,r,v,0,argument); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1037 | +     size_t accesses=0; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1038 | + #ifdef LOOM_A3 | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1039 | +     line values={.limit=A1_PROJECTION_BYTES}; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1040 | + #endif | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 1027 / – | -     if (b) walk_value(l,&text,r,b); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1048 | +     if (b) walk_value(l,&text,r,b,0,&accesses); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1049 | + #ifdef LOOM_A3 | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1050 | +     if (r-&gt;stop==FAILED_CALL) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1051 | +         for (size_t j=0;j&lt;r-&gt;failure_count && !l-&gt;failed;++j) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1052 | +             const cell *c=r-&gt;failure+j; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1053 | +             if (!c-&gt;box &#124;&#124; c-&gt;index&gt;=r-&gt;im-&gt;capacity) { refuse(l,r,"failure projection ticket"); break; } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1054 | +             const ticket *t=r-&gt;im-&gt;tickets+c-&gt;index; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1055 | +             if (t-&gt;box!=c-&gt;box &#124;&#124; t-&gt;holder!=c &#124;&#124; t-&gt;gen!=c-&gt;gen &#124;&#124; t-&gt;activation &#124;&#124; !a1_live(r,c-&gt;box,"failure","project")) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1056 | +                 refuse(l,r,"failure projection owner"); break; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1057 | +             } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1058 | +             line one={.limit=A1_PROJECTION_BYTES}; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1059 | +             walk_value(l,&one,r,c-&gt;box,j+1,&accesses); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1060 | +             if (j) put(&values,","); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1061 | +             const char *quote=c-&gt;box-&gt;kind==A1_NATURAL?"":"\""; | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1062 | +             put(&values,quote); append(&values,one.data,one.length); put(&values,quote); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1063 | +             free(one.data); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1064 | +             if (values.failed) { l-&gt;failed=true; l-&gt;over=values.over; } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1065 | +         } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1066 | +     } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1067 | + #endif | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1073 | + #ifdef LOOM_A3 | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1074 | +     if (r-&gt;stop==FAILED_CALL) { | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1075 | +         P("\"failure\":{\"held\":[],\"payload\":{\"arguments\":["); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1076 | +         append(l,values.data,values.length); P("],\"definition\":"); S(r-&gt;failure_definition); P("}},"); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1077 | +     } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1078 | +     free(values.data); | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1079 | + #endif | stored compound failure; prior faults 11–15,19; meeting0/9 |
| 1045 / – | -     if (!b) { P(",\"stop\":{"); cause_field(l,r); P("}"); } | stored compound failure; prior faults 11–15,19; meeting0/9 |
| – / 1092 | +     if (!b && r-&gt;stop!=FAILED_CALL) { P(",\"stop\":{"); cause_field(l,r); P("}"); } | stored compound failure; prior faults 11–15,19; meeting0/9 |

## compiler/m2/runtime/a1_rules.h
| Before / after | Edit | Target run(s) |
|---|---|---|
| 83 / – | -     P(",\"committed_prefix\":"); N(r-&gt;prefix); P(",\"definition\":"); S(p-&gt;definition); P(",\"kind\":\"private-structure\",\"observer\":"); S(o-&gt;observer); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 83 | +     P(",\"committed_prefix\":"); N(r-&gt;prefix); P(",\"definition\":"); S(p-&gt;definition); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 84 | +     if (s && k==s-&gt;alternative) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 85 | +         P(",\"failure\":{\"argument_references\":["); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 86 | +         for (size_t j=0;j&lt;s-&gt;choice;++j) { if (j) P(","); ref(l,f-&gt;cells[j].box); } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 87 | +         P("],\"definition\":"); S(s-&gt;definition); P(",\"held\":[]}"); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 88 | +     } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 89 | +     P(",\"kind\":\"private-structure\",\"observer\":"); S(o-&gt;observer); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 93 / – | -         P("],\"selected\":"); tried(l,r,f,s,k); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 94 / – | -     } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 95 / – | -     P(",\"selection\":"); S(s?"matched":"unreached"); P(",\"site\":"); S(p-&gt;site); P(",\"start\":"); S(o-&gt;start); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 99 | +         P("]"); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 100 | +         if (k&lt;s-&gt;alternative) { P(",\"selected\":"); tried(l,r,f,s,k); } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 101 | +     } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 102 | +     P(",\"selection\":"); S(!s?"unreached":k&lt;s-&gt;alternative?"matched":"unmatched"); P(",\"site\":"); S(p-&gt;site); P(",\"start\":"); S(o-&gt;start); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 161 / – | -     if (k==s-&gt;alternative) { fail(r,"a call that no rule matches"); return -1; } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 168 | +     if (k==s-&gt;alternative) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 169 | +         /* Whole incoming vector validated before any transfer. The last paid call may | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 170 | +            be a jump or a cross-definition handover, not the frame's original caller. */ | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 171 | +         if (!n &#124;&#124; r-&gt;failure &#124;&#124; r-&gt;called&gt;=im-&gt;count &#124;&#124; f-&gt;number!=r-&gt;activation) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 172 | +             fail(r,"failure call identity"); return -1; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 173 | +         } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 174 | +         const node *call=im-&gt;nodes+r-&gt;called; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 175 | +         if (call-&gt;op!=CALL &#124;&#124; call-&gt;arity!=n &#124;&#124; strcmp(call-&gt;callee,s-&gt;definition)) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 176 | +             fail(r,"failure call target"); return -1; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 177 | +         } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 178 | +         uint64_t payer=im-&gt;tickets[f-&gt;cells[0].index].payer; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 179 | +         for (j=0;j&lt;n;++j) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 180 | +             ticket *t=im-&gt;tickets+f-&gt;cells[j].index; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 181 | +             if (t-&gt;payer!=payer &#124;&#124; !t-&gt;ordinal &#124;&#124; t-&gt;ordinal&gt;=f-&gt;bound) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 182 | +                 argument_fault(r,j,"failure producer"); return -1; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 183 | +             } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 184 | +         } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 185 | +         if (n&gt;PTRDIFF_MAX/sizeof(cell)) { r-&gt;resource="failure storage"; return -1; } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 186 | +         cell *saved=calloc(n,sizeof *saved); | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 187 | +         if (!saved) { r-&gt;resource="failure storage"; return -1; } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 188 | +         if (!a1_matched(r,f,i,k)) { free(saved); return -1; } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 189 | +         for (j=0;j&lt;n;++j) { | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 190 | +             saved[j]=f-&gt;cells[j]; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 191 | +             ticket *t=im-&gt;tickets+saved[j].index; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 192 | +             t-&gt;holder=saved+j; t-&gt;activation=0; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 193 | +             f-&gt;cells[j]=(cell){0}; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 194 | +         } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 195 | +         r-&gt;failure=saved; r-&gt;failure_count=n; r-&gt;failure_definition=s-&gt;definition; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 196 | +         r-&gt;stop=FAILED_CALL; r-&gt;open=0; /* not a subject cut */ | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 197 | +         return -1; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 198 | +     } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 189 / – | -    place of a head names rows of the image's table of choices, and has a cell of its own if it ends in a variable. One head has variables | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 190 / – | -    only, so that every call finds a rule. No other site has heads. */ | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 226 | +    place of a head names rows of the image's table of choices, and has a cell of its own if it ends in a variable. Uncovered heads may | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 227 | +    end in semantic failure. No other site has heads. */ | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 196 / – | -     bool always=false; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 199 / – | -         bool open=true; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 203 / – | -             open&=!q-&gt;depth; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 210 / – | -         always&#124;=open; | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 211 / – | -     } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| 212 / – | -     return always && !q-&gt;depth && !q-&gt;cell && !q-&gt;name; /* the place after the last one */ | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 244 | +     } | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |
| – / 245 | +     return !q-&gt;depth && !q-&gt;cell && !q-&gt;name; /* the place after the last one */ | stored rejected-heads, repeated args; meeting7; prior faults 0–9,16–18 |

## compiler/m2/runtime/a1_runtime.c
| Before / after | Edit | Target run(s) |
|---|---|---|
| – / 781 | +     free(r-&gt;failure); | all unmatched terminal owner balance; prior release fault10 |
| – / 2147 | + #ifdef LOOM_A3 | all unmatched terminal owner balance; prior release fault10 |
| – / 2148 | +     /* Release each terminal vector owner, even when projection storage or send fails. | all unmatched terminal owner balance; prior release fault10 |
| – / 2149 | +        The close backstop still sees a ticket if a consistency check failed. */ | all unmatched terminal owner balance; prior release fault10 |
| – / 2150 | +     if (r.failure) { | all unmatched terminal owner balance; prior release fault10 |
| – / 2151 | +         activation terminal={.cells=r.failure}; | all unmatched terminal owner balance; prior release fault10 |
| – / 2152 | +         for (size_t j=r.failure_count;j--&gt;0;) if (!a1_release(&r,&terminal,j,false)) break; | all unmatched terminal owner balance; prior release fault10 |
| – / 2153 | +     } | all unmatched terminal owner balance; prior release fault10 |
| – / 2154 | + #endif | all unmatched terminal owner balance; prior release fault10 |
