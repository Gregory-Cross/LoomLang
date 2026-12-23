// The browser playground, opened from disk, fed with start documents. usage: NODE_PATH=... node browser.cjs PLAYGROUND_DIR START...
const {chromium}=require("playwright"),path=require("path");
(async()=>{const b=await chromium.launch();const p=await b.newPage();const asked=[];p.on("request",r=>asked.push(r.url()));
 await p.goto("file://"+path.resolve(process.argv[2],"index.html"));
 for(const f of process.argv.slice(3)){
  await p.click("#editor > summary").catch(()=>{});
  if(!await p.isVisible("#file"))await p.click("#editor > summary");
  await p.setInputFiles("#file",f);await p.waitForTimeout(300);
  if(await p.isVisible("#problem")){console.log(path.basename(f),"PROBLEM",(await p.innerText("#problem")).slice(0,300));continue}
  if(!await p.isVisible("#last")){console.log(path.basename(f),"no run shown");continue}
  await p.click("#last");await p.waitForTimeout(500);
  console.log(path.basename(f),"|",(await p.innerText("#outcome")).replace(/\s+/g," ").slice(0,200),"|",await p.innerText("#position"),"|",(await p.innerText("#allowances")).replace(/\s+/g," ").slice(0,160));}
 console.log("requests outside disk:",asked.filter(u=>!u.startsWith("file:")&&!u.startsWith("blob:")).length);await b.close();})();
