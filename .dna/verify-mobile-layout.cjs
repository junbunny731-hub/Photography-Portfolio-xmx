const {chromium}=require('C:/Users/Melo_on/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path');let browser;
(async()=>{
 browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 const page=await browser.newPage({viewport:{width:375,height:812},isMobile:true,hasTouch:true});
 await page.goto('http://127.0.0.1:8765/',{waitUntil:'networkidle'});await page.waitForTimeout(600);
 const result=await page.evaluate(()=>{
   const center=document.querySelector('#center').getBoundingClientRect(),sub=document.querySelector('.sub').getBoundingClientRect(),button=document.querySelector('#categoryNames').getBoundingClientRect();
   return {pass:sub.left>=center.left-1&&sub.right<=center.right+1&&button.bottom<=center.bottom&&document.documentElement.scrollWidth<=innerWidth,center:{left:center.left,right:center.right,bottom:center.bottom},subtitle:{left:sub.left,right:sub.right},buttonBottom:button.bottom};
 });
 await page.screenshot({path:path.join(__dirname,'../.qa/collection-mobile-home.png')});
 fs.writeFileSync(path.join(__dirname,'../.qa/mobile-layout.json'),JSON.stringify(result,null,2));
 console.log(result);await browser.close();process.exitCode=result.pass?0:1;
})().catch(async e=>{console.error(e);await browser?.close();process.exitCode=1});

