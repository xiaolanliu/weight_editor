const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({headless:true,channel:'chromium',args:['--no-sandbox']});
  const origin=process.env.BLOG_PREVIEW||'http://127.0.0.1:8893';
  const endpoint='https://api.github.com/repos/xiaolanliu/weight-editor-blog';
  const cases=[
    {name:'zero is a real count',value:0,text:'0',state:'loaded'},
    {name:'positive API count',value:27,text:'27',state:'loaded'},
    {name:'recent cache',cache:3,text:'3',state:'cached',requests:0},
    {name:'API rate limit',status:403,text:'—',state:'unavailable'},
    {name:'invalid API data',value:'bad',text:'—',state:'unavailable'},
    {name:'storage unavailable',value:7,blockedStorage:true,text:'7',state:'loaded'}
  ];
  for(const t of cases){
    const context=await browser.newContext();let requests=0;
    if(t.cache!==undefined)await context.addInitScript(n=>localStorage.setItem('weight-editor-blog:stars:v1',JSON.stringify({count:n,at:Date.now()})),t.cache);
    if(t.blockedStorage)await context.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw new DOMException('Storage disabled','SecurityError')}}));
    await context.route(endpoint,route=>{requests++;const h=route.request().headers();assert.equal(h.authorization,undefined);assert.equal(h.cookie,undefined);assert.equal(h.referer,undefined);return route.fulfill({status:t.status||200,json:{stargazers_count:t.value}})});
    const page=await context.newPage();await page.goto(origin);
    await page.waitForFunction(s=>document.querySelector('#github-star').dataset.counterState===s,t.state);
    assert.equal(await page.locator('#github-star-count').innerText(),t.text);
    assert.equal(await page.locator('#github-star').getAttribute('href'),'https://github.com/xiaolanliu/weight-editor-blog');
    assert.equal(await page.locator('.task-row').count(),10);
    if(t.requests!==undefined)assert.equal(requests,t.requests);
    await context.close();
  }
  console.log(JSON.stringify({passed:true,mocked_api:true,cases:cases.map(t=>t.name)}));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
