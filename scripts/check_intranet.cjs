// Verify that both deliverables work without external network access.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
(async()=>{
  const browser=await chromium.launch({headless:true,channel:'chromium',args:['--no-sandbox']});
  const targets=[process.env.INTRANET_PREVIEW || 'http://127.0.0.1:8897',pathToFileURL(path.join(root,'intranet/机器人权重编辑_汇报版.html')).href];
  const receipts=[];
  for(const target of targets){
    const context=await browser.newContext({viewport:{width:1440,height:1000},reducedMotion:'reduce'});
    const page=await context.newPage();
    const errors=[],external=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*',async route=>{
      const url=route.request().url();
      if(/^https?:/.test(url)&&!url.startsWith('http://127.0.0.1:8897/')){
        external.push(url);await route.abort();
      }else await route.continue();
    });
    page.on('response',r=>{if(r.status()>=400)errors.push(`${r.status()} ${r.url()}`)});
    await page.goto(target,{waitUntil:'networkidle'});
    await page.evaluate(()=>document.fonts.ready);
    const text=await page.locator('body').innerText();
    assert(!/github|\bstar\b|busuanzi|第三轮|\blong\b/i.test(text));
    assert.equal(await page.locator('a[href^="http"]').count(),0);
    assert.match(text,/尚不能确认稳定提升/);
    assert.match(text,/262\/400→272\/400/);
    assert.match(text,/1128\/2500 → 1064\/2500/);
    assert.equal(await page.locator('.round-card').count(),2);
    assert.equal(await page.locator('.task-row').count(),10);
    assert.match(await page.locator('#summary').innerText(),/\+4\.5/);
    await page.locator('[data-dataset="qwen-full"]').click();
    assert.equal(await page.locator('.task-row').count(),50);
    assert.match(await page.locator('#summary').innerText(),/\-2\.56/);
    for(const [filter,count] of [['gain',2],['loss',9],['same',39],['all',50]]){
      await page.locator(`[data-filter="${filter}"]`).click();
      assert.equal(await page.locator('.task-row').count(),count);
    }
    await page.locator('#search').fill('提锅');
    assert.equal(await page.locator('.task-row').count(),1);
    await page.locator('.task-row summary').focus();await page.keyboard.press('Enter');
    assert(await page.locator('.task-row').evaluate(e=>e.open));
    assert.match(await page.locator('.task-expanded').innerText(),/新增成功 18/);
    await page.locator('[data-dataset="pi-cal"]').click();
    assert.match(await page.locator('#summary').innerText(),/\+4\.0/);
    await page.locator('[data-dataset="pi-spatial"]').click();
    assert(await page.evaluate(()=>[...document.images].every(img=>img.complete&&img.naturalWidth>0)));
    await page.evaluate(()=>{window.__printed=false;window.print=()=>{window.__printed=true}});
    await page.locator('#print-report').click();
    assert(await page.evaluate(()=>window.__printed));
    for(const width of [320,390,768,1440,1920]){
      await page.setViewportSize({width,height:1000});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`Overflow ${width} ${target}`);
    }
    if(target.startsWith('file:')){
      await page.setViewportSize({width:1440,height:1000});
      await page.evaluate(()=>scrollTo(0,0));
      await page.screenshot({path:path.join(root,'qa/intranet-desktop.png')});
      await page.screenshot({path:path.join(root,'qa/intranet-full.png'),fullPage:true});
      await page.pdf({path:path.join(root,'intranet/机器人权重编辑_汇报版.pdf'),format:'A4',printBackground:true,preferCSSPageSize:true});
      await page.setViewportSize({width:390,height:844});
      await page.screenshot({path:path.join(root,'qa/intranet-mobile.png'),fullPage:true});
    }
    assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
    receipts.push({target,external_requests:external,errors,viewports:[320,390,768,1440,1920],checks:['only first two Spatial rounds','full-suite regressions preserved','all dataset tabs and filters','keyboard details','offline images and fonts','print control','no external requests','no horizontal overflow']});
    await context.close();
  }
  await browser.close();
  const receipt={passed:true,at:new Date().toISOString(),targets:receipts};
  fs.writeFileSync(path.join(root,'qa/intranet.json'),JSON.stringify(receipt,null,2)+'\n');
  console.log(JSON.stringify(receipt,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
