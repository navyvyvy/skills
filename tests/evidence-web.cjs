// Local fixture for custom properties, nested mappings and root boxes.
const path = require('node:path');
const assert = require('node:assert/strict');
const {chromium} = require('playwright');

(async () => {
  const browser = await chromium.launch({executablePath: process.env.VERIFY_CHROME || undefined});
  try {
    const tab = await browser.newPage();
    await tab.setContent('<style>html{width:640px;--space:16px}#child{padding:var(--space)}</style>' +
      '<div class="parent">Label<span id="child">Body</span></div>');
    for (const script of ['fit/scripts/capture_web.js', 'reuse/scripts/probe_css.js'])
      await tab.addScriptTag({path:path.join(__dirname, '../skills', script)});
    const trace = await tab.evaluate(async () => {
      const rule = document.styleSheets[0].cssRules[0];
      const settle = () => new Promise(resolve => requestAnimationFrame(() => resolve()));
      const live = await traceCSS(rule, '--space', '22px', ['padding-left'], settle);
      const child = document.querySelector('#child');
      child.style.paddingLeft = '16px';
      const copy = await traceCSS(rule, '--space', '22px', ['padding-left'], settle);
      child.removeAttribute('style');
      return {live: live.moved, copy: copy.unchanged, initial:rule.style.getPropertyValue('--space')};
    });
    assert(trace.live.some(k => k.endsWith('#child:padding-left')));
    assert.deepEqual(trace.copy, trace.live);
    assert.equal(trace.initial, '16px');
    const result = await tab.evaluate(async () => {
      const root = document.documentElement;
      const read = () => ({pad: getComputedStyle(document.querySelector('#child')).paddingLeft});
      const settle = () => new Promise(resolve => requestAnimationFrame(() => resolve()));
      const probe = await probeCSS(root, '--space', '22px', read, settle);
      if (root.hasAttribute('style')) throw Error('unexpected inline attribute');
      root.style.setProperty('--space', '18px', 'important');
      try {
        await probeCSS(root, '--space', '30px', () => {
          if (read().pad === '30px') {
            root.style.color = 'red';
            throw Error('intentional failure');
          }
          return read();
        }, settle);
        throw Error('the callback should fail');
      } catch (err) {
        if (err.message !== 'intentional failure') throw err;
      }
      const view = captureLayout('page', {
        roles: {html:'canvas', '.parent':'group', '#child':'leaf'},
        required_roles: ['canvas', 'leaf', 'absent']
      });
      return {probe, view, final:read().pad, priority:root.style.getPropertyPriority('--space'),
        color:root.style.color};
    });
    assert.deepEqual(result.probe, {change:['16px','22px'], before:{pad:'16px'}, after:{pad:'22px'}});
    assert.equal(result.final, '18px');
    assert.equal(result.color, 'red');
    assert.equal(result.priority, 'important');
    assert.deepEqual(result.view.required_roles, ['canvas','leaf','absent']);
    assert.equal(result.view.items.find(i => i.role === 'canvas').box[2], 640);
    assert(result.view.items.some(i => i.role === 'leaf'));
    assert(result.view.items.some(i => i.role === 'group'));
    console.log('Browser probe and selector checks passed');
  } finally {
    await browser.close();
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
