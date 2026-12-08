const {chromium}=require("playwright");
const {join}=require("path");
const {pathToFileURL}=require("url");
const root=process.cwd();
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:["--no-sandbox"]});
 const targets=[
 ["01-file-and-draft",0,["[data-row='1']","[data-row='2']"]],
 ["02-import-csv",1,["#separator","#separator","#import"]],
 ["03-sort-and-check",2,["[data-row='1']","#sort","[data-row='2']","#review"]],
 ["04-credit-note",3,[]],
 ["05-trace-to-source",4,["[data-row='1']","[data-row='2']","[data-row='0']"]],
 ["06-end-state",5,["input:nth-of-type(1)","label:has-text('Credit note') input","label:has-text('No submission') input"]],
 ["07-draft-not-submit",6,["#save","button[disabled]"]],
 ];
 for(const [name,nav,actions] of targets){
  const c=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1,recordVideo:{dir:join(root,"capture"),size:{width:1920,height:1080}}});
  const p=await c.newPage();await p.goto(pathToFileURL(join(root,"receipt_audit.html")).href);
  await p.locator(`[data-nav='${nav}']`).click();
  await p.screenshot({path:join(root,"media",name+".png")});
  for(const a of actions){
   const el=p.locator(a).first(); const b=await el.boundingBox(); if(!b)throw Error(a);
   await p.mouse.move(b.x+b.width*.5,b.y+b.height*.53,{steps:10});
   await p.waitForTimeout(550);
   await p.mouse.click(b.x+b.width*.5,b.y+b.height*.53);
   await p.waitForTimeout(850);
  }
  await p.waitForTimeout(actions.length===0?5500:1800);
  const out=p.video();
  await c.close();
  await out.saveAs(join(root,"media",name+".webm"));
 }
 await browser.close();
})().catch(e=>{console.error(e.message);process.exit(1)});
