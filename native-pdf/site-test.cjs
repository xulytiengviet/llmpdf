const {chromium}=require('playwright');
const assert=require('node:assert/strict'), fs=require('node:fs'), crypto=require('node:crypto');
const base=process.env.BILA_SITE_URL||'http://127.0.0.1:8765/';
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900}});
  const errs=[];page.on('pageerror',e=>errs.push(e.message));
  await page.goto(base);
  await page.waitForSelector('#ci-symbol.pass');
  assert.match(await page.locator('#symbol-rate').textContent(),/100%/);
  const response=await page.request.get(await page.locator('a[href$="evidence.json"]').first().evaluate(el=>el.href));assert.ok(response.ok());
  const e=await response.json();
  for(const [profile,key,pdf] of [['literal','literal','BILA-Nano.pdf'],['mixed','mixed','BILA-CVNSS.pdf']]){
   await page.locator('#model').selectOption(profile);
   await page.locator('#example').click();
   await page.locator('#count').fill('24');
   await page.locator('#run').click();
   await page.waitForFunction(()=>document.querySelector('#run-status').textContent.startsWith('PASS'),{},{timeout:30000});
   // The pre is inside a collapsed details element; innerText is empty there.
   await page.locator('details summary').click();
   const ids=JSON.parse(await page.locator('#out-ids').textContent());
   assert.deepEqual(ids,e[key].generated_ids,profile+' token parity');
   assert.ok(ids.length>0);
   await page.locator('details summary').click();
   const f=await page.request.get(await page.locator('a[href$="'+pdf+'"]').first().evaluate(el=>el.href));assert.ok(f.ok());
   const bytes=await f.body();assert.equal(bytes.length,e[key].pdf_bytes);
   assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),e[key].pdf_sha256);
   assert.ok(bytes.subarray(0,8).toString().startsWith('%PDF-'));
  }
  await page.locator('#alphabet button').nth(26).click();assert.match(await page.locator('#symbol-info').textContent(),/vòng về 26/);
  await page.locator('#ring-index').evaluate(el=>{el.value=107;el.dispatchEvent(new Event('input'));});
  assert.match(await page.locator('#ring-info').textContent(),/CRT đảo=107/);
  await page.locator('#oracle-file').setInputFiles({name:'untrusted.js',mimeType:'text/javascript',buffer:Buffer.from('throw Error("must not execute")')});
  await page.waitForFunction(()=>document.querySelector('#oracle-status').textContent.startsWith('Lỗi:'));
  assert.ok(await page.locator('#encode').isDisabled());
  await page.setViewportSize({width:390,height:844});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'mobile overflow');
  assert.deepEqual(errs,[]);
  if(!process.env.BILA_SITE_URL){
   const path='website/release/evidence.json';
   e.browser='pass';e.browser_checks=['literal token parity','mixed token parity','two PDF SHA-256 downloads','Base27','CRT108','invalid oracle rejected','mobile viewport','no page errors'];
   fs.writeFileSync(path,JSON.stringify(e,null,2));
  }
  console.log('Chromium website smoke: PASS; exact token parity, PDF checksums, responsive layout');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
