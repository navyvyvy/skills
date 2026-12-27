'use strict';
// Parse input provided by the scanner. Never require a project module.
const fs = require('node:fs');
const path = require('node:path');
const parser = process.argv[2];
if (!path.isAbsolute(parser) || !fs.statSync(parser).isFile()) throw Error('Trusted compiler file required');
const ts = require(parser);
function links([name, text]) {
  const file = ts.createSourceFile(name, text, ts.ScriptTarget.Latest, true);
  if (file.parseDiagnostics.length) return null;
  const uses = new Map(), edges = [];
  const line = n => file.getLineAndCharacterOfPosition(n.getStart(file)).line + 1;
  function visit(n) {
    if (ts.isImportDeclaration(n)) {
      const clause = n.importClause;
      if (!clause || clause.isTypeOnly || !ts.isStringLiteral(n.moduleSpecifier)) return;
      const ids = clause.name ? [clause.name.text] : [];
      const bindings = clause.namedBindings;
      if (bindings && ts.isNamedImports(bindings)) {
        for (const item of bindings.elements) if (!item.isTypeOnly) ids.push(item.name.text);
      } else if (bindings) ids.push(bindings.name.text);
      edges.push({ref:n.moduleSpecifier.text, line:line(n), ids, kind:'import'});
      return;
    }
    if (ts.isIdentifier(n) && !(ts.isVariableDeclaration(n.parent) && n.parent.name === n)
        && !(ts.isPropertyAccessExpression(n.parent) && n.parent.name === n)
        && !(ts.isPropertyAssignment(n.parent) && n.parent.name === n)) {
      if (!uses.has(n.text)) uses.set(n.text,line(n));
    }
    if (ts.isCallExpression(n)) {
      const target = n.expression.getText(file);
      const arg = n.arguments[0];
      if (target === 'require' && arg && ts.isStringLiteral(arg) && ts.isVariableDeclaration(n.parent)
          && ts.isIdentifier(n.parent.name)) {
        edges.push({ref:arg.text, line:line(n), ids:[n.parent.name.text], kind:'require'});
      }
      if (['readFileSync','fs.readFileSync'].includes(target) && arg && ts.isNewExpression(arg)
          && arg.expression.getText(file)==='URL' && arg.arguments?.length===2
          && ts.isStringLiteral(arg.arguments[0]) && arg.arguments[1].getText(file)==='import.meta.url') {
        edges.push({ref:arg.arguments[0].text,line:line(n),kind:'read'});
      }
    }
    ts.forEachChild(n, visit);
  }
  visit(file);
  return edges.map(e => {
    if (e.ids) {
      e.uses = e.ids.filter(id=>uses.has(id)).map(id=>[id,uses.get(id)]);
      delete e.ids;
    }
    return e;
  });
}
const data = JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(data.map(links)));
