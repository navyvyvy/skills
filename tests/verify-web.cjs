// Optional local integration checks. No app repository or external server required.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const dir=path.resolve(__dirname,'../skills/verify/scripts');
const {capture,launch}=require(path.join(dir,'live.cjs'));
const {tests}=require(path.join(dir,'discover.cjs'));
async function run(){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'verify-test-'));
 const write=s=>fs.writeFileSync(path.join(root,'index.html'),'<!doctype html><html lang=en><body>'+s+'</body></html>');
 const p={sizes:[[400,800]]};
 const browser=await launch();
 try{
  write('<button type=button id=open aria-controls=box aria-haspopup=dialog onclick="box.showModal()">Details</button><dialog id=box><button id=done type=button onclick="box.close()">Close</button></dialog>');
  const a=await capture(browser,root,p);
  assert.equal(a.length,3);
  const scoped=await capture(browser,root,{...p,goal:'Details'});
  assert.equal(scoped.length,3);
  await assert.rejects(capture(browser,root,{...p,goal:'unknown panel'}),/Review required/);
  const compare=(rows,n)=>{
    for(const [name,value] of [['a',a],['b',rows]])fs.writeFileSync(path.join(root,name+'.json'),JSON.stringify(value));
    const proc=spawnSync(process.env.PYTHON||'python',['-B',path.join(dir,'live_check.py'),path.join(root,'a.json'),path.join(root,'b.json')],{encoding:'utf8'});
    assert.equal(proc.status,n,proc.stderr||proc.stdout);
    return JSON.parse(proc.stdout);
  };
  compare(await capture(browser,root,p,'#done{color:teal}'),0);
  const changed=compare(await capture(browser,root,p,'dialog[open] #done{padding-right:47px}'),1);
  assert(changed.checkpoints[1].measurements[0].findings.some(x=>x.reason==='padding'));
  compare(a.slice(1),2);
  write('<button type=button role=tab aria-selected=true aria-controls=a id=x onclick="a.hidden=false;b.hidden=true;this.ariaSelected=true;y.ariaSelected=false">Overview</button><button type=button role=tab aria-selected=false aria-controls=b id=y onclick="a.hidden=true;b.hidden=false;this.ariaSelected=true;x.ariaSelected=false">Details</button><section role=tabpanel id=a>A</section><section role=tabpanel id=b hidden>B</section>');
  const tabs=await capture(browser,root,p);
  assert.deepEqual(tabs.map(t=>t.name),['initial','tab b','tab a']);
  const focused=await capture(browser,root,{...p,goal:'Details'});
  assert.deepEqual(focused.map(t=>t.name),['initial','en tab b','en tab a']);
  write('<button type=button>Plain</button>');
  await assert.rejects(capture(browser,root,p),/no supported transitions/);
  write('<button type=button id=open aria-controls=box aria-haspopup=dialog>Delete</button><dialog id=box></dialog>');
  await assert.rejects(capture(browser,root,p),/Unsupported action/);
  fs.writeFileSync(path.join(root,'sample.spec.js'),"throw Error('do not execute tests');\nawait page.getByRole('button', { name: /Details/ }).click();\nawait expect(page.getByRole('dialog', { name: 'Plan' })).toBeVisible();");
  assert.equal(tests(root)[0].dialog,'Plan');
  console.log('Local workflow checks passed');
 }finally{await browser.close(); for(const name of ['a.json','b.json','index.html','sample.spec.js']){const f=path.join(root,name);if(fs.existsSync(f))fs.unlinkSync(f)}fs.rmdirSync(root)}
}
run().catch(e=>{console.error(e);process.exitCode=1});
