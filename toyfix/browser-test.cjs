const { chromium } = require('playwright');
const fs = require('fs');
(async()=>{
  const browser=await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try {
    const page=await browser.newPage({viewport:{width:540,height:800},deviceScaleFactor:1,hasTouch:true,isMobile:true});
    let targets=[],cleared=false,ready=false;
    page.on('console',m=>{
      const s=m.text(); console.log(s);
      if(s.includes('TOYFIX_READY')) ready=true;
      if(s.includes('TOYFIX_CLEARED')) cleared=true;
      const t=s.match(/TOYFIX_TARGET\s+([\d.]+)\s+([\d.]+)\s+(\w+)/);
      if(t)targets.push({x:+t[1],y:+t[2],id:t[3]});
    });
    page.on('pageerror',e=>console.error('PAGE_ERROR',e.message));
    const until=async(fn,ms=25000)=>{const end=Date.now()+ms;while(!fn()){if(Date.now()>end)throw Error('Timeout waiting for game event');await new Promise(r=>setTimeout(r,100));}};
    await page.goto('http://127.0.0.1:8765/',{waitUntil:'domcontentloaded'});
    await until(()=>ready&&targets.length,90000);
    await page.waitForTimeout(1000);
    await page.screenshot({path:'out/game-screen.png'});
    for(let i=0;i<6;i++){
      await until(()=>targets.length>0);
      const t=targets.shift();
      console.log('TAP',t.id,t.x,t.y);
      await page.touchscreen.tap(t.x,t.y);
      if(i===3){await until(()=>targets.length>0);await page.screenshot({path:'out/game-core.png'});}
    }
    await until(()=>cleared);
    await page.waitForTimeout(350);
    await page.screenshot({path:'out/game-clear.png'});
    console.log('TOYFIX_BROWSER_TOUCH_OK');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
