// Record visible text parts and controls for check_layout.py. Reads the page only.
function captureLayout(view, options = {}) {
  const round = n => Math.round(n * 100) / 100;
  const rect = r => [round(r.left), round(r.top), round(r.right - r.left), round(r.bottom - r.top)];
  const controls = 'button,[role=button],[role=tab],input:not([type=hidden]),select,textarea,[data-layout-role]';
  const ownsText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim());
  const items = [], taken = new Set(), groups = new Map(), layers = new Map();
  const mapped = new Map();
  for (const [selector, role] of Object.entries(options.roles || {})) {
    if (typeof role !== 'string' || !role.trim()) throw Error('Expected a role name');
    for (const el of document.querySelectorAll(selector)) {
      if (mapped.has(el) && mapped.get(el) !== role) throw Error('Conflicting layout roles');
      mapped.set(el, role);
    }
  }
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('script,style,svg,noscript,template')) continue;
    if (!mapped.has(el) && !el.matches(controls) && !ownsText(el)) continue;
    let parent = el.parentElement, inside = false;
    while (parent) { if (taken.has(parent)) { inside = true; break; } parent = parent.parentElement; }
    if (inside) continue;
    const box = el.getBoundingClientRect(), style = getComputedStyle(el);
    if (box.width < 1 || box.height < 1 || style.visibility !== 'visible') continue;
    let clip = null, hidden = false;
    for (let p = el; p; p = p.parentElement) {
      const s = getComputedStyle(p), r = p.getBoundingClientRect();
      if (+s.opacity === 0) hidden = true;
      const x = /hidden|clip/.test(s.overflowX), y = /hidden|clip/.test(s.overflowY);
      if (!x && !y) continue;
      clip = clip || {left: -1e6, top: -1e6, right: 1e6, bottom: 1e6};
      if (x) { clip.left = Math.max(clip.left, r.left); clip.right = Math.min(clip.right, r.right); }
      if (y) { clip.top = Math.max(clip.top, r.top); clip.bottom = Math.min(clip.bottom, r.bottom); }
    }
    if (hidden) continue;
    // A container that marks a role but holds other controls is measured without its text.
    const container = el.querySelector(controls) || [...mapped.keys()].some(child => child !== el && el.contains(child));
    if (!container) taken.add(el);
    const lines = [], size = parseFloat(style.fontSize);
    let area = null, source = '';
    if (!container) {
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let node, bottom = null;
      while ((node = walker.nextNode())) {
        if (node.parentElement.closest('svg,script,style')) continue;
        const s = getComputedStyle(node.parentElement);
        if (s.visibility !== 'visible') continue;
        const font = parseFloat(s.fontSize);
        let index = 0;
        for (const char of node.nodeValue) {
          const range = document.createRange();
          range.setStart(node, index); range.setEnd(node, index += char.length);
          const r = [...range.getClientRects()].pop();
          source += char;
          if (!r || !r.width && !char.trim()) { if (lines.length) lines[lines.length - 1] += ' '; continue; }
          if (!char.trim()) { if (lines.length) lines[lines.length - 1] += ' '; continue; }
          const middle = (r.top + r.bottom) / 2;
          if (bottom === null || middle > bottom) { lines.push(''); bottom = r.bottom; }
          lines[lines.length - 1] += char;
          // Font boxes can be taller than the letters, so use the type size.
          const top = middle - Math.min(font, r.height) / 2, low = middle + Math.min(font, r.height) / 2;
          area = area ? {left: Math.min(area.left, r.left), right: Math.max(area.right, r.right),
                         top: Math.min(area.top, top), bottom: Math.max(area.bottom, low)}
                      : {left: r.left, right: r.right, top, bottom: low};
        }
      }
    }
    const item = {id: `${items.length + 1}:${(el.id || source.trim().replace(/\s+/g, ' ').slice(0, 24) || el.localName)}`,
      role: mapped.get(el) || el.dataset.layoutRole || el.localName + (el.classList[0] ? '.' + el.classList[0] : ''),
      box: rect(box), font: size, pad: ['Left', 'Top', 'Right', 'Bottom'].map(k => round(parseFloat(style['padding' + k])))};
    if (area) {
      item.text = rect(area);
      item.source = source.trim().replace(/\s+/g, ' ');
      item.lines = lines.map(line => line.trim().replace(/\s+/g, ' '));
    }
    if (clip) item.clip = rect(clip);
    // Windows and fixed bars cover the page on purpose.
    let top = el;
    while (top && !top.matches('dialog,[role=dialog],[aria-modal=true],[popover]') && getComputedStyle(top).position !== 'fixed') top = top.parentElement;
    if (top) { if (!layers.has(top)) layers.set(top, layers.size + 1); item.layer = layers.get(top); }
    const owner = el.closest('[data-layout-group]');
    const p = owner && owner !== el ? owner : el.parentElement;
    if (p === owner || /flex|grid/.test(getComputedStyle(p).display)) {
      const name = p === owner ? owner.dataset.layoutGroup : p.localName + (p.classList[0] ? '.' + p.classList[0] : '');
      if (!groups.has(p)) groups.set(p, `${name}#${groups.size + 1}`);
      item.group = groups.get(p);
    }
    items.push(item);
  }
  const page = document.documentElement;
  for (const el of [page, document.body]) {
    if (!mapped.has(el)) continue;
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    if (r.width < 1 || r.height < 1 || s.visibility !== 'visible' || +s.opacity === 0) continue;
    items.push({id: 'root:' + el.localName, role: mapped.get(el), box: rect(r),
      font: parseFloat(s.fontSize),
      pad: ['Left','Top','Right','Bottom'].map(k => round(parseFloat(s['padding' + k])))});
  }
  const depth = el => parseInt(getComputedStyle(el).zIndex, 10) || 0;
  const windows = [...layers].sort((a, b) => depth(a[0]) - depth(b[0]) || a[1] - b[1])
    .map(([el, layer]) => ({layer, box: rect(el.getBoundingClientRect())}));
  return {view, windows, ...(options.required_roles ? {required_roles: options.required_roles} : {}), bounds: [0, 0, page.clientWidth, Math.max(page.clientHeight, page.scrollHeight)], items};
}
