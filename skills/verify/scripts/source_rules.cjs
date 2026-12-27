'use strict';
const fs = require('node:fs');
const path = require('node:path');
const parser = process.argv[2];
if (!path.isAbsolute(parser) || !fs.statSync(parser).isFile()) throw Error('Trusted compiler file required');
const ts = require(parser);
const source = ts.createSourceFile(process.argv[3], fs.readFileSync(0, 'utf8'), ts.ScriptTarget.Latest, true);
if (source.parseDiagnostics.length) throw Error('Invalid source');
const rules = [];
function checkpoint(statement) {
  const siblings = statement.parent.statements;
  if (!siblings) return {};
  const after = [];
  let anchor, offset;
  for (let i = siblings.indexOf(statement)-1; i >= 0 && after.length < 12; --i) {
    if (!ts.isExpressionStatement(siblings[i])) break;
    let expr = siblings[i].expression;
    if (ts.isAwaitExpression(expr)) expr = expr.expression;
    if (!ts.isCallExpression(expr) || expr.questionDotToken) break;
    const name = expr.expression.getText(source);
    if (/^assert(\.|$)/.test(name)) {
      if (after.length) break;
      continue;
    }
    if (!/^[\w$]+(?:\.[\w$]+)*$/.test(name)) break;
    const step = [name];
    for (const arg of expr.arguments) {
      if (ts.isStringLiteral(arg)) step.push(arg.text);
      else if (ts.isNumericLiteral(arg) && Number.isSafeInteger(Number(arg.text))) step.push(Number(arg.text));
      else if (arg.kind === ts.SyntaxKind.TrueKeyword || arg.kind === ts.SyntaxKind.FalseKeyword)
        step.push(arg.kind === ts.SyntaxKind.TrueKeyword);
      else return after.length ? {after,anchor,offset} : {};
    }
    if (!anchor) {
      offset = expr.getStart(source);
      anchor = source.getLineAndCharacterOfPosition(offset).line + 1;
    }
    after.unshift(step);
  }
  return after.length ? {after,anchor,offset} : {};
}
function emit(key, node, kind, scope = {}) {
  const line = source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1;
  let value;
  if (ts.isStringLiteral(node)) value = node.text;
  if (ts.isNumericLiteral(node) && Number.isSafeInteger(Number(node.text))) value = Number(node.text);
  if (node.kind === ts.SyntaxKind.TrueKeyword) value = true;
  if (node.kind === ts.SyntaxKind.FalseKeyword) value = false;
  rules.push({key, line, kind, value, ...scope});
}
function walkObject(key, node) {
  if (!ts.isObjectLiteralExpression(node)) return emit(key, node, 'constant');
  const names = new Set();
  for (const p of node.properties) {
    if (!ts.isPropertyAssignment(p) || !(ts.isIdentifier(p.name) || ts.isStringLiteral(p.name))
        || !/^[a-zA-Z_$][\w$]*$/.test(p.name.text) || names.has(p.name.text)) return;
    names.add(p.name.text);
  }
  for (const p of node.properties) walkObject(key + '.' + p.name.text, p.initializer);
}
function visit(n) {
  if (ts.isVariableDeclarationList(n) && (n.flags & ts.NodeFlags.Const)) {
    for (const d of n.declarations) {
      if (d.initializer && ts.isIdentifier(d.name)) walkObject(d.name.text, d.initializer);
    }
  }
  if (ts.isCallExpression(n) && ts.isExpressionStatement(n.parent)
      && ['assert.equal', 'assert.strictEqual'].includes(n.expression.getText(source)) && n.arguments.length >= 2) {
    const [actual, target] = n.arguments;
    const key = actual.getText(source);
    if (/^[\w$]+(?:\(\{\}\))?(?:\.[\w$]+)*$/.test(key)) emit(key, target, 'assertion', checkpoint(n.parent));
  }
  ts.forEachChild(n, visit);
}
ts.forEachChild(source, visit);
process.stdout.write(JSON.stringify(rules));
