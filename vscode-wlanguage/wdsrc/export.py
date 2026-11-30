"""Export WEBDEV/WINDEV 26 sources to readable .wl files + manifest.json (read-only).

usage: python -m wdsrc.export <project_dir> <out_dir>
"""
import json
import os
import re
import sys
import time

from . import pcs
from .events import event_name, kind_name

FOLDERS = {
    '.wwh': 'Pages', '.wwt': 'Templates', '.wdc': 'Classes', '.wwn': 'BrowserProcedures',
    '.wdg': 'Procedures', '.wws': 'Styles', '.wdw': 'Windows', '.wde': 'Reports',
}
TEMPLATE_STUB = ('//Runs the process defined in the template', '//Run the process defined in the template')


TOKEN_EVENTS = {0x114, 0x115, 0x116}


def _meaningful(slot):
    """Code lines that are not blank, comments or a bare RETURN True/Vrai."""
    out = []
    for l in slot.lines:
        t = l.text.strip()
        if not t or t.startswith('//') or t.upper() in ('RETURN TRUE', 'RENVOYER VRAI'):
            continue
        out.append(t)
    return out


def is_trivial(slot, kind=None):
    text = slot.code.strip()
    if not text:
        return True
    body = _meaningful(slot)
    # IDE skeletons: token callbacks and empty constructor/destructor (header line only)
    if (slot.event in TOKEN_EVENTS or kind in (0x1b, 0x1c)) and len(body) <= 1 and \
            (not body or body[0].upper().startswith('PROCEDURE')):
        return True
    # template inheritance stubs carry no own code
    return any(text.startswith(s) for s in TEMPLATE_STUB) and len([l for l in slot.lines if l.text.strip()]) <= 2


def element_label(e):
    if e.parent is None and not e.name:
        return None
    return e.name


def referenced_templates(sections):
    """Template names referenced by full .wwt paths inside the element (inheritance order)."""
    names = []
    for _, buf in sections:
        low = buf.lower()
        i = low.find(b'.wwt\x00')
        while i >= 0:
            start = max(buf.rfind(b'\\', 0, i), buf.rfind(b'\x00', 0, i)) + 1
            n = pcs.decode_text(buf[start:i])
            if n and n not in names:
                names.append(n)
            i = low.find(b'.wwt\x00', i + 5)
    return names


_template_cache = {}  # .wwt path -> (stamp, signature)


def template_signatures(project_dir):
    """name -> {'names': element names, 'code': set of non-empty slot codes} for every .wwt."""
    sigs = {}
    for name in os.listdir(project_dir):
        if os.path.splitext(name)[1].lower() != '.wwt':
            continue
        path = os.path.join(project_dir, name)
        try:
            stamp = _stamp(path)
            cached = _template_cache.get(path)
            if not cached or cached[0] != stamp:
                _, roots = pcs.load(path)
                sig = {'names': {e.name for e in pcs.walk(roots) if e.name},
                       'code': {s.code.strip() for e in pcs.walk(roots) for s in e.slots if not s.empty}}
                cached = _template_cache[path] = (stamp, sig)
            sigs[os.path.splitext(name)[0]] = cached[1]
        except Exception:
            continue
    return sigs


def guess_template(sub, sigs):
    """Template whose element names / code best match a nameless (template) record."""
    names = {e.name for e in pcs.walk(sub.children) if e.name}
    codes = {s.code.strip() for e in pcs.walk([sub]) for s in e.slots if not s.empty}
    best, score = None, 0
    for tname, sig in sigs.items():
        sc = 2 * len(names & sig['names']) + len(codes & sig['code'])
        if sc > score:
            best, score = tname, sc
    return best


def _in_template(e):
    while e is not None:
        if e.template:
            return True
        e = e.parent
    return False


def export_file(path, out_root, templates=None):
    sections, roots = pcs.load(path)
    referenced = referenced_templates(sections)
    # page-level template records follow the order of the template references; when the page does
    # not list them, match by content. A nameless record inside a control holds the code that
    # control inherited from its template.
    page_level = [e for e in pcs.walk(roots) if not e.name and e.parent is not None and e.parent.parent is None]
    use_refs = len(referenced) >= len(page_level)
    for k, e in enumerate(page_level):
        e.template = (referenced[k] if use_refs else guess_template(e, templates or {})) or 'template'
    for e in pcs.walk(roots):
        if not e.name and e.parent is not None and not e.template:
            e.template = 'herdado do template'
    # the page keeps its own copy of inherited code; an identical template copy is just noise
    def owner_name(e):  # a nameless inherited record belongs to its control
        return e.name or (e.parent.name if e.parent is not None else '')

    own = {(e.name, s.event, s.lang, s.code) for e in pcs.walk(roots) if not _in_template(e) for s in e.slots}
    base, ext = os.path.splitext(os.path.basename(path))
    folder = FOLDERS.get(ext.lower(), 'Other')
    rel = os.path.join(folder, base + '.wl')
    out_lines = [f'// {base}{ext}  —  exportado de {os.path.basename(path)}', '']
    regions = []
    for e in pcs.walk(roots):
        names = [n for n in e.path.split('.') if n]
        owner = ' ▸ '.join(names) if names else base
        templated = _in_template(e)
        seen_slots = {}
        for s in e.slots:
            slot_occ = seen_slots.get((s.event, s.lang), 0)
            seen_slots[(s.event, s.lang)] = slot_occ + 1
            if is_trivial(s, e.kind):
                continue
            if templated and owner_name(e) and (owner_name(e), s.event, s.lang, s.code) in own:
                continue
            title = f'{owner} ▸ {event_name(s.event, s.lang)}'
            if s.code_lang == 3:
                title += ' (JavaScript)'
            start = len(out_lines) + 1
            out_lines.append(f'//#region {title}  [{kind_name(e.kind)} ev={s.event:#x} lang={s.lang:#x}]')
            out_lines.extend(l.text for l in s.lines)
            out_lines.append('//#endregion')
            out_lines.append('')
            regions.append({
                'title': title,
                'elemId': f'{e.elem_id:016x}',
                'slotOcc': slot_occ,
                'element': e.path or base,
                'kind': kind_name(e.kind),
                'event': s.event,
                'lang': s.lang,
                'codeLang': 'javascript' if s.code_lang == 3 else 'wlanguage',
                'eventName': event_name(s.event, s.lang),
                'line': start,
                'codeLine': start + 1,
                'lineCount': len(s.lines),
                'authors': sorted({l.author for l in s.lines if l.author}),
                'lastModified': max((l.time for l in s.lines), default=0),
            })
    if not regions:
        return None
    conflicts = write_merged(out_root, rel, '\n'.join(out_lines))
    entry = {'source': os.path.basename(path), 'file': rel.replace('\\', '/'), 'type': folder, 'regions': regions}
    if conflicts:
        entry['conflicts'] = conflicts
    return entry


# ------------------------------------------------------------------ pristine copies + merge
#
# The .wl files may be edited (by the user or an AI) to prepare changes that are then pasted
# into the IDE. The exact export is kept in .wdsrc/pristine/; on re-export, regions that were not
# edited locally are refreshed and edited regions are preserved until the IDE catches up.

PRISTINE_DIR = os.path.join('.wdsrc', 'pristine')


def _read(path):
    try:
        with open(path, encoding='utf-8', newline='') as f:
            return f.read().replace('\r\n', '\n')
    except OSError:
        return None


def split_regions(text):
    """-> (header_lines, [(key, block_lines)], trailing_blocks) ; key = (header line, occurrence)."""
    lines = text.split('\n')
    head, blocks, seen = [], [], {}
    i = 0
    while i < len(lines) and not lines[i].lstrip().startswith('//#region'):
        head.append(lines[i])
        i += 1
    while i < len(lines):
        if lines[i].lstrip().startswith('//#region'):
            hdr = lines[i].strip()
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith('//#endregion'):
                j += 1
            n = seen.get(hdr, 0)
            seen[hdr] = n + 1
            blocks.append(((hdr, n), lines[i:j + 1]))
            i = j + 1
        else:
            i += 1  # blank separators are re-created when joining
    return head, blocks


def join_regions(head, blocks):
    out = list(head)
    for _, b in blocks:
        out.extend(b)
        out.append('')
    return '\n'.join(out)


def write_merged(out_root, rel, new_text):
    """Write the export and its pristine copy, keeping locally edited regions. Returns conflicts."""
    dst = os.path.join(out_root, rel)
    pst = os.path.join(out_root, PRISTINE_DIR, rel)
    current, old = _read(dst), _read(pst)
    conflicts = []
    if current is None or old is None or current == old:
        final = new_text
    else:
        _, cur_blocks = split_regions(current)
        _, old_blocks = split_regions(old)
        new_head, new_blocks = split_regions(new_text)
        cur, prev = dict(cur_blocks), dict(old_blocks)
        merged = []
        for key, block in new_blocks:
            if key in cur and cur[key] != prev.get(key):
                if prev.get(key) != block and cur[key] != block:
                    conflicts.append(key[0])  # changed in the IDE and locally: keep the local edit
                merged.append((key, cur[key]))
            else:
                merged.append((key, block))
        final = join_regions(new_head, merged)
    for path, text in ((pst, new_text), (dst, final)):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if _read(path) != text:
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
    return conflicts


EXPORT_VERSION = 7  # bump when the output format changes (invalidates the incremental cache)


class ExportLock:
    """Exclusive lock on <out>/.wdsrc/lock so two exporters never write the same folder.

    The OS releases it if the process dies, so there are no stale locks.
    """

    def __init__(self, out_root):
        self.path = os.path.join(out_root, '.wdsrc', 'lock')
        self.f = None

    def acquire(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.f = open(self.path, 'a+')
        try:
            if os.name == 'nt':
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            self.f.close()
            self.f = None
            return False

    def release(self):
        if self.f:
            try:
                if os.name == 'nt':
                    import msvcrt
                    self.f.seek(0)
                    msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
            self.f.close()
            self.f = None


def _stamp(path):
    st = os.stat(path)
    return [st.st_mtime_ns, st.st_size]


def export_project(project_dir, out_root, quiet=False):
    """Export every source of the project; files unchanged since the last run are reused.

    Returns False (and does nothing) when another exporter is writing the same folder.
    """
    lock = ExportLock(out_root)
    if not lock.acquire():
        if not quiet:
            print('Outra exportação está em andamento nesta pasta; ignorando.', flush=True)
        return False
    try:
        _export_unlocked(project_dir, out_root, quiet)
        return True
    finally:
        lock.release()


def _export_unlocked(project_dir, out_root, quiet):
    t0 = time.time()
    manifest_path = os.path.join(out_root, 'manifest.json')
    previous = {}
    try:
        with open(manifest_path, encoding='utf-8') as f:
            old = json.load(f)
        if old.get('version') == EXPORT_VERSION:
            previous = {e['source']: e for e in old['elements']}
            previous.update({e['source']: e for e in old.get('skipped', [])})
    except (OSError, ValueError):
        pass

    entries, skipped, errors = [], [], []
    changed = 0
    templates = None
    for name in sorted(os.listdir(project_dir)):
        ext = os.path.splitext(name)[1].lower()
        if ext not in FOLDERS:
            continue
        path = os.path.join(project_dir, name)
        try:
            stamp = _stamp(path)
        except OSError:
            continue
        prev = previous.get(name)
        if prev and prev.get('stamp') == stamp and (not prev.get('file') or
                                                     os.path.exists(os.path.join(out_root, prev['file']))):
            (entries if prev.get('file') else skipped).append(prev)
            continue
        changed += 1
        if templates is None and ext != '.wdc':
            templates = template_signatures(project_dir)  # only needed for pages/templates
        try:
            entry = export_file(path, out_root, templates)
            if entry:
                entry['stamp'] = stamp
                entries.append(entry)
            else:
                skipped.append({'source': name, 'stamp': stamp})
        except Exception as exc:  # keep going; report at the end
            errors.append({'source': name, 'error': repr(exc)})

    # drop outputs whose source disappeared
    current = {e['source'] for e in entries}
    for name, prev in previous.items():
        if name not in current and prev.get('file'):
            for p in (os.path.join(out_root, prev['file']), os.path.join(out_root, PRISTINE_DIR, prev['file'])):
                try:
                    os.remove(p)
                except OSError:
                    pass

    listed = current | {s['source'] for s in skipped} | {e['source'] for e in errors}
    if changed or errors or not os.path.exists(manifest_path) or listed != set(previous):
        manifest = {
            'version': EXPORT_VERSION,
            'project': os.path.basename(os.path.normpath(project_dir)),
            'projectDir': os.path.abspath(project_dir),
            'generatedAt': int(time.time()),
            'elements': entries,
            'skipped': skipped,
            'errors': errors,
        }
        os.makedirs(out_root, exist_ok=True)
        tmp = manifest_path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False, indent=1)
        os.replace(tmp, manifest_path)
        write_agents_md(out_root, manifest)
    if changed or not quiet:
        n_regions = sum(len(e['regions']) for e in entries)
        print(f'{len(entries)} elementos ({changed} reprocessados), {n_regions} blocos de código, '
              f'{len(errors)} erros em {time.time() - t0:.1f}s', flush=True)
        for err in errors[:20]:
            print('  ERRO', err['source'], err['error'], flush=True)
        for e in entries:
            for c in e.get('conflicts', []):
                print(f'  CONFLITO {e["file"]}: "{c}" mudou na IDE e também localmente; mantida a versão local',
                      flush=True)


AGENTS_MD = """# Projeto WEBDEV {project} — código exportado

Estes arquivos `.wl` são gerados a partir dos fontes binários do WEBDEV 26 em `{project_dir}`
pelo exportador `wdsrc`. Editar um `.wl` **não altera o projeto**: a extensão do VSCode compara o
arquivo com a exportação original e o usuário copia apenas as linhas alteradas para o evento
correspondente na IDE do WEBDEV (a IDE registra o autor de cada linha, por isso alterações mínimas
importam).

## Regras para editar
- Altere somente o conteúdo **dentro** de regiões existentes; nunca mude, remova ou crie as linhas
  `//#region ...` / `//#endregion` (elas identificam o controle e o evento na IDE).
- Faça a menor alteração possível: não reformate, não reindente nem reescreva linhas que não
  precisam mudar. Preserve tabs e o estilo existente.
- Para código em um evento que ainda não tem região, escreva-o na resposta indicando
  `Página ▸ controle ▸ evento` em vez de criar uma região nova.
- Não edite nada em `.wdsrc/` (cópia original usada para comparação).

## Organização
- `Pages/` páginas (`.wwh`), `Templates/` (`.wwt`), `Classes/` (`.wdc`), `Procedures/` (`.wdg`),
  `BrowserProcedures/` (`.wwn`).
- Cada bloco de código é uma região:
  `//#region <controle ▸ ... ▸ evento>  [<tipo> ev=<id> lang=<id>]` ... `//#endregion`.
- O caminho do controle segue a hierarquia da página (célula ▸ popup ▸ controle).
- `[PAGETPL_X] ▸ ...` = código herdado do template X.
- Eventos "(navegador)" rodam no browser (WLanguage traduzido para JS, ou JavaScript puro quando o
  título termina em "(JavaScript)"); "(servidor)" roda no servidor. Funções de servidor (HReadSeek,
  FileToPage, classes de negócio...) não podem ser usadas em código de navegador e vice-versa;
  a ponte é `AJAXExecute` / procedures `server_*`.
- `manifest.json` lista elementos, regiões (linha inicial, autores, data da última alteração).

## Linguagem
WLanguage (PC SOFT). Comentários `//`, strings `"..."`, blocos `IF ... END`, `FOR EACH ... END`,
propriedades de controle com `..` (ex.: `EDT_Nome..Visible`), membros de classe com `.` ou `::`.
"""


def write_agents_md(out_root, manifest):
    text = AGENTS_MD.format(project=manifest['project'], project_dir=manifest['projectDir'])
    for name in ('AGENTS.md', 'CLAUDE.md'):
        with open(os.path.join(out_root, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='Exporta fontes WEBDEV 26 para .wl (somente leitura).')
    ap.add_argument('project_dir')
    ap.add_argument('out_dir')
    ap.add_argument('--watch', action='store_true', help='reexporta automaticamente quando os fontes mudarem')
    ap.add_argument('--interval', type=float, default=3.0)
    a = ap.parse_args(argv)
    export_project(a.project_dir, a.out_dir)
    if a.watch:
        print(f'Observando {a.project_dir} (Ctrl+C para sair)...', flush=True)
        try:
            while True:
                time.sleep(a.interval)
                export_project(a.project_dir, a.out_dir, quiet=True)
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main(sys.argv[1:])
