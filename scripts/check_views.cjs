const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('node:fs');const path=require('node:path');const assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({headless:true,channel:'chromium',args:['--no-sandbox']});
 const dir=path.resolve(__dirname,'../public-dist');const origin='https://xiaolanliu.github.io/weight-editor-blog/';
 const official=fs.readFileSync(process.env.BUSUANZI_SCRIPT,'utf8');
 for(const failed of [false,true]){
  const c=await b.newContext();let increments=0;
  await c.route(origin+'**',r=>{let file=new URL(r.request().url()).pathname.slice('/weight-editor-blog/'.length)||'index.html';let mime=file.endsWith('.html')?'text/html':file.endsWith('.css')?'text/css':file.endsWith('.js')?'application/javascript':undefined;return r.fulfill({body:fs.readFileSync(path.join(dir,file)),contentType:mime})});
  await c.route('https://api.github.com/repos/xiaolanliu/weight-editor-blog',r=>r.fulfill({json:{stargazers_count:0}}));
  await c.route('https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js',r=>failed?r.abort():r.fulfill({body:official,contentType:'application/javascript'}));
  await c.route('https://busuanzi.ibruce.info/busuanzi?**',r=>{increments++;assert.equal(r.request().headers().referer,origin);const callback=new URL(r.request().url()).searchParams.get('jsonpCallback');assert(/^BusuanziCallback_\d+$/.test(callback));return r.fulfill({body:callback+'({page_pv:42,site_pv:55,site_uv:12})',contentType:'application/javascript'})});
  const p=await c.newPage();await p.goto(origin);
  await p.waitForFunction(s=>document.querySelector('#page-views').dataset.counterState===s,failed?'unavailable':'loaded');
  assert.equal(await p.locator('#busuanzi_value_page_pv').innerText(),failed?'—':'42');assert.equal(increments,failed?0:1);
  await p.locator('[data-dataset="qwen-full"]').click();assert.equal(await p.locator('.task-row').count(),50);
  assert.equal(increments,failed?0:1);await c.close();
 }
 console.log(JSON.stringify({passed:true,mocked_counter:true,checks:['official script integration','full article referrer','one PV per navigation','no PV on task tabs','failure leaves article usable']}));await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
