// Recognize a narrow subset of literal tests. Test files are read, never imported.
const fs=require('node:fs'),path=require('node:path');
const unsafe=/destroy|erase|confirm|checkout|purchase|transfer|subscribe|sign.?in|register|결제|확정|가입|로그인|delete|remove|reset|pay|purchase|submit|upload|post|send|save|download|logout|sign.?out|publish|삭제|구매|결제|보내|전송|저장|초기화|제출|탈퇴|다운로드/i;
function tests(root){
  const flows=[];
  function walk(dir,depth){
    if(depth>5)return;
    for(const e of fs.readdirSync(dir,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){
      const file=path.join(dir,e.name);
      if(e.isSymbolicLink()||e.name.startsWith('.')||['dist','vendor','build','node_modules','coverage'].includes(e.name))continue;
      if(e.isDirectory()){walk(file,depth+1);continue}
      if(!e.isFile()||!/\.(?:spec|test)\.[cm]?[jt]sx?$/.test(e.name)||fs.statSync(file).size>500000)continue;
      const lines=fs.readFileSync(file,'utf8').split(/\r?\n/);
      for(let i=0;i<lines.length;i++){
        const open=lines[i].match(/^\s*await page\.getByRole\(['"]button['"],\s*\{\s*name:\s*([/'"])([^/'"\\^$*+?()[\]{}|]{1,90})\1\s*\}\)\.click\(\);?\s*$/);
        const dialog=lines[i+1]?.match(/^\s*await expect\(page\.getByRole\(['"]dialog['"],\s*\{\s*name:\s*(['"])(.+?)\1\s*\}\)\)\.toBeVisible\(\)/);
        if(!open||!dialog||unsafe.test(open[2]))continue;
        const flow={opener:open[2],dialog:dialog[2],source:path.relative(root,file).split(path.sep).join('/')+':'+(i+1)};
        for(let j=i+2;j<Math.min(i+10,lines.length);j++){
          if(!lines[j].trim()||/^\s*await expect\(page\..*\.to(?:HaveCount|BeEnabled|BeVisible)\(/.test(lines[j]))continue;
          const click=lines[j].match(/^\s*await page\.locator\((['"])(\[(?:data-[\w-]*(?:info|help|detail|guide)[\w-]*)=["'][\w-]+["']\])\1\)\.click\(\)/);
          const check=lines[j+1]?.match(/^\s*await expect\(page\.locator\(['"](#[\w-]+)['"]\)\)\.toContainText\((['"])(.+?)\2\)/);
          if(click&&check&&!unsafe.test(click[2]))flow.follow={click:click[2],ready:check[1],expected:check[3]};
          break;
        }
        flows.push(flow);
      }
    }
  }
  walk(root,0);
  return flows;
}
async function discover(page,root,goal){
  const meta=await page.evaluate(()=>{
    const valid=s=>/^[a-zA-Z_][\w-]*$/.test(s);
    const visible=n=>n.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&!n.disabled;
    const buttons=[...document.querySelectorAll('button[type="button"],button:not([type])')].filter(visible);
    const language=document.documentElement.lang;
    const langs=buttons.map(n=>n.dataset.lang).filter(v=>v&&/^[a-zA-Z-]{2,10}$/.test(v));
    const links=[];
    for(const b of buttons){
      const id=b.getAttribute('aria-controls'),target=document.getElementById(id);
      if(!target||!valid(b.id)||!valid(id))continue;
      const label=b.getAttribute('aria-label')||b.innerText;
      if(target.matches('dialog')&&b.getAttribute('aria-haspopup')==='dialog')links.push({kind:'dialog',id,b:b.id,label});
      if(target.matches('[role=tabpanel]')&&b.getAttribute('role')==='tab')links.push({kind:'tab',id,b:b.id,label,active:b.getAttribute('aria-selected')==='true'});
    }
    return {language,langs,links};
  });
  if(goal!==undefined){
    const flows=[];
    for(const t of tests(root)){
      if(await page.getByRole('button',{name:t.opener}).count()===1)flows.push(t);
    }
    return require('./scope.cjs').select(meta,flows,goal);
  }
  const steps=[{name:'initial',ready:'body',source:'entry'}];
  const language=v=>({name:'language '+v,click:'button[data-lang="'+v+'"]',ready:'html[lang="'+v+'"]',lang:v,source:'button[data-lang] + html[lang]'});
  const other=meta.langs.find(v=>v!==meta.language);
  const switched=other&&meta.langs.includes(meta.language)&&new Set(meta.langs).size===meta.langs.length;
  if(switched)steps.push(language(other));
  const tabs=meta.links.filter(x=>x.kind==='tab');
  const current=tabs.filter(t=>t.active);
  if(current.length===1&&tabs.length>1){
    for(const t of [...tabs.filter(t=>!t.active).slice(0,6),current[0]]){
      steps.push({name:'tab '+t.id,click:'#'+t.b,ready:'#'+t.id,selected:true,source:'role=tab + aria-controls'});
    }
  }
  for(const link of meta.links.filter(t=>t.kind==='dialog').slice(0,3)){
    steps.push({name:'open '+link.id,click:'#'+link.b,ready:'#'+link.id+'[open]',source:'aria-controls + dialog'});
    steps.push({name:'close '+link.id,close:'#'+link.id,ready:'#'+link.b,source:'dialog close button'});
  }
  if(switched)steps.push(language(meta.language));
  const used=new Set();
  for(const t of tests(root)){
    if(used.has(t.opener)||used.size>=3)continue;
    if(await page.getByRole('button',{name:t.opener}).count()!==1)continue;
    used.add(t.opener);
    steps.push({name:'open '+t.opener,role:t.opener,dialog:t.dialog,source:t.source});
    if(t.follow)steps.push({name:'inspect '+t.opener,...t.follow,source:t.source});
    steps.push({name:'close '+t.opener,closeRole:t.dialog,returnRole:t.opener,source:t.source});
  }
  if(steps.length<2)throw Error('Review required: no supported transitions found');
  return steps;
}
async function act(page,s){
  const dialog=name=>page.getByRole('dialog',{name,exact:true});
  const button=name=>page.getByRole('button',{name});
  const modal=s.closeRole?dialog(s.closeRole):s.close?page.locator(s.close):null;
  let hit=modal?modal.getByRole('button',{name:/^(close|cancel|닫기|취소|×)$/i}):s.role?button(s.role):s.click?page.locator(s.click):null;
  if(hit){
    if(await hit.count()!==1)throw Error('Missing or ambiguous control: '+s.name);
    const label=await hit.evaluate(n=>{
      if(!n.matches('button')||n.type==='submit'||n.hasAttribute('formaction')||n.closest('a[href]'))return null;
      return [n.innerText,n.getAttribute('aria-label'),n.title,n.id].join(' ');
    });
    if(label===null||unsafe.test(label))throw Error('Unsupported action: '+s.name);
    if(s.selected&&!(await hit.evaluate(n=>n.matches('[role=tab][aria-controls]'))))throw Error('Invalid tab');
    await hit.click();
  }
  if(modal)await modal.waitFor({state:'hidden'});
  const ready=s.dialog?dialog(s.dialog):s.returnRole?button(s.returnRole):page.locator(s.ready);
  await ready.waitFor({state:'visible'});
  if(s.selected&&await hit.getAttribute('aria-selected')!=='true')throw Error('Tab was not selected');
  if(s.expected&&!((await ready.innerText()).includes(s.expected)))throw Error('Expected text missing');
}
module.exports={discover,act,tests};
