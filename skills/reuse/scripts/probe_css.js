// Run only on a disposable page. The caller chooses a rule and reads scalar observations.
async function probeCSS(element, property, value, read, settle) {
  if (!/^--[\w-]+$/.test(property) || !value || typeof settle !== 'function')
    throw Error('Supply a custom property, trial value and settle function');
  const style = element.style;
  const inline = typeof element.hasAttribute === 'function';
  const hadStyle = inline && element.hasAttribute('style');
  const original = style.getPropertyValue(property);
  const priority = style.getPropertyPriority(property);
  const current = () => (inline ? getComputedStyle(element) : style).getPropertyValue(property).trim();
  const snapshot = async () => {
    const data = await read();
    if (!data || Array.isArray(data) || typeof data !== 'object' || !Object.keys(data).length)
      throw Error('Return nonempty named measurements');
    for (const v of Object.values(data))
      if (!(typeof v === 'string' && v.trim()) && typeof v !== 'boolean' && !Number.isFinite(v))
        throw Error('Supply scalar values only');
    return {...data};
  };
  await settle();
  const from = current();
  if (!from) throw Error('Rule is not defined');
  const before = await snapshot();
  try {
    style.setProperty(property, value, 'important');
    await settle();
    const to = current();
    if (!to || to === from) throw Error('Trial did not change the rule');
    return {change: [from, to], before, after: await snapshot()};
  } finally {
    if (original) style.setProperty(property, original, priority);
    else style.removeProperty(property);
    if (inline && !hadStyle && element.getAttribute('style') === '') element.removeAttribute('style');
    await settle();
    if (current() !== from) throw Error('Rule was not restored');
  }
}

// Find candidate consumers without a list of selectors. Use on a static DOM only.
async function traceCSS(rule, property, value, metrics, settle, scope = document) {
  if (!Array.isArray(metrics) || !metrics.length ||
      !metrics.every(m => typeof m === 'string' && m && CSS.supports(m, 'initial') && !m.startsWith('--')))
    throw Error('Supply standard computed property names');
  const elements = [scope, ...scope.querySelectorAll('*')].filter(el => el.nodeType === 1);
  if (elements.length * metrics.length > 50000) throw Error('Use a smaller scope');
  const readings = () => {
    const current = [scope, ...scope.querySelectorAll('*')].filter(el => el.nodeType === 1);
    if (current.length !== elements.length || current.some((el, i) => el !== elements[i]))
      throw Error('The DOM changed during the trial');
    const data = {};
    elements.forEach((el, i) => {
      const style = getComputedStyle(el);
      for (const metric of metrics) {
        const key = i + ':' + el.localName + (el.id ? '#' + el.id : '') + ':' + metric;
        data[key] = style.getPropertyValue(metric);
      }
    });
    return data;
  };
  const result = await probeCSS(rule, property, value, readings, settle);
  const restored = readings();
  const moved = [], unchanged = [];
  for (const [key, before] of Object.entries(result.before)) {
    if (restored[key] !== before) throw Error('Measurements did not return to baseline');
    if (result.after[key] !== before) moved.push(key);
    else if (before === result.change[0]) unchanged.push(key);
  }
  return {...result, moved, unchanged};
}
