"""Simulate the extension: export a project copy, edit a .wl region, build the request, run wdsrc.apply.

usage: python tools/test_apply_cli.py <copied_project_dir>
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from wdsrc import export, pcs  # noqa: E402

proj = tempfile.mkdtemp(prefix='wdsrc-proj-')
out = tempfile.mkdtemp(prefix='wdsrc-out-')
try:
    for f in os.listdir(sys.argv[1]):
        if os.path.isfile(os.path.join(sys.argv[1], f)):
            shutil.copy(os.path.join(sys.argv[1], f), proj)
    export.export_project(proj, out, quiet=True)
    m = json.load(open(os.path.join(out, 'manifest.json'), encoding='utf-8'))
    el = next(e for e in m['elements'] if e['source'] == 'PAGE_WEB_Login.wwh')
    wl = os.path.join(out, el['file'])
    text = export._read(wl)
    head, blocks = export.split_regions(text)
    # edit the BTN_Login server click: replace one line and add one
    i = next(k for k, (key, b) in enumerate(blocks) if 'BTN_Login' in key[0] and 'ev=0x10 ' in key[0])
    key, b = blocks[i]
    body = b[1:-1]
    new_body = body[:2] + ['// alterado via VSCode', body[2] + ' // fim'] + body[3:]
    r = el['regions'][i]
    req = {'source': os.path.join(proj, el['source']), 'author': 'DOUGLAS',
           'edits': [{'elemId': r['elemId'], 'event': r['event'], 'lang': r['lang'],
                      'occurrence': r['slotOcc'], 'lines': new_body}]}
    res = subprocess.run([sys.executable, '-m', 'wdsrc.apply'], input=json.dumps(req).encode('utf-8'),
                         capture_output=True, cwd=ROOT)
    result = json.loads(res.stdout.decode('utf-8'))
    print(result)
    assert result['ok'], result
    # re-export: the region now equals the edited body
    export.export_project(proj, out, quiet=True)
    _, blocks2 = export.split_regions(export._read(os.path.join(out, export.PRISTINE_DIR, el['file'])))
    got = dict(blocks2)[key][1:-1]
    assert got == new_body, 'reexported region differs from the edit'
    print('OK: região reexportada igual à editada;', len(new_body), 'linhas')
finally:
    shutil.rmtree(proj)
    shutil.rmtree(out)
