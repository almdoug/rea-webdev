// Extracts diffLines/hunkInstruction from extension.js and checks them without VS Code.
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/../vscode-wlanguage/extension.js', 'utf8');
const grab = name => src.slice(src.indexOf(`function ${name}(`), src.indexOf('\n}\n', src.indexOf(`function ${name}(`)) + 2);
const { diffLines, hunkInstruction } = new Function(
  [grab('plural'), grab('diffLines'), grab('hunkInstruction')].join('\n') + '; return { diffLines, hunkInstruction };')();

function apply(a, b) {
  // apply hunks top-down using the IDE instructions' numbering to check they stay valid
  const ide = a.slice();
  let shift = 0;
  for (const h of diffLines(a, b)) {
    const at = h.aStart + shift;
    ide.splice(at, h.aLen, ...b.slice(h.bStart, h.bStart + h.bLen));
    console.log('  ', hunkInstruction(h, shift));
    shift += h.bLen - h.aLen;
  }
  return ide;
}

const cases = [
  [['a', 'b', 'c', 'd'], ['a', 'B', 'c', 'd']],
  [['a', 'b', 'c', 'd'], ['a', 'b', 'x', 'y', 'c', 'd']],
  [['a', 'b', 'c', 'd', 'e'], ['a', 'd', 'e']],
  [['if x', '\tfoo()', 'END', '', 'return 1'], ['if x', '\tfoo()', '\tbar()', 'END', '', 'return 2']],
  [['x'], ['n', 'x']],
];
let ok = true;
for (const [a, b] of cases) {
  const r = apply(a, b);
  const pass = JSON.stringify(r) === JSON.stringify(b);
  ok = ok && pass;
  console.log(pass ? 'OK ' : 'FAIL', JSON.stringify(a), '->', JSON.stringify(b));
}
process.exit(ok ? 0 : 1);
