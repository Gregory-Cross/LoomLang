import {run,parse,canonical} from './model/blind.mjs';
const d={batch:'dot552case',start:'p',context:{admission:'A',admission_map:'M',build:'B',descriptors:{canonical:'K0',hash:'H0',profile:'a4-pair'},export:'b',program:'P',schedule:'no-external-interruption',scope:'serial-root'},pool:{x:0,y:1000},admissions:{h:'x'},offered:['h'],builtin_pool:[],grant:{W:300,C:100},declarations:[],program:{entry:'d',definitions:{d:{parameters:['p'],root:'r',sites:{a:['local','d.p'],b:['literal','y'],r:['prim','shl',['a','b']]}}}},selection:['d','r',1]};
function records(doc){return run(parse(JSON.stringify(doc)),'linked-exact').map(x=>canonical(x)+'\n').join('')}
let normal=records(d);
let scheduled=structuredClone(d);scheduled.context.schedule={selection:['d','r',1],after:'hold',cause:'memory guard'};
let own=records(scheduled).split('\n').filter(Boolean).map(x=>{let j=JSON.parse(x);if(j.start_context)j.start_context.schedule=d.context.schedule;return canonical(j)+'\n'}).join('');
let add=structuredClone(d);add.pool={x:1,y:2};add.program.definitions.d.sites.r[1]='add';let addnorm=records(add);let addsched=structuredClone(add);addsched.context.schedule=scheduled.context.schedule;
let addown=records(addsched).split('\n').filter(Boolean).map(x=>{let j=JSON.parse(x);if(j.start_context)j.start_context.schedule=add.context.schedule;return canonical(j)+'\n'}).join('');
// Extra open analysis around shl; same subject site. Valid analysis of option with branch0/1.
let anal=structuredClone(d);anal.program.definitions.d.root='z';anal.program.definitions.d.sites.z=['case_of','r','option',[[0,'c'],[1,'e']],null];anal.program.definitions.d.sites.c=['local','d.p'];anal.program.definitions.d.sites.e=['literal','y'];
let anorm, aown;
try {anorm=records(anal);let a=structuredClone(anal);a.context.schedule=scheduled.context.schedule;aown=records(a).split('\n').filter(Boolean).map(x=>{let j=JSON.parse(x);if(j.start_context)j.start_context.schedule=anal.context.schedule;return canonical(j)+'\n'}).join('')}catch(e){}
console.log(JSON.stringify({normal,scheduled:records(scheduled),own,addnorm,addown,anorm,aown}));
