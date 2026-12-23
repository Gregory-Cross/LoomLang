// Minimal text-node DOM double; not a browser or accessibility engine.
const assert=require("assert"),fs=require("fs"),vm=require("vm");const html=fs.readFileSync(__dirname+"/viewer.html","utf8");
class E {constructor(tag){this.tagName=tag.toUpperCase();this.children=[];this.textContent="";this.disabled=false}append(...xs){this.children.push(...xs)}replaceChildren(...xs){this.children=xs}setAttribute(k,v){this[k]=v}click(){if(!this.disabled)this.onclick?.()}}
const nodes=new Map(),get=id=>{if(!nodes.has(id))nodes.set(id,new E("div"));return nodes.get(id)};
const data=html.match(/<script type="application\/json" id="examples">([\s\S]*?)<\/script>/)[1];get("examples").textContent=data;
let context=vm.createContext({document:{getElementById:get,createElement:tag=>new E(tag),addEventListener:()=>{}},console,TextDecoder});
const js=html.match(/<script>([\s\S]*)<\/script>/)[1];vm.runInContext(js,context);
let examples=JSON.parse(data);assert.equal(examples.length,5);
let total=0;for(let i=0;i<examples.length;i++){get("choices").children[i].click();let n=examples[i].record.trimEnd().split("\n").length;for(let k=0;k<n;k++){assert.equal(get("position").textContent,"Record "+(k+1)+" of "+n);assert(get("selected").children.length>0);total++;get("next").click()}assert(get("next").disabled)}
vm.runInContext('load(\'{"kind":{"unexpected":1},"event":{"odd":1},"fragments":[null,{}],"site":"<b>literal</b>"}\\n{"kind":"public-projection","projection":{"result":"<<literal>>"}}\',null,"data")',context);
assert(get("warnings").children.length>0);assert(get("selected").children.length>0);get("next").click();assert(get("outcome").children.length>0);
function strings(n){return [n.textContent,...n.children.flatMap(strings)].join(" ")}
assert(strings(get("outcome")).includes("<<literal>>"));
console.log("SIMULATED DOM",total,"navigation positions; 5 examples; odd shapes/inert text and absent LF warning");
context.branch=fs.readFileSync(__dirname+"/edition-branch.jsonl","utf8");
vm.runInContext('load(branch,null,"Proposed edition sample, not execution")',context);
assert(strings(get("selected")).includes("matched"));
assert(strings(get("selected")).includes("Selected rule / body"));
assert(!strings(get("warnings")).includes("unrecognised kind"));
assert(strings(get("warnings")).includes("No public projection"));
console.log("SOURCE EXAMPLE private-structure rule-selection: matched rule/body visible; no projection; not an actual run.");
