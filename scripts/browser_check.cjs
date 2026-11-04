// PLAYWRIGHT_MODULE may point at an existing installation; no package changes required.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
(async()=>{
  const browser=await chromium.launch({headless:true,channel:'chromium',args:['--no-sandbox']});
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  await page.emulateMedia({reducedMotion:'reduce'});
  const errors=[], requests=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('response',r=>{if(r.status()>=400)errors.push(`${r.status()} ${r.url()}`)});
  const origin=process.env.BLOG_PREVIEW || 'http://127.0.0.1:8893';
  const githubApi='https://api.github.com/repos/xiaolanliu/weight-editor-blog';
  if(process.env.LIVE_GITHUB_STARS!=='1') await page.route(githubApi,route=>route.fulfill({json:{stargazers_count:17}}));
  page.on('request',r=>{if(!r.url().startsWith(origin)&&r.url()!==githubApi&&!r.url().startsWith('https://busuanzi.ibruce.info/'))requests.push(r.url())});
  assert.equal((await page.context().cookies()).length,0);
  const response=await page.goto(origin,{waitUntil:'networkidle'});
  assert.equal(response.status(),200);
  assert.equal(new URL(page.url()).hostname,new URL(origin).hostname);
  await page.evaluate(()=>document.fonts.ready);
  await page.waitForFunction(()=>['loaded','cached','unavailable'].includes(document.querySelector('#github-star').dataset.counterState));
  assert.equal(await page.locator('#github-star').getAttribute('href'),'https://github.com/xiaolanliu/weight-editor-blog');
  assert.equal(await page.locator('header #github-star').count(),1);
  assert.equal(await page.locator('footer #github-star').count(),0);
  assert.equal(await page.locator('footer #page-views').count(),1);
  assert(!/第三轮/.test(await page.locator('body').innerText()));
  assert.match(await page.locator('#pi05').innerText(),/262\/400→272\/400/);
  if(process.env.LIVE_GITHUB_STARS!=='1')assert.equal(await page.locator('#github-star-count').innerText(),'17');
  assert.equal(await page.locator('.task-row').count(),10);
  assert.match(await page.locator('#summary').innerText(),/\+4\.5/);
  await page.locator('[data-filter="gain"]').click();assert.equal(await page.locator('.task-row').count(),7);
  await page.locator('[data-filter="loss"]').click();assert.equal(await page.locator('.task-row').count(),3);
  await page.locator('[data-dataset="pi-cal"]').click();assert.match(await page.locator('#summary').innerText(),/\+4\.0/);
  await page.locator('[data-dataset="qwen-full"]').click();assert.equal(await page.locator('.task-row').count(),50);
  assert.match(await page.locator('#summary').innerText(),/\-2\.56/);
  for(const [filter,count] of [['gain',2],['loss',9],['same',39],['all',50]]){
    await page.locator(`[data-filter="${filter}"]`).click();assert.equal(await page.locator('.task-row').count(),count);
  }
  await page.locator('#search').fill('提锅');assert.equal(await page.locator('.task-row').count(),1);
  const summary=page.locator('.task-row summary');await summary.focus();await page.keyboard.press('Enter');
  assert(await page.locator('.task-row').evaluate(e=>e.open));
  assert.match(await page.locator('.task-expanded').innerText(),/新增成功 18/);
  await page.locator('#search').fill('unmatched task');assert.equal(await page.locator('.empty').count(),1);
  await page.locator('#search').fill('');await page.locator('#sort').selectOption('delta');
  assert.match(await page.locator('.task-row').first().innerText(),/放物入柜/);
  assert.equal(await page.locator('[data-dataset="pi-long"]').count(),0);
  assert.equal(await page.locator('.brand,.brand-mark,.repo-link').count(),0);
  assert.equal(await page.locator('a[href*="github.com/xiaolanliu/weight_editor"]').count(),0);
  assert(!/\blong\b/i.test(await page.locator('body').innerText()));
  assert(await page.locator('#edits').evaluate(e=>e.getBoundingClientRect().top<document.querySelector('#reasoning').getBoundingClientRect().top));
  assert.match(await page.locator('.essay-lead').innerText(),/自行把修改位置转向/);
  for(const file of ['app.js','style.css','favicon.svg'])
    assert.equal((await page.request.get(origin+'/'+file)).status(),200);
  for(const size of [320,390,768,1440]){
    await page.setViewportSize({width:size,height:900});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`Overflow at ${size}`);
    assert(await page.locator('#github-star').evaluate(e=>{const r=e.getBoundingClientRect();const h=document.querySelector('header').getBoundingClientRect();return r.left>innerWidth/2&&r.right<=innerWidth&&r.top>=h.top&&r.bottom<=h.bottom}),`Star placement at ${size}`);
  }
  await page.locator('[data-dataset="pi-spatial"]').click();
  await page.setViewportSize({width:1440,height:1000});await page.evaluate(()=>scrollTo(0,0));
  await page.screenshot({path:path.join(root,'qa/desktop.png'),fullPage:true});
  await page.screenshot({path:path.join(root,'qa/hero.png')});
  await page.setViewportSize({width:390,height:844});await page.evaluate(()=>scrollTo(0,0));
  await page.screenshot({path:path.join(root,'qa/mobile.png'),fullPage:true});
  assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
  const receipt={passed:true,fresh_browser_context:true,initial_cookies:0,navigation_status:response.status(),final_url:page.url(),star_count:await page.locator('#github-star-count').innerText(),star_state:await page.locator('#github-star').getAttribute('data-counter-state'),page_views:await page.locator('#busuanzi_value_page_pv').innerText(),views_state:await page.locator('#page-views').getAttribute('data-counter-state'),mocked_star_api:process.env.LIVE_GITHUB_STARS!=='1',viewports:[320,390,768,1440],checks:['top-right Star and footer views','first two Spatial rounds only','dataset values','all task filters','search','sort','keyboard details','public assets and removed internal links','no overflow','only intended statistics services'],errors,at:new Date().toISOString()};
  fs.writeFileSync(path.join(root,'qa/browser.json'),JSON.stringify(receipt,null,2)+'\n');
  console.log(JSON.stringify(receipt));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
