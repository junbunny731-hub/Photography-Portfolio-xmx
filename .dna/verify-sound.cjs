const { chromium } = require('C:/Users/Melo_on/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path');
let browser;
(async()=>{
  browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  await page.goto('http://127.0.0.1:8765/#/ch/1',{waitUntil:'domcontentloaded'});
  await page.mouse.click(500,100);
  const count=await page.evaluate(()=>CHAPTERS.length);
  const report=[];
  for(let ci=0;ci<count;ci++){
    await page.evaluate(ci=>{location.hash=`#/ch/${ci+1}`},ci);
    await page.waitForTimeout(2300);
    await page.evaluate(()=>setSound(true));
    const peaks=[];
    for(let repeat=0;repeat<3;repeat++){
      await page.screenshot();
      const peak=await page.evaluate(async()=>{
        const an=SND.ac.createAnalyser();an.fftSize=2048;SND.out.connect(an);
        let peak=0;const samples=new Float32Array(2048);
        const iv=setInterval(()=>{an.getFloatTimeDomainData(samples);for(const v of samples)peak=Math.max(peak,Math.abs(v))},20);
        lbFromPic(CH.figs[0].el.querySelector('.pic'));
        await new Promise(r=>setTimeout(r,3300));
        clearInterval(iv);SND.out.disconnect(an);an.disconnect();return peak;
      });
      peaks.push(peak);console.log('chapter',ci+1,'trial',repeat+1,'peak',peak);
      await page.evaluate(()=>lbRequestClose());await page.waitForTimeout(1500);
    }
    const median=[...peaks].sort((a,b)=>a-b)[1];
    report.push({chapter:ci+1,peaks,median,pass:median>=.1&&median<=.32});
  }
  await page.evaluate(()=>setSound(false));await page.waitForTimeout(800);
  await page.mouse.click(700,600);await page.waitForTimeout(200);
  const manualOffPersists=await page.evaluate(()=>!SND.on&&!sndReady());
  const ratio=Math.max(...report.map(r=>r.median))/Math.min(...report.map(r=>r.median));
  const result={report,ratio,manualOffPersists,pass:report.every(r=>r.pass)&&ratio<=3&&manualOffPersists};
  fs.writeFileSync(path.join(__dirname,'../.qa/sound.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify(result));await browser.close();process.exitCode=result.pass?0:1;
})().catch(async e=>{console.error(e);await browser?.close();process.exitCode=1});
