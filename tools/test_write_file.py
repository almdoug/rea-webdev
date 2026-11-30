"""End-to-end write tests on a COPY of a project (never on the original).

usage: python tools/test_write_file.py <copied_project_dir>
"""
import hashlib
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import pcs, write  # noqa: E402

src_dir = sys.argv[1]
work = tempfile.mkdtemp(prefix='wdsrc-write-')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def slot_lines(path, name, event):
    _, roots = pcs.load(path)
    for e in pcs.walk(roots):
        if e.name == name or (not name and e.parent is None):
            for s in e.slots:
                if s.event == event and not s.empty:
                    return e, s
    raise SystemExit(f'slot {name} {event:#x} não encontrado em {path}')


try:
    for fname, elem, event in [('Controlador_Usuario.wdc', None, None), ('PAGE_WEB_Login.wwh', 'BTN_Login', 0x10)]:
        p = os.path.join(work, fname)
        shutil.copy(os.path.join(src_dir, fname), p)
        before = sha(p)
        if elem is None:  # first non-empty procedure of the class
            _, roots = pcs.load(p)
            e, s = next((e, s) for e in pcs.walk(roots) for s in e.slots if e.kind in (0x0c, 0x0e) and not s.empty)
        else:
            e, s = slot_lines(p, elem, event)
        lines = [l.text for l in s.lines]
        print(f'== {fname}: {e.name} ev={s.event:#x} ({len(lines)} linhas)')

        # 1) no-op: identical lines -> file untouched
        r = write.apply_edits(p, [{'elemId': e.elem_id, 'event': s.event, 'lang': s.lang, 'lines': lines}],
                              'DOUGLAS', require_writable=False)
        assert not r['changed'] and sha(p) == before, 'no-op changed the file'
        print('   no-op: arquivo intacto')

        # 2) insert a comment after the first line and change nothing else
        new = lines[:1] + ['// teste de gravação pelo VSCode (DOUGLAS)'] + lines[1:]
        r = write.apply_edits(p, [{'elemId': e.elem_id, 'event': s.event, 'lang': s.lang, 'lines': new}],
                              'DOUGLAS', require_writable=False)
        print('   gravado:', r['report'], 'versão', r['version'])
        e2, s2 = next((x, y) for x in pcs.walk(pcs.load(p)[1]) if x.elem_id == e.elem_id
                      for y in x.slots if y.event == s.event and y.lang == s.lang and not y.empty)
        assert [l.text for l in s2.lines] == new, 'text mismatch after reload'
        assert s2.lines[1].author == 'DOUGLAS', 'new line author'
        assert [l.author for i, l in enumerate(s2.lines) if i != 1] == [l.author for l in s.lines], 'old authors changed'
        print('   relido: texto ok, linha nova com autor DOUGLAS, autores antigos preservados')

        # 3) every other slot of the file is byte-for-byte the same text as before
        def all_texts(path):
            return [(x.elem_id, y.event, y.lang, tuple(l.text for l in y.lines), tuple(l.author for l in y.lines))
                    for x in pcs.walk(pcs.load(path)[1]) for y in x.slots]
        orig = all_texts(os.path.join(src_dir, fname))
        now = all_texts(p)
        diffs = [i for i, (a, b) in enumerate(zip(orig, now)) if a != b]
        assert len(orig) == len(now) and len(diffs) == 1, f'unexpected changes in {len(diffs)} slots'
        print('   demais slots inalterados:', len(orig) - 1)

        # 4) revert: removing the line again restores the original text
        write.apply_edits(p, [{'elemId': e.elem_id, 'event': s.event, 'lang': s.lang, 'lines': lines}],
                          'DOUGLAS', require_writable=False)
        assert all_texts(p) == orig, 'revert did not restore the text'
        print('   reverter: texto original restaurado')
    print('OK')
finally:
    shutil.rmtree(work)
