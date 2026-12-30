'use strict';
// Instrument only the entry test in memory. No project file is rewritten.
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
const {types} = require('node:util');
const {registerHooks} = require('node:module');
const {promiseHooks} = require('node:v8');
const ts = require(process.env.VERIFY_PARSER);
const test = pathToFileURL(process.argv[1]).href;
const log = process.env.VERIFY_EVENTS;
const settled = new WeakSet();
const floating = new WeakMap();
let count = 0, invocation = 0;
function emit(row) {
  if (++count > 10000) throw Error('Observation limit');
  fs.appendFileSync(log, JSON.stringify(row) + '\n');
}
promiseHooks.onSettled(p => {
  settled.add(p);
  if (floating.has(p)) for (const id of floating.get(p)) emit({event:'settlement', id});
});
// Only outcome checks opt into an observation at the selected call boundaries.
const watched = new Set();
function capture(phase) {
  const file = process.env.VERIFY_OUTPUT;
  if (!file) return;
  const target = log + '.' + phase;
  try {
    const stat = fs.lstatSync(file, {throwIfNoEntry:false});
    if (!stat) fs.writeFileSync(target + '.absent', '', {flag:'wx'});
    else if (stat.isFile() && stat.nlink === 1 && stat.size <= 256000000 && fs.realpathSync(file) === file) {
      const digest = require('node:crypto').createHash('sha256');
      const fd = fs.openSync(file, 'r');
      try {
        const buffer = Buffer.allocUnsafe(65536);
        let total = 0, size;
        while ((size = fs.readSync(fd, buffer, 0, buffer.length, null))) {
          total += size;
          if (total > stat.size) return;
          digest.update(buffer.subarray(0, size));
        }
        if (total === stat.size)
          fs.writeFileSync(target + '.sha256', digest.digest('hex'), {flag:'wx'});
      } finally { fs.closeSync(fd); }
    }
  } catch {
    // No marker means unobserved. Do not change the result of the tested call.
  }
}
const recorder = {
  scope(line) { emit({event:'scope',line}); },
  start(id, step, line, awaited) {
    const call = ++invocation;
    emit({event:'start', id:call, site:id, line, step, awaited});
    if (step[0] === process.env.VERIFY_ACTION) {
      watched.add(call);
      capture('before');
    }
    return call;
  },
  end(id, result, awaited) {
    let status = awaited ? 'await_completed' : 'returned';
    if (!awaited && types.isPromise(result)) {
      status = settled.has(result) ? 'unawaited_signal' : 'unawaited';
      if (!settled.has(result)) {
        if (!floating.has(result)) floating.set(result, []);
        floating.get(result).push(id);
      }
    }
    if (watched.delete(id)) capture('completed');
    emit({event:'end', id, status});
    return result;
  },
  sample(line, key, value) {
    const scalar = typeof value === 'boolean' || Number.isSafeInteger(value)
      || (typeof value === 'string' && value.length <= 512) || value === null;
    emit(scalar ? {event:'state', line, key, value} : {event:'unsupported', line, key});
    return value;
  }
};
const token = '__verify_record_v1__';
if (token in globalThis) throw Error('Recorder collision');
Object.defineProperty(globalThis, token, {value:recorder});

function rewrite(source) {
  if (source.includes(token)) throw Error('Recorder collision');
  const file = ts.createSourceFile(process.argv[1], source, ts.ScriptTarget.Latest, true);
  if (file.parseDiagnostics.length) throw Error('Unsupported syntax');
  const edits = [];
  function wrap(node, prefix, suffix) {
    edits.push([node.getStart(file),prefix],[node.getEnd(),suffix]);
  }
  function visit(n) {
    if (ts.isFunctionLike(n)) {
      const parent = n.parent;
      if (!ts.isCallExpression(parent) || !/^(test|it|describe)(\.\w+)?$/.test(parent.expression.getText(file))
          || !n.body || !ts.isBlock(n.body)) return;
      const line = file.getLineAndCharacterOfPosition(n.getStart(file)).line + 1;
      const first = n.body.statements.find(s => !(ts.isExpressionStatement(s) && ts.isStringLiteral(s.expression)));
      if (first) edits.push([first.getStart(file),token+'.scope('+line+');',1]);
    }
    const expr = ts.isExpressionStatement(n) ? n.expression :
      ts.isVariableDeclaration(n) && n.initializer && ts.isAwaitExpression(n.initializer) ? n.initializer : null;
    if (expr) {
      const awaited = ts.isAwaitExpression(expr);
      const call = awaited ? expr.expression : expr;
      if (ts.isCallExpression(call) && !call.questionDotToken) {
        const name = call.expression.getText(file);
        const id = call.getStart(file);
        const line = file.getLineAndCharacterOfPosition(id).line+1;
        if (['assert.equal','assert.strictEqual'].includes(name) && call.arguments.length >= 2) {
          const arg = call.arguments[0], key = arg.getText(file);
          if (/^[\w$]+(?:\.[\w$]+)*$/.test(key)) {
            wrap(arg, token+'.sample('+line+','+JSON.stringify(key)+',',')');
          }
        } else if (/^[\w$]+(?:\.[\w$]+)*$/.test(name) && !/^assert(\.|$)/.test(name)
                   && !['super','import','eval'].includes(name) && !/^(test|it|describe)(\.|$)/.test(name)) {
          const args = call.arguments.map(a => {
            if (ts.isStringLiteral(a) && a.text.length <= 128) return a.text;
            if (ts.isNumericLiteral(a) && Number.isSafeInteger(Number(a.text))) return Number(a.text);
            if (a.kind === ts.SyntaxKind.TrueKeyword || a.kind === ts.SyntaxKind.FalseKeyword)
              return a.kind === ts.SyntaxKind.TrueKeyword;
            return null;
          });
          const step = JSON.stringify([name,...args]);
          wrap(expr,token+'.end('+token+'.start('+id+','+step+','+line+','+awaited+'),',','+awaited+')');
        }
      }
    }
    ts.forEachChild(n,visit);
  }
  visit(file);
  let end = source.length;
  const chunks = [];
  for (const [pos,value] of edits.sort((a,b)=>b[0]-a[0] || (a[2]||0)-(b[2]||0))) {
    chunks.push(source.slice(pos,end),value);
    end = pos;
  }
  chunks.push(source.slice(0,end));
  return chunks.reverse().join('');
}
registerHooks({
  load(url,ctx,next) {
    const result = next(url,ctx);
    if (url !== test) return result;
    const code = result.source == null ? fs.readFileSync(process.argv[1],'utf8') :
      Buffer.from(result.source).toString('utf8');
    return {...result, source:rewrite(code)};
  }
});
