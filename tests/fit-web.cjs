// Capture a small local page and confirm that planted layout faults are reported.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {chromium} = require('playwright');

const scripts = path.join(__dirname, '../skills/fit/scripts');
const page = (extra, words = '저장') => `<!doctype html><meta charset=utf8><style>
*{box-sizing:border-box}body{margin:0;font:16px/1.5 sans-serif}
.row{display:flex;gap:12px;padding:20px}.b{width:100px;height:48px;padding:8px 16px;font:16px/1.2 sans-serif}
p{width:150px;margin:20px;word-break:keep-all}${extra}</style>
<div class=row><button class=b id=one>${words}</button><button class=b id=two>취소</button><button class=b id=three><span>삭제</span></button></div>
<p id=copy>오늘은 손님이 아주 많이 찾아오셨습니다 감사합니다</p>`;

(async () => {
  const browser = await chromium.launch({executablePath: process.env.VERIFY_CHROME || undefined});
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'layout-'));
  const file = path.join(folder, 'views.json');
  async function check(html) {
    const tab = await browser.newPage({viewport: {width: 480, height: 400}});
    await tab.setContent(html);
    await tab.addScriptTag({path: path.join(scripts, 'capture_web.js')});
    const view = await tab.evaluate(() => captureLayout('home'));
    await tab.close();
    fs.writeFileSync(file, JSON.stringify([view]));
    const run = spawnSync(process.env.PYTHON || 'python3', ['-B', path.join(scripts, 'check_layout.py'), file], {encoding: 'utf8'});
    assert.notEqual(run.status, 2, run.stderr);
    const {findings} = JSON.parse(run.stdout);
    return {view, defects: findings.filter(f => f.level === 'defect'), looks: findings.filter(f => f.level === 'look')};
  }
  try {
    const clean = await check(page(''));
    assert.deepEqual(clean.defects, []);
    assert.equal(clean.view.items.length, 4);
    assert.equal(clean.view.items[2].source, '삭제');
    const copy = clean.view.items[3];
    assert.ok(copy.lines.length > 1);
    assert.equal(copy.lines.join(' '), copy.source);
    for (const [css, problem, words] of [
      ['#two{height:40px}', 'size'], ['#two{padding-left:4px}', 'padding'], ['#three{margin-left:9px}', 'gap'],
      ['#three{position:relative;top:7px}', 'alignment'], ['#three{margin-left:-40px}', 'overlap'],
      ['p{word-break:break-all;width:97px}', 'broken word'], ['#one{white-space:nowrap}', 'overflow', '아주 긴 저장 버튼 이름입니다'],
      ['.row{width:600px}#three{margin-left:200px}', 'off-screen'],
    ]) {
      const {defects} = await check(page(css, words));
      assert.ok(defects.some(f => f.problem === problem), `${problem}: ${JSON.stringify(defects)}`);
    }
    const window = '<div role=dialog style="position:fixed;left:20px;top:80px;width:200px;height:90px;background:#fff"><p style="margin:10px">창에 뜬 안내 문구입니다</p></div>';
    const covered = await check(page('') + window);
    assert.deepEqual(covered.defects, []);
    assert.equal(covered.view.windows.length, 1);
    assert.ok(covered.looks.some(f => f.problem === 'layer'), JSON.stringify(covered.looks));
    const loose = await check(page('') + window.replace('role=dialog ', '').replace('fixed', 'absolute'));
    assert.ok(loose.defects.some(f => f.problem === 'overlap'), JSON.stringify(loose.defects));
    console.log('Web layout capture passed');
  } finally {
    // One screen with a short and a long label. The button must stay where it is.
  async function states(style) {
    const views = [];
    for (const [name, words] of [['short', '저장'], ['long', '지금까지 고른 내용을 모두 저장하기']]) {
      const tab = await browser.newPage({viewport: {width: 480, height: 400}});
      await tab.setContent(page(style, words));
      await tab.addScriptTag({path: path.join(scripts, 'capture_web.js')});
      views.push(await tab.evaluate(v => captureLayout(v, {screen: 'home', fixed: '#two'}), name));
      await tab.close();
    }
    fs.writeFileSync(file, JSON.stringify(views));
    const run = spawnSync(process.env.PYTHON || 'python3', ['-B', path.join(scripts, 'check_layout.py'), file], {encoding: 'utf8'});
    return JSON.parse(run.stdout).findings.filter(f => f.problem === 'moved' && f.level === 'defect');
  }
  assert.equal((await states('.b{flex:none}')).length, 0);
  assert.ok((await states('.b{width:auto;flex:none}')).some(f => f.detail.startsWith('left')));
  await browser.close();
    fs.rmSync(folder, {recursive: true, force: true});
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
