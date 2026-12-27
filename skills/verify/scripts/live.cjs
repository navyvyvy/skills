// Execute only explicitly reviewed local applications and plans.
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const origin='https://snapshot.invalid';
const body=fs.readFileSync(path.join(__dirname,'geometry.js'),'utf8');
const {discover,act}=require('./discover.cjs');
async function capture(browser,root,plan,variant=''){
  root=fs.realpathSync(root);
  const rows=[];
  for(const [width,height] of plan.sizes){
    const ctx=await browser.newContext({viewport:{width,height},locale:'ko-KR',serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'});
    const blocked=new Set(),missing=new Set(),errors=[];
    try{
      await ctx.route('**/*',route=>{
        const u=new URL(route.request().url());
        if(u.origin!==origin||route.request().method()!=='GET'){blocked.add(u.hostname);return route.abort()}
        try{
          const f=fs.realpathSync(path.resolve(root,'.'+decodeURIComponent(u.pathname==='/'?'/index.html':u.pathname)));
          const rel=path.relative(root,f);
          if(rel.startsWith('..')||path.isAbsolute(rel)||!/\.(html|css|js|mjs|json|svg|webp|png|jpg|woff2?|ico)$/i.test(f))throw Error('unsupported asset');
          return route.fulfill({path:f,headers:{'Content-Security-Policy':"default-src 'self' data: blob:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'none'; object-src 'none'; frame-src 'none'; base-uri 'none'; form-action 'none'"}});
        }catch{missing.add(u.pathname);return route.fulfill({status:404,body:''})}
      });
      await ctx.routeWebSocket('**/*',ws=>ws.close());
      const page=await ctx.newPage();
      page.setDefaultTimeout(4000);
      page.on('pageerror',e=>errors.push(e.name));
      const entry=plan.entry||'index.html';
      if(!/^[a-zA-Z0-9_/-]+\.html$/.test(entry))throw Error('invalid entry');
      await page.goto(origin+'/'+entry,{waitUntil:'load',timeout:15000});
      if(variant)await page.addStyleTag({content:variant});
      const steps=await discover(page,root,plan.goal);
      for(const step of steps){
        await act(page,step);
        await page.evaluate(async()=>{await document.fonts.ready;
          await Promise.allSettled(document.getAnimations().filter(a=>a.effect?.getComputedTiming().endTime<1200).map(a=>Promise.race([a.finished,new Promise(r=>setTimeout(r,1300))])));
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
        if(new URL(page.url()).origin!==origin)throw Error('unexpected navigation');
        const state=await page.evaluate('(()=>{'+body+';return measure(document)})()');
        const lang=await page.locator('html').getAttribute('lang');
        if(step.lang&&lang!==step.lang)throw Error('language transition failed');
        const cues={};
        for(const selector of step.cues||[]){
          const node=page.locator(selector);
          await node.waitFor({state:'visible'});
          cues[selector]=(await node.innerText()).trim();
        }
        rows.push({step,name:step.name,width,height,lang,cues,state,blocked:[...blocked],missing:[...missing],errors:[...errors]});
      }
    }catch(err){
      throw Error('Review required at '+width+'px. Runtime errors: '+[...new Set(errors)].join(',')+'; missing resources: '+missing.size+'; '+err.message);
    }finally{await ctx.close()}
  }
  return rows
}
async function launch(){
 return chromium.launch({headless:true,...(process.env.VERIFY_CHROME?{executablePath:process.env.VERIFY_CHROME}:{})})
}
module.exports={launch,capture};
if(require.main===module)(async()=>{
 const args=process.argv.slice(2),pos=args.indexOf('--goal');
 const goal=pos<0?undefined:args.splice(pos,2)[1];
 if((pos>=0&&!goal?.trim())||args.includes('--goal')||args.length>4)throw Error('Supply one nonempty --goal and at most one entry page');
 const [flag,root,dest,entry]=args;
 if(flag!=='--trusted-local'||!dest||fs.existsSync(dest))throw Error('node live.cjs --trusted-local SNAPSHOT NEW_CAPTURE.json [entry.html] [--goal "short request"]');
 const plan={entry,goal,sizes:[[360,800],[1280,900]]};
 const browser=await launch();
 try{const rows=await capture(browser,root,plan);fs.writeFileSync(dest,JSON.stringify(rows,null,2),{flag:'wx'});
   if(rows.some(r=>r.errors.length||r.missing.length||r.blocked.length||!Object.keys(r.state.rows).length||r.state.duplicates.length)){
     console.error('Incomplete measurements. Inspect the capture.');process.exitCode=2;
   }else console.log(rows.length,'checkpoints recorded')}finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=2});
