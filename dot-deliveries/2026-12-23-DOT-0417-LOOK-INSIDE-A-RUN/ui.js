"use strict";
const $=id=>document.getElementById(id),el=(tag,s)=>{const x=document.createElement(tag);if(s!==undefined)x.textContent=s;return x};
const label=v=>typeof v==="string"?v:show(v), items=v=>Array.isArray(v)?v.filter(x=>x&&typeof x==="object"&&!Array.isArray(x)):[];
let text="",index=0,scanResult=null,program=null,source="",valueCache=new Map(),valueUntil=-1;
const rec=i=>{let a=scanResult.offsets[i];return parseLine(text.slice(a[0],a[1]))};
function block(parent,title,v){let h=el("h3",title);parent.append(h,el("pre",show(v)))}
function render(){
 if(!scanResult)return;const n=scanResult.offsets.length;$("position").textContent=n?("Record "+(index+1)+" of "+n):"No readable records";
 $("prev").disabled=index<=0;$("next").disabled=index>=n-1;$("slider").max=Math.max(0,n-1);$("slider").value=index;
 const list=$("steps");list.replaceChildren();for(let i=Math.max(0,index-7);i<Math.min(n,index+8);i++){let r=rec(i),b=el("button",(i+1)+". "+label(r.event||r.transition||r.kind)+" · "+label(r.site||"projection")+" · "+label(r.phase||""));b.setAttribute("aria-current",i===index?"step":"false");b.onclick=()=>{index=i;render()};list.append(b)}
 const selected=$("selected"),p=$("program"),values=$("values"),balance=$("balance"),out=$("outcome");[selected,p,values,balance,out].forEach(e=>e.replaceChildren());
 if(!n)return;
 let r=rec(index),last=scanResult.last<0?null:rec(scanResult.last);
 selected.append(el("h3",label(r.event||r.transition||r.kind)+" "+label(r.site||"")),el("p","Phase: "+label(r.phase||"public projection")+" · visit "+show(r.visit)));
 for(let f of items(r.fragments)){let d=el("details");d.append(el("summary",label(f.phase||"fragment")),el("pre",show(f)));selected.append(d)}
 if(r.kind==="private-structure"){block(selected,"Recorded selection",r.selection);block(selected,"Selected rule / body",r.selected);block(selected,"Recorded available [W,C] and paid prefix",[r.available,r.committed_prefix])}
 let raw=el("details");raw.append(el("summary","Exact parsed record (not a proof)"),el("pre",show(r)));selected.append(raw);
 if(program?.program?.definitions){for(let [d,v] of Object.entries(program.program.definitions)){p.append(el("h3",d+"("+v.parameters?.join(", ")+") · root "+v.root));for(let [s,op] of Object.entries(v.sites||{})){let a=el("pre",s+" = "+show(op));if(d===r.definition&&s===r.occurrence){a.className="current";a.setAttribute("aria-label","Current program occurrence");}p.append(a)}}}else p.append(el("p","Program source not present in uploaded record. These are observed sites only, not reconstructed source."),el("pre",show(r.start_context||{definition:r.definition,occurrence:r.occurrence})));
 if(index<valueUntil){valueCache=new Map();valueUntil=-1}
 if(valueUntil===-1&&program?.pool)for(let [k,v] of Object.entries(program.pool))valueCache.set(show(k),["Supplied pool",v]);
 for(let i=valueUntil+1;i<=index;i++){let x=rec(i);for(let f of items(x.fragments)){let pub=f.phase==="Commit"?f.publication:null;if(pub?.reference!==undefined&&(pub.slots!==undefined||pub.natural!==undefined||pub.header!==undefined))valueCache.set(show(pub.reference),["Committed publication",pub]);for(let b of items(pub?.bindings))valueCache.set("binding "+show(b.binder)+" @ activation "+show(pub.activation),["Binding",b.reference])}}
 valueUntil=index;let shown=0;for(let [k,v] of valueCache){if(shown++===200){values.append(el("p","Only first 200 named values displayed; raw records remain available."));break}let d=el("details");d.append(el("summary",k+" · "+v[0]),el("pre",show(v[1])));values.append(d)}
 values.append(el("p","Repeated reference names / slots show shared parts without expanding them. Only pool and committed publications/bindings are listed; not a liveness claim."));
 block(balance,"Initial [W,C]",r.initial);block(balance,"Before this event [W,C]",r.balances_before);block(balance,"Requested / event debit",[r.requested??null,r.event_debit??null]);block(balance,"Recorded settled [W,C]",r.settled);if(r.kind==="public-projection")block(balance,"Selected sample, not final balance",r.projection);
 let tbl=el("table"),head=el("tr");for(let s of ["Record","Work left","Construction left"])head.append(el("th",s));tbl.append(head);for(let i=Math.max(0,index-6);i<=index;i++){let x=rec(i),tr=el("tr");for(let s of [String(i+1),show(x.settled?.[0]),show(x.settled?.[1])])tr.append(el("td",s));tbl.append(tr)}balance.append(tbl);
 if(scanResult.projection>=0){let pr=rec(scanResult.projection).projection;block(out,"Recorded public projection",pr);if(pr?.selected_debit!==undefined){block(out,"Fixed observer selection [definition, occurrence, visit] — not current viewing record",rec(0).start_context?.selection);block(out,"Sample debit / allowance after selected event (NOT end of run)",[pr.selected_debit,pr.available])}}else out.append(el("p","No public projection in readable prefix."));
 if(last){block(out,"Last private event — cumulative debit [W,C]",last.committed_pair);block(out,"Last recorded settled [W,C]",last.settled);block(out,"Last private phase / terminal",[last.phase,last.terminal])}
}
function load(t,pr,label){text=t;program=pr;source=label;index=0;valueCache=new Map();valueUntil=-1;scanResult=scan(t);$("label").textContent=label;$("warnings").replaceChildren(...scanResult.warnings.map(w=>el("li",w)));if(!scanResult.warnings.length)$("warnings").append(el("li","No framing or basic continuity warnings in this readable prefix. Not correctness evidence."));render()}
$("prev").onclick=()=>{if(index>0){index--;render()}};$("next").onclick=()=>{if(index+1<scanResult.offsets.length){index++;render()}};$("slider").oninput=e=>{index=Number(e.target.value);render()};
document.addEventListener("keydown",e=>{if(["INPUT","SELECT","BUTTON","TEXTAREA","SUMMARY"].includes(e.target.tagName))return;if(e.key==="ArrowLeft")$("prev").click();if(e.key==="ArrowRight")$("next").click()});
async function openFile(file){if(!file)return;if(file.size>64*1024*1024){$("warnings").replaceChildren(el("li","File exceeds 64 MiB cap; not loaded."));return}try{let t=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());load(t,null,"Local file: "+file.name)}catch(e){$("warnings").replaceChildren(el("li","File could not be read: "+e.message))}}
$("file").onchange=e=>openFile(e.target.files[0]);$("drop").ondragover=e=>e.preventDefault();$("drop").ondrop=e=>{e.preventDefault();openFile(e.dataTransfer.files[0])};
const examples=JSON.parse($("examples").textContent);
for(let x of examples){let b=el("button",x.name);b.onclick=()=>load(x.record,parseLine(x.program),"Historical example · "+x.name);$("choices").append(b)}
load(examples[0].record,parseLine(examples[0].program),"Historical example · "+examples[0].name);
