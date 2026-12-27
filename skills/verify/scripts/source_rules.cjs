'use strict';
const fs = require('node:fs');
const path = require('node:path');
const parser = process.argv[2];
if (!path.isAbsolute(parser) || !fs.statSync(parser).isFile()) throw Error('Trusted compiler file required');
const ts = require(parser);
const source = ts.createSourceFile(process.argv[3], fs.readFileSync(0, 'utf8'), ts.ScriptTarget.Latest, true);
if (source.parseDiagnostics.length) throw Error('Invalid source');
const rules = [];
function emit(key, node, kind) {
  const line = source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1;
  let value;
  if (ts.isStringLiteral(node)) value = node.text;
  if (ts.isNumericLiteral(node) && Number.isSafeInteger(Number(node.text))) value = Number(node.text);
  if (node.kind === ts.SyntaxKind.TrueKeyword) value = true;
  if (node.kind === ts.SyntaxKind.FalseKeyword) value = false;
  rules.push({key, line, kind, value});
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
    if (/^[\w$]+(?:\(\{\}\))?(?:\.[\w$]+)*$/.test(key)) emit(key, target, 'assertion');
  }
  ts.forEachChild(n, visit);
}
ts.forEachChild(source, visit);
process.stdout.write(JSON.stringify(rules));
