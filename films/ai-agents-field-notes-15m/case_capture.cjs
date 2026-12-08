const {chromium}=require("playwright");
const {join}=require("path");
const {pathToFileURL}=require("url");
const root=process.cwd();
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:["--no-sandbox"]});
 const tasks=[];
 for(let s=1;s<=19;s++)for(let v=0;v<=1;v++)tasks.push([s,v]);
 async function take(s,v){
  const n=String(s).padStart(2,"0")+"-"+(v+1);
  const c=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1,recordVideo:{dir:join(root,"capture-more"),size:{width:1920,height:1080}}});
  const p=await c.newPage();
  const url=pathToFileURL(join(root,"casebook.html"));
  url.searchParams.set("section",String(s));url.searchParams.set("variant",String(v));
  await p.goto(url.href);await p.locator("h1").waitFor();
  await p.waitForTimeout(1100);
  for(const [which,wait] of [["#action1",1200],["#action2",2500]]){
   const b=await p.locator(which).boundingBox();
   await p.mouse.move(b.x+b.width*.53,b.y+b.height*.53,{steps:15});
   await p.waitForTimeout(560);
   await p.mouse.click(b.x+b.width*.53,b.y+b.height*.53);
   await p.waitForTimeout(wait);
  }
  await p.screenshot({path:join(root,"case-media",n+".png")});
  await p.waitForTimeout(1400);
  const video=p.video();await c.close();await video.saveAs(join(root,"case-media",n+".webm"));
 }
 const workers=Array.from({length:3},async()=>{while(tasks.length)await take(...tasks.shift());});
 await Promise.all(workers);await browser.close();
})().catch(e=>{console.error(e.message);process.exit(1)});
