const {chromium}=require('C:/Users/Melo_on/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path');let browser;
(async()=>{
  browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const page=await browser.newPage({viewport:{width:1440,height:1000},reducedMotion:'reduce'});
  const errors=[],failed=[];
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('requestfailed',r=>failed.push({url:r.url(),error:r.failure()?.errorText}));
  await page.goto('http://127.0.0.1:8765/',{waitUntil:'domcontentloaded'});await page.waitForTimeout(2000);
  const fallback=await page.evaluate(()=>{
    const draw=CanvasRenderingContext2D.prototype.drawImage,read=CanvasRenderingContext2D.prototype.getImageData;
    CanvasRenderingContext2D.prototype.drawImage=function(im,...a){this.qaPhoto=im instanceof HTMLImageElement;return draw.call(this,im,...a)};
    CanvasRenderingContext2D.prototype.getImageData=function(...a){if(this.qaPhoto)throw new DOMException('Simulated file security restriction','SecurityError');return read.apply(this,a)};
    try{P.tints.clear();const values=[];for(let ci=0;ci<CHAPTERS.length;ci++)for(const photo of CHAPTERS[ci].photos){setShape(ci+1,photo.src,false);values.push({src:photo.src,tinted:P.tinted})}return values}
    finally{CanvasRenderingContext2D.prototype.drawImage=draw;CanvasRenderingContext2D.prototype.getImageData=read;setShape(0,null,false)}
  });
  const sourcePhotos=await page.evaluate(async()=>{
    const photos=CHAPTERS.flatMap(c=>c.photos);
    return await Promise.all(photos.map(async p=>{const im=new Image();im.src=`photos/full/${p.src}.jpg`;await im.decode();return {src:p.src,pass:im.naturalWidth===p.w&&im.naturalHeight===p.h}}))
  });
  await page.goto('http://127.0.0.1:8765/#/ch/1/1/view',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>LB.phase==='shown');
  await page.mouse.click(5,100);await page.waitForFunction(()=>!LB.open);
  const blankCloses=await page.evaluate(()=>!LB.open);
  const result={fallback,sourcePhotos,blankCloses,consoleErrors:errors,failedRequests:failed,pass:fallback.every(x=>x.tinted)&&sourcePhotos.every(x=>x.pass)&&blankCloses&&errors.length===0};
  fs.writeFileSync(path.join(__dirname,'../.qa/extra.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify(result));await browser.close();process.exitCode=result.pass?0:1;
})().catch(async e=>{console.error(e);await browser?.close();process.exitCode=1});
