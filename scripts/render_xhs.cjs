const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('node:fs');const path=require('node:path');const assert=require('node:assert/strict');
(async()=>{
 const root=path.resolve(__dirname,'../promotion/xiaohongshu_20261104');
 const browser=await chromium.launch({headless:true,channel:'chromium',args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:1080,height:1440},deviceScaleFactor:1});
 await page.goto('http://127.0.0.1:8896/promotion/xiaohongshu_20261104/cards.html');
 await page.evaluate(()=>document.fonts.ready);
 const receipt=[];
 for(let i=1;i<=6;i++){
  const el=page.locator('#card-'+i);const height=await el.evaluate(e=>({client:e.clientHeight,scroll:e.scrollHeight}));
  assert(height.scroll<=height.client,`Card ${i} overflows: ${JSON.stringify(height)}`);
  const file=String(i).padStart(2,'0')+'.png';await el.screenshot({path:path.join(root,file)});receipt.push({file,width:1080,height:1440});
 }
 let html='<html><style>body{margin:0;background:#e0e5d8;display:grid;grid-template-columns:repeat(3,270px);gap:14px;padding:14px}img{width:270px;height:360px}</style>';
 for(let i=1;i<=6;i++)html+=`<img src="${String(i).padStart(2,'0')}.png">`;
 fs.writeFileSync(path.join(root,'contact.html'),html+'</html>');
 await page.setViewportSize({width:866,height:762});
 await page.goto('http://127.0.0.1:8896/promotion/xiaohongshu_20261104/contact.html');
 await page.screenshot({path:path.join(root,'contact-sheet.png'),fullPage:true});
 fs.writeFileSync(path.join(root,'render_verified.json'),JSON.stringify({passed:true,cards:receipt,kind:'HTML typography, Matplotlib figures, real simulator frames',spatial_scope:'rounds1and2only'},null,2)+'\n');
 console.log(JSON.stringify({passed:true,cards:6,size:'1080x1440',no_overflow:true}));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
