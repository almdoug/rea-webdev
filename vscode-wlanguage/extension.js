// WLanguage / WEBDEV Explorer — read-only navigation over sources exported by wdsrc.export.
const vscode = require('vscode');
const path = require('path');
const fs = require('fs');
const cp = require('child_process');

const REGION_RE = /^\s*\/\/#region\s+(.*?)(?:\s+\[([^\]]*)\])?\s*$/;
const PROC_RE = /^\s*(?:procedure|procédure|function|fonction)\s+(?:(?:public|private|protected|global|abstract|virtual|internal|local|publique|privée|protégée|globale|abstraite|virtuelle|interne)\s+)*([\w$À-ſ]+)/i;
const TYPE_FOLDERS = ['Pages', 'Templates', 'Classes', 'Procedures', 'BrowserProcedures', 'Windows', 'Reports', 'Styles', 'Other'];
const TYPE_LABEL = {
  Pages: 'Páginas', Templates: 'Templates', Classes: 'Classes', Procedures: 'Procedures globais',
  BrowserProcedures: 'Procedures de navegador', Windows: 'Janelas', Reports: 'Relatórios', Styles: 'Estilos', Other: 'Outros'
};
const KIND_ICON = {
  Page: 'browser', Class: 'symbol-class', Method: 'symbol-method', Procedure: 'symbol-function', Property: 'symbol-property',
  Constructor: 'symbol-constructor', Destructor: 'symbol-constructor', Button: 'symbol-event', Edit: 'symbol-field',
  Table: 'table', Column: 'symbol-field', Combo: 'list-selection', Cell: 'symbol-namespace', Popup: 'window',
  Layout: 'layout', Looper: 'list-ordered', Link: 'link', Image: 'file-media', CheckBox: 'check', Radio: 'circle-large-outline'
};

/** Loaded manifests: [{root, data}] */
let manifests = [];
let filterText = '';

function findManifests() {
  const out = [];
  for (const folder of vscode.workspace.workspaceFolders || []) {
    const cfgOut = vscode.workspace.getConfiguration('webdev').get('outputDir');
    const candidates = [];
    if (cfgOut) candidates.push(path.isAbsolute(cfgOut) ? cfgOut : path.join(folder.uri.fsPath, cfgOut));
    candidates.push(folder.uri.fsPath);
    const outDir = path.join(folder.uri.fsPath, 'out');
    if (fs.existsSync(outDir)) for (const d of fs.readdirSync(outDir)) candidates.push(path.join(outDir, d));
    for (const c of candidates) {
      const m = path.join(c, 'manifest.json');
      if (fs.existsSync(m) && !out.find(x => x.root === c)) {
        try { out.push({ root: c, data: JSON.parse(fs.readFileSync(m, 'utf8')) }); }
        catch (e) { vscode.window.showWarningMessage(`manifest inválido: ${m}: ${e.message}`); }
      }
    }
  }
  return out;
}

// ------------------------------------------------------------------ symbol index

/** name(lowercase) -> [{uri, line, label}] built from manifests (elements, procedures, methods). */
let symbolIndex = new Map();

function addSymbol(name, entry) {
  const k = name.toLowerCase();
  if (!symbolIndex.has(k)) symbolIndex.set(k, []);
  symbolIndex.get(k).push(entry);
}

function buildIndex() {
  symbolIndex = new Map();
  for (const m of manifests) {
    for (const el of m.data.elements) {
      const uri = vscode.Uri.file(path.join(m.root, el.file));
      const base = path.basename(el.file, '.wl');
      addSymbol(base, { uri, line: 0, label: `${base} (${el.type})`, kind: el.type });
      for (const r of el.regions) {
        const parts = r.element.split('.');
        const last = parts[parts.length - 1];
        if (['Procedure', 'Method', 'Property', 'Constructor', 'Destructor'].includes(r.kind) && last && !last.startsWith('[')) {
          addSymbol(last, { uri, line: r.codeLine - 1, label: `${base}.${last} (${r.kind})`, kind: r.kind });
          if (el.type === 'Classes') addSymbol(`${base}.${last}`, { uri, line: r.codeLine - 1, label: `${base}.${last}`, kind: r.kind });
        } else if (r.kind !== 'Page' && r.kind !== 'Class' && last && !last.startsWith('[')) {
          addSymbol(last, { uri, line: r.line - 1, label: `${base} ▸ ${r.title}`, kind: r.kind });
        }
      }
    }
  }
}

// ------------------------------------------------------------------ tree

class Node {
  constructor(label, opts = {}) {
    this.label = label;
    this.children = opts.children || [];
    this.uri = opts.uri;
    this.line = opts.line;
    this.icon = opts.icon;
    this.description = opts.description;
    this.tooltip = opts.tooltip;
    this.title = opts.title;
  }
}

function buildTree() {
  const roots = [];
  for (const m of manifests) {
    const byType = new Map();
    for (const el of m.data.elements) {
      const name = path.basename(el.file, '.wl');
      if (filterText && !name.toLowerCase().includes(filterText) &&
          !el.regions.some(r => r.title.toLowerCase().includes(filterText))) continue;
      if (!byType.has(el.type)) byType.set(el.type, []);
      const uri = vscode.Uri.file(path.join(m.root, el.file));
      // group regions by element path (control) -> events
      const groups = new Map();
      for (const r of el.regions) {
        if (filterText && !name.toLowerCase().includes(filterText) && !r.title.toLowerCase().includes(filterText)) continue;
        const key = r.element;
        if (!groups.has(key)) groups.set(key, { kind: r.kind, regions: [] });
        groups.get(key).regions.push(r);
      }
      const children = [];
      for (const [key, g] of groups) {
        const parts = key.split('.');
        const label = parts.length > 1 ? parts.slice(1).join(' ▸ ') : (parts[0] === name ? '(elemento)' : parts[0]);
        const evNodes = g.regions.map(r => new Node(r.eventName, {
          uri, line: r.line - 1, icon: 'zap', title: r.title,
          description: `${r.lineCount} linhas`,
          tooltip: `${r.title}\nAutores: ${r.authors.join(', ') || '-'}\nÚltima alteração: ${fmtTime(r.lastModified)}\nev=${hex(r.event)} lang=${hex(r.lang)}`
        }));
        if (evNodes.length === 1 && ['Procedure', 'Method', 'Property', 'Constructor', 'Destructor'].includes(g.kind)) {
          const n = evNodes[0];
          n.label = label; n.icon = KIND_ICON[g.kind] || 'symbol-function'; n.description = g.kind;
          children.push(n);
        } else {
          children.push(new Node(label, { children: evNodes, icon: KIND_ICON[g.kind] || 'symbol-misc', description: g.kind,
            uri, line: g.regions[0].line - 1 }));
        }
      }
      byType.get(el.type).push(new Node(name, { children, uri, line: 0, icon: el.type === 'Classes' ? 'symbol-class' : 'file-code',
        description: `${el.regions.length}` }));
    }
    const typeNodes = TYPE_FOLDERS.filter(t => byType.has(t)).map(t =>
      new Node(TYPE_LABEL[t] || t, { children: byType.get(t).sort((a, b) => a.label.localeCompare(b.label)), icon: 'folder',
        description: `${byType.get(t).length}` }));
    if (manifests.length > 1) roots.push(new Node(m.data.project, { children: typeNodes, icon: 'project' }));
    else roots.push(...typeNodes);
  }
  return roots;
}

class Provider {
  constructor() { this._ev = new vscode.EventEmitter(); this.onDidChangeTreeData = this._ev.event; this.tree = []; }
  refresh() { this.tree = buildTree(); this._ev.fire(); }
  getChildren(n) { return n ? n.children : this.tree; }
  getTreeItem(n) {
    const item = new vscode.TreeItem(n.label, n.children.length ?
      (filterText ? vscode.TreeItemCollapsibleState.Expanded : vscode.TreeItemCollapsibleState.Collapsed) :
      vscode.TreeItemCollapsibleState.None);
    if (n.icon) item.iconPath = new vscode.ThemeIcon(n.icon);
    item.description = n.description;
    item.tooltip = n.tooltip;
    if (n.uri && !n.children.length) item.command = { command: 'webdev.open', title: 'Abrir', arguments: [n.uri, n.line, n.title] };
    return item;
  }
}

// ------------------------------------------------------------------ helpers

function hex(n) { return '0x' + Number(n).toString(16); }
function fmtTime(t) { return t ? new Date(t * 1000).toLocaleString('pt-BR') : '-'; }

async function openAt(uri, line, title) {
  const doc = await vscode.workspace.openTextDocument(uri);
  const ed = await vscode.window.showTextDocument(doc, { preview: true });
  if (title) {
    // the file may have local edits: locate the region by its title, nearest to the manifest line
    const hits = regionsOf(doc).filter(r => r.title === title);
    if (hits.length) line = hits.reduce((a, b) => Math.abs(b.start - line) < Math.abs(a.start - line) ? b : a).start;
  }
  const pos = new vscode.Position(Math.max(0, line || 0), 0);
  ed.selection = new vscode.Selection(pos, pos);
  ed.revealRange(new vscode.Range(pos, pos), vscode.TextEditorRevealType.AtTop);
}

function regionsOf(doc) {
  const res = [];
  let cur = null;
  for (let i = 0; i < doc.lineCount; i++) {
    const text = doc.lineAt(i).text;
    const m = REGION_RE.exec(text);
    if (m) { cur = { title: m[1], meta: m[2] || '', start: i }; continue; }
    if (cur && /^\s*\/\/#endregion\b/.test(text)) { cur.end = i; res.push(cur); cur = null; }
  }
  return res;
}

function manifestEntryFor(doc) {
  for (const m of manifests) {
    const rel = path.relative(m.root, doc.uri.fsPath).replace(/\\/g, '/');
    const el = m.data.elements.find(e => e.file === rel);
    if (el) return el;
  }
  return null;
}

// ------------------------------------------------------------------ language features

const symbolProvider = {
  provideDocumentSymbols(doc) {
    const out = [];
    for (const r of regionsOf(doc)) {
      const parts = r.title.split(' ▸ ');
      const range = new vscode.Range(r.start, 0, r.end, 0);
      const kind = /Procedure|Method|Constructor|Destructor/.test(r.meta) ? vscode.SymbolKind.Function :
        /Property/.test(r.meta) ? vscode.SymbolKind.Property : vscode.SymbolKind.Event;
      const sym = new vscode.DocumentSymbol(parts.join(' ▸ '), r.meta, kind, range, new vscode.Range(r.start, 0, r.start, 0));
      out.push(sym);
    }
    return out;
  }
};

const workspaceSymbolProvider = {
  provideWorkspaceSymbols(query) {
    const q = query.toLowerCase();
    const out = [];
    for (const [k, list] of symbolIndex) {
      if (q && !k.includes(q)) continue;
      for (const e of list) {
        out.push(new vscode.SymbolInformation(e.label,
          /Procedure|Method/.test(e.kind) ? vscode.SymbolKind.Function : vscode.SymbolKind.Object, '',
          new vscode.Location(e.uri, new vscode.Position(e.line, 0))));
        if (out.length > 500) return out;
      }
    }
    return out;
  }
};

const definitionProvider = {
  provideDefinition(doc, pos) {
    const range = doc.getWordRangeAtPosition(pos, /[$A-Za-z_À-ſ][\w$À-ſ]*(?:(?:::|\.)[A-Za-z_À-ſ][\wÀ-ſ]*)?/);
    if (!range) return;
    const word = doc.getText(range);
    const tries = [word, word.replace('::', '.'), word.split(/::|\./).pop(), word.split(/::|\./)[0]];
    // prefer same document for local procedures / controls
    for (const w of tries) {
      const list = symbolIndex.get(w.toLowerCase());
      if (!list) continue;
      const local = list.filter(e => e.uri.fsPath === doc.uri.fsPath);
      const pick = local.length ? local : list;
      return pick.slice(0, 20).map(e => new vscode.Location(e.uri, new vscode.Position(e.line, 0)));
    }
  }
};

// ------------------------------------------------------------------ local changes vs. pristine export

/** Path of the pristine (exact export) copy of a .wl file, or null. */
function pristinePath(doc) {
  for (const m of manifests) {
    const rel = path.relative(m.root, doc.uri.fsPath);
    if (rel.startsWith('..') || path.isAbsolute(rel)) continue;
    const p = path.join(m.root, '.wdsrc', 'pristine', rel);
    if (fs.existsSync(p)) return p;
  }
  return null;
}

const pristineCache = new Map(); // path -> {mtime, lines}
function pristineLines(p) {
  const mtime = fs.statSync(p).mtimeMs;
  const c = pristineCache.get(p);
  if (c && c.mtime === mtime) return c.lines;
  const lines = fs.readFileSync(p, 'utf8').replace(/\r\n/g, '\n').split('\n');
  pristineCache.set(p, { mtime, lines });
  return lines;
}

/** Regions of a line array keyed by "header#occurrence". */
function regionsOfLines(lines) {
  const res = [], seen = {};
  let cur = null;
  for (let i = 0; i < lines.length; i++) {
    const t = lines[i];
    if (REGION_RE.test(t)) { cur = { hdr: t.trim(), start: i }; continue; }
    if (cur && /^\s*\/\/#endregion\b/.test(t)) {
      const n = seen[cur.hdr] || 0; seen[cur.hdr] = n + 1;
      res.push({ key: `${cur.hdr}#${n}`, start: cur.start, end: i, body: lines.slice(cur.start + 1, i) });
      cur = null;
    }
  }
  return res;
}

/** Line diff (LCS) -> hunks {aStart, aLen, bStart, bLen}, 0-based within the bodies. */
function diffLines(a, b) {
  let pre = 0;
  while (pre < a.length && pre < b.length && a[pre] === b[pre]) pre++;
  let suf = 0;
  while (suf < a.length - pre && suf < b.length - pre && a[a.length - 1 - suf] === b[b.length - 1 - suf]) suf++;
  const A = a.slice(pre, a.length - suf), B = b.slice(pre, b.length - suf);
  if (!A.length && !B.length) return [];
  if (A.length * B.length > 4e6) return [{ aStart: pre, aLen: A.length, bStart: pre, bLen: B.length }];
  const n = A.length, m = B.length;
  const dp = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
  for (let i = n - 1; i >= 0; i--)
    for (let j = m - 1; j >= 0; j--)
      dp[i][j] = A[i] === B[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const hunks = [];
  let i = 0, j = 0, h = null;
  const flush = () => { if (h) { hunks.push(h); h = null; } };
  while (i < n || j < m) {
    if (i < n && j < m && A[i] === B[j]) { flush(); i++; j++; continue; }
    if (!h) h = { aStart: pre + i, aLen: 0, bStart: pre + j, bLen: 0 };
    if (j < m && (i >= n || dp[i][j + 1] >= dp[i + 1][j])) { h.bLen++; j++; }
    else { h.aLen++; i++; }
  }
  flush();
  return hunks;
}

/** [{region (doc coords), hunks, isNew}] for every region of the document that differs from the export. */
function localChanges(doc) {
  const p = pristinePath(doc);
  if (!p) return [];
  const base = new Map(regionsOfLines(pristineLines(p)).map(r => [r.key, r]));
  const lines = [];
  for (let i = 0; i < doc.lineCount; i++) lines.push(doc.lineAt(i).text);
  const out = [];
  for (const r of regionsOfLines(lines)) {
    const orig = base.get(r.key);
    if (!orig) { out.push({ region: r, hunks: [{ aStart: 0, aLen: 0, bStart: 0, bLen: r.body.length }], isNew: true }); continue; }
    const hunks = diffLines(orig.body, r.body);
    if (hunks.length) out.push({ region: r, hunks, isNew: false });
  }
  return out;
}

function plural(n, s, p) { return `${n} ${n === 1 ? s : p}`; }

/** Instruction for applying a hunk in the IDE, with line numbers valid when applied top-down. */
function hunkInstruction(h, shift) {
  const at = h.aStart + shift + 1; // 1-based line in the IDE event, after previous hunks were applied
  if (!h.aLen) return `Na IDE: inserir ${plural(h.bLen, 'linha', 'linhas')} ${at > 1 ? `após a linha ${at - 1}` : 'no início'}`;
  const range = h.aLen === 1 ? `a linha ${at}` : `as linhas ${at}–${at + h.aLen - 1}`;
  if (!h.bLen) return `Na IDE: apagar ${range}`;
  return `Na IDE: substituir ${range} por ${plural(h.bLen, 'linha', 'linhas')}`;
}

const changedLineDeco = vscode.window.createTextEditorDecorationType({
  isWholeLine: true,
  backgroundColor: new vscode.ThemeColor('diffEditor.insertedLineBackground'),
  overviewRulerColor: new vscode.ThemeColor('editorOverviewRuler.addedForeground'),
  overviewRulerLane: vscode.OverviewRulerLane.Left,
});
const deletedLineDeco = vscode.window.createTextEditorDecorationType({
  isWholeLine: true,
  borderColor: new vscode.ThemeColor('editorOverviewRuler.deletedForeground'),
  borderStyle: 'solid', borderWidth: '0 0 2px 0',
  overviewRulerColor: new vscode.ThemeColor('editorOverviewRuler.deletedForeground'),
  overviewRulerLane: vscode.OverviewRulerLane.Left,
});

function decorate(editor) {
  if (!editor || editor.document.languageId !== 'wlanguage') return;
  const changed = [], deleted = [];
  for (const c of localChanges(editor.document)) {
    const base = c.region.start + 1;
    for (const h of c.hunks) {
      if (h.bLen) changed.push(new vscode.Range(base + h.bStart, 0, base + h.bStart + h.bLen - 1, 0));
      else {
        const l = Math.max(c.region.start, base + h.bStart - 1);
        deleted.push({ range: new vscode.Range(l, 0, l, 0), hoverMessage: `${plural(h.aLen, 'linha removida', 'linhas removidas')} aqui` });
      }
    }
  }
  editor.setDecorations(changedLineDeco, changed);
  editor.setDecorations(deletedLineDeco, deleted);
}

const lensEmitter = new vscode.EventEmitter();

const codeLensProvider = {
  onDidChangeCodeLenses: lensEmitter.event,
  provideCodeLenses(doc) {
    const showAuthors = vscode.workspace.getConfiguration('webdev').get('showAuthors');
    const lenses = [];
    const changes = new Map(localChanges(doc).map(c => [c.region.start, c]));
    const el = showAuthors && manifestEntryFor(doc);
    const meta = new Map();
    if (el) for (const r of el.regions) { if (!meta.has(r.title)) meta.set(r.title, []); meta.get(r.title).push(r); }
    const used = {};
    for (const r of regionsOf(doc)) {
      const at = new vscode.Range(r.start, 0, r.start, 0);
      const c = changes.get(r.start);
      if (c && !c.isNew) {
        lenses.push(new vscode.CodeLens(at, {
          title: '$(cloud-upload) Gravar no WEBDEV', command: 'webdev.applyChanges', arguments: [doc.uri, r.start],
          tooltip: 'Grava este bloco no arquivo do projeto (o elemento precisa estar em check-out e fechado na IDE)'
        }));
        lenses.push(new vscode.CodeLens(at, {
          title: `$(diff) ${plural(c.hunks.length, 'alteração', 'alterações')} · ver diff`, command: 'webdev.showDiff', arguments: [doc.uri, r.start]
        }));
        let shift = 0;
        for (const h of c.hunks) {
          const line = c.region.start + 1 + (h.bLen ? h.bStart : Math.max(0, h.bStart - 1));
          const lines = c.region.body.slice(h.bStart, h.bStart + h.bLen);
          lenses.push(new vscode.CodeLens(new vscode.Range(line, 0, line, 0), h.bLen ? {
            title: `$(copy) ${hunkInstruction(h, shift)} · copiar`, command: 'webdev.copyLines',
            arguments: [lines, hunkInstruction(h, shift), r.title],
            tooltip: 'Copia só estas linhas. Os números valem aplicando as alterações de cima para baixo.'
          } : { title: `$(trash) ${hunkInstruction(h, shift)}`, command: '' }));
          shift += h.bLen - h.aLen;
        }
      } else if (c && c.isNew) {
        lenses.push(new vscode.CodeLens(at, { title: '$(warning) Bloco novo/renomeado: não existe na exportação original', command: '' }));
      }
      lenses.push(new vscode.CodeLens(at, {
        title: '$(copy) Copiar bloco', command: 'webdev.copyBlock', arguments: [doc.uri, r.start, r.end],
        tooltip: 'Copia o código inteiro deste bloco (sem as marcações)'
      }));
      const list = meta.get(r.title);
      if (list) {
        const k = used[r.title] || 0; used[r.title] = k + 1;
        const m = list[Math.min(k, list.length - 1)];
        lenses.push(new vscode.CodeLens(at, {
          title: `${m.authors.join(', ') || '?'} · ${fmtTime(m.lastModified)}`, command: ''
        }));
      }
    }
    return lenses;
  }
};

async function copyLines(lines, instruction, title) {
  await vscode.env.clipboard.writeText(lines.join('\r\n'));
  vscode.window.showInformationMessage(`Copiado. ${instruction} em "${title}".`);
}

// ------------------------------------------------------------------ write back to the project

/** The author written on new/changed lines; asked once and kept in the user settings. */
async function getAuthor() {
  const cfg = vscode.workspace.getConfiguration('webdev');
  let author = (cfg.get('author') || '').trim();
  if (!author) {
    author = ((await vscode.window.showInputBox({
      prompt: 'Seu usuário no GDS (gravado como autor das linhas alteradas)', placeHolder: 'ex.: DOUGLAS', ignoreFocusOut: true
    })) || '').trim();
    if (!author) return null;
    await cfg.update('author', author, vscode.ConfigurationTarget.Global);
  }
  return author;
}

function manifestFor(doc) {
  for (const m of manifests) {
    const rel = path.relative(m.root, doc.uri.fsPath).replace(/\\/g, '/');
    const el = m.data.elements.find(e => e.file === rel);
    if (el) return { m, el };
  }
  return null;
}

function runPython(args, input, cwd) {
  const py = vscode.workspace.getConfiguration('webdev').get('python') || 'python';
  return new Promise(resolve => {
    const proc = cp.spawn(py, args, { cwd });
    let out = '', err = '';
    proc.stdout.on('data', d => { out += d.toString('utf8'); });
    proc.stderr.on('data', d => { err += d.toString('utf8'); });
    proc.on('error', e => resolve({ ok: false, error: `não foi possível rodar o Python (${e.message})` }));
    proc.on('close', () => {
      try { resolve(JSON.parse(out)); } catch (e) { resolve({ ok: false, error: (err || out).trim().split('\n').slice(-3).join(' ') }); }
    });
    proc.stdin.end(Buffer.from(JSON.stringify(input), 'utf8'));
  });
}

/** Write the changed regions of a .wl (or only the one starting at `regionStart`) into the source file. */
async function applyChanges(uri, regionStart) {
  const ed = vscode.window.activeTextEditor;
  uri = uri || (ed && ed.document.uri);
  if (!uri) return;
  const doc = await vscode.workspace.openTextDocument(uri);
  if (doc.isDirty) await doc.save();
  const found = manifestFor(doc);
  const p = pristinePath(doc);
  if (!found || !p) { vscode.window.showWarningMessage('Arquivo fora de um projeto exportado.'); return; }
  let changes = localChanges(doc);
  if (regionStart !== undefined) changes = changes.filter(c => c.region.start === regionStart);
  if (!changes.length) { vscode.window.showInformationMessage('Nada a gravar: o bloco é igual ao do projeto.'); return; }
  if (changes.some(c => c.isNew)) {
    vscode.window.showErrorMessage('Há blocos novos ou com o título alterado; só é possível gravar blocos existentes.');
    return;
  }
  // pristine regions are in manifest order: map "header#occurrence" -> manifest region
  const keys = regionsOfLines(pristineLines(p)).map(r => r.key);
  const byKey = new Map(keys.map((k, i) => [k, found.el.regions[i]]));
  const edits = [];
  for (const c of changes) {
    const r = byKey.get(c.region.key);
    if (!r || !r.elemId) {
      vscode.window.showErrorMessage('Manifest desatualizado: reexporte o projeto (WEBDEV: Exportar) e tente de novo.');
      return;
    }
    edits.push({ elemId: r.elemId, event: r.event, lang: r.lang, occurrence: r.slotOcc || 0, lines: c.region.body });
  }
  const author = await getAuthor();
  if (!author) return;
  const source = path.join(found.m.data.projectDir, found.el.source);
  const res = await vscode.window.withProgress({ location: vscode.ProgressLocation.Notification,
    title: `Gravando ${found.el.source}…` }, () => runPython(['-m', 'wdsrc.apply'], { source, author, edits }, exporterRoot()));
  if (!res.ok) {
    vscode.window.showErrorMessage(`Não foi gravado: ${res.error}`);
    return;
  }
  const n = res.report.filter(x => x.linesWritten !== undefined).reduce((a, x) => a + x.linesWritten, 0);
  vscode.window.showInformationMessage(`Gravado em ${found.el.source}: ${plural(n, 'linha', 'linhas')} com autor ${author}. ` +
    'Reabra o elemento na IDE para ver a alteração.');
  // refresh the export so the pristine copy matches the project again
  const s = exportSettings();
  if (s && !watchProc) await exportOnce(s.projectDir, s.outDir);
}

async function showDiff(uri, regionStart) {
  const doc = await vscode.workspace.openTextDocument(uri);
  const p = pristinePath(doc);
  if (!p) { vscode.window.showWarningMessage('Sem exportação original para comparar (reexporte o projeto).'); return; }
  await vscode.commands.executeCommand('vscode.diff', vscode.Uri.file(p), uri,
    `${path.basename(uri.fsPath)} (exportado ↔ alterado)`, { selection: new vscode.Range(regionStart || 0, 0, regionStart || 0, 0) });
}

async function copyBlock(uri, start, end) {
  const doc = await vscode.workspace.openTextDocument(uri);
  const lines = [];
  for (let i = start + 1; i < end; i++) lines.push(doc.lineAt(i).text);
  await vscode.env.clipboard.writeText(lines.join('\r\n'));
  const title = (REGION_RE.exec(doc.lineAt(start).text) || [])[1] || '';
  vscode.window.setStatusBarMessage(`$(check) Copiado: ${title}`, 4000);
}

// ------------------------------------------------------------------ export command

let extensionPath = '';

function resolveOut(ws, projectDir) {
  const cfg = vscode.workspace.getConfiguration('webdev');
  const out = cfg.get('outputDir');
  if (out) return path.isAbsolute(out) ? out : path.join(ws ? ws.uri.fsPath : projectDir, out);
  return ws ? path.join(ws.uri.fsPath, 'out', path.basename(projectDir)) : path.join(defaultOutputRoot(), path.basename(projectDir));
}

function defaultOutputRoot() {
  const r = vscode.workspace.getConfiguration('webdev').get('outputRoot');
  return r || path.join(require('os').homedir(), 'Documents', 'WEBDEV-wl');
}

function exporterRoot() {
  // the wdsrc package ships inside the extension; a setting can point to a development copy
  return vscode.workspace.getConfiguration('webdev').get('exporterRoot') || extensionPath;
}

function exportSettings() {
  const cfg = vscode.workspace.getConfiguration('webdev');
  const ws = (vscode.workspace.workspaceFolders || [])[0];
  const projectDir = cfg.get('projectDir');
  if (!projectDir) return null;
  return { projectDir, outDir: resolveOut(ws, projectDir), root: exporterRoot(), py: cfg.get('python') || 'python' };
}

let watchProc = null;
let output = null;

function log(text) {
  output = output || vscode.window.createOutputChannel('WEBDEV');
  output.append(text);
}

function startWatch() {
  const s = exportSettings();
  if (!s || watchProc) return false;
  log(`Sincronizando ${s.projectDir} -> ${s.outDir}\n`);
  watchProc = cp.spawn(s.py, ['-u', '-m', 'wdsrc.export', s.projectDir, s.outDir, '--watch'], { cwd: s.root });
  watchProc.stdout.on('data', d => log(d.toString()));
  watchProc.stderr.on('data', d => log(d.toString()));
  watchProc.on('error', e => { log(`erro: ${e.message}\n`); vscode.window.showErrorMessage(`WEBDEV: não foi possível rodar o Python (${e.message}). Ajuste webdev.python.`); });
  watchProc.on('exit', code => { log(`sincronização encerrada (${code})\n`); watchProc = null; updateStatus(); });
  updateStatus();
  return true;
}

function stopWatch() {
  if (watchProc) { watchProc.kill(); watchProc = null; }
  updateStatus();
}

let statusItem = null;
function updateStatus() {
  if (!statusItem) return;
  if (!exportSettings()) { statusItem.hide(); return; }
  statusItem.text = watchProc ? '$(sync~spin) WEBDEV' : '$(sync-ignored) WEBDEV';
  statusItem.tooltip = watchProc ? 'Sincronização automática ligada (clique para desligar)' : 'Sincronização automática desligada (clique para ligar)';
  statusItem.show();
}

function exportOnce(projectDir, outDir) {
  const cfg = vscode.workspace.getConfiguration('webdev');
  const py = cfg.get('python') || 'python';
  return vscode.window.withProgress({ location: vscode.ProgressLocation.Notification,
    title: `Exportando ${path.basename(projectDir)} (a primeira vez leva ~1 min)…` }, () =>
    new Promise(resolve => {
      const proc = cp.spawn(py, ['-u', '-m', 'wdsrc.export', projectDir, outDir], { cwd: exporterRoot() });
      let last = '', err = '';
      proc.stdout.on('data', d => { last = d.toString(); log(last); });
      proc.stderr.on('data', d => { err += d.toString(); log(d.toString()); });
      proc.on('error', e => { vscode.window.showErrorMessage(`WEBDEV: não foi possível rodar o Python (${e.message}).`); resolve(false); });
      proc.on('close', code => {
        if (code) { vscode.window.showErrorMessage(`Falha ao exportar: ${err.split('\n').slice(-3).join(' ')}`); resolve(false); }
        else { vscode.window.showInformationMessage(last.trim().split('\n')[0] || 'Exportado'); resolve(true); }
      });
    }));
}

/** Pick a .wwp, export it to its own folder and open that folder as the workspace. */
async function openProject() {
  const pick = await vscode.window.showOpenDialog({
    canSelectFiles: true, canSelectFolders: false, canSelectMany: false,
    filters: { 'Projeto WEBDEV/WINDEV': ['wwp', 'wdp'] }, openLabel: 'Abrir projeto'
  });
  if (!pick) return;
  const projectDir = path.dirname(pick[0].fsPath);
  const name = path.basename(pick[0].fsPath).replace(/\.(wwp|wdp)$/i, '');
  const outDir = path.join(defaultOutputRoot(), name);
  fs.mkdirSync(path.join(outDir, '.vscode'), { recursive: true });
  const settingsPath = path.join(outDir, '.vscode', 'settings.json');
  let settings = {};
  try { settings = JSON.parse(fs.readFileSync(settingsPath, 'utf8')); } catch (e) { /* new */ }
  Object.assign(settings, {
    'webdev.projectDir': projectDir, 'webdev.outputDir': '.', 'webdev.autoWatch': true,
    // .wl files may be edited (changes are copied to the IDE); the pristine export must not
    'files.readonlyInclude': { '.wdsrc/**': true },
    'files.exclude': { '.wdsrc': true },
    'search.exclude': { 'manifest.json': true, '.wdsrc': true },
  });
  fs.writeFileSync(settingsPath, JSON.stringify(settings, null, 2));
  if (!await exportOnce(projectDir, outDir)) return;
  await vscode.commands.executeCommand('vscode.openFolder', vscode.Uri.file(outDir), { forceNewWindow: false });
}

async function runExport(provider) {
  const s = exportSettings();
  if (!s) return openProject();
  await exportOnce(s.projectDir, s.outDir);
  reload(provider);
}

function reload(provider) {
  manifests = findManifests();
  buildIndex();
  provider.refresh();
}

// ------------------------------------------------------------------ activate

function activate(context) {
  extensionPath = context.extensionPath;
  const provider = new Provider();
  reload(provider);
  const sel = { language: 'wlanguage' };
  context.subscriptions.push(
    vscode.window.registerTreeDataProvider('webdevExplorer', provider),
    vscode.commands.registerCommand('webdev.open', openAt),
    vscode.commands.registerCommand('webdev.refresh', () => reload(provider)),
    vscode.commands.registerCommand('webdev.export', () => runExport(provider)),
    vscode.commands.registerCommand('webdev.openProject', openProject),
    vscode.commands.registerCommand('webdev.copyBlock', copyBlock),
    vscode.commands.registerCommand('webdev.copyLines', copyLines),
    vscode.commands.registerCommand('webdev.applyChanges', applyChanges),
    vscode.commands.registerCommand('webdev.showDiff', (uri, line) => {
      const ed = vscode.window.activeTextEditor;
      return showDiff(uri || (ed && ed.document.uri), line || 0);
    }),
    vscode.commands.registerCommand('webdev.filter', async () => {
      const v = await vscode.window.showInputBox({ prompt: 'Filtrar por nome de página, controle ou evento (vazio = limpar)', value: filterText });
      if (v === undefined) return;
      filterText = v.trim().toLowerCase();
      provider.refresh();
    }),
    vscode.languages.registerDocumentSymbolProvider(sel, symbolProvider),
    vscode.languages.registerWorkspaceSymbolProvider(workspaceSymbolProvider),
    vscode.languages.registerDefinitionProvider(sel, definitionProvider),
    vscode.languages.registerCodeLensProvider(sel, codeLensProvider),
    vscode.commands.registerCommand('webdev.watch', async () => {
      if (watchProc) { stopWatch(); return; }
      if (!exportSettings()) { await runExport(provider); }
      if (!exportSettings()) return;
      startWatch();
    }),
    { dispose: stopWatch },
  );
  statusItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 50);
  statusItem.command = 'webdev.watch';
  context.subscriptions.push(statusItem);
  if (vscode.workspace.getConfiguration('webdev').get('autoWatch') && exportSettings()) startWatch();
  updateStatus();
  const refreshChanges = () => { decorate(vscode.window.activeTextEditor); lensEmitter.fire(); };
  let timer = null;
  const watcher = vscode.workspace.createFileSystemWatcher('**/manifest.json');
  const onManifest = () => { reload(provider); pristineCache.clear(); refreshChanges(); };
  watcher.onDidChange(onManifest); watcher.onDidCreate(onManifest);
  context.subscriptions.push(
    watcher,
    vscode.window.onDidChangeActiveTextEditor(decorate),
    vscode.workspace.onDidChangeTextDocument(e => {
      if (e.document.languageId !== 'wlanguage') return;
      clearTimeout(timer);
      timer = setTimeout(refreshChanges, 300);
    }),
  );
  decorate(vscode.window.activeTextEditor);
}

function deactivate() {}

module.exports = { activate, deactivate };
