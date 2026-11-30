"""Sanity checks of an export against the project sources.

usage: python tools/check_export.py <project_dir> <export_dir>
  * every distinct non-trivial code body of the current version of each source appears in its .wl
  * counts template labels that could not be resolved
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import export, pcs  # noqa: E402

project, out = sys.argv[1], sys.argv[2]
m = json.load(open(os.path.join(out, 'manifest.json'), encoding='utf-8'))
missing, unresolved = [], collections.Counter()
for el in m['elements']:
    text = export._read(os.path.join(out, el['file']))
    _, blocks = export.split_regions(text)
    bodies = {'\n'.join(b[1:-1]) for _, b in blocks}
    for k, _ in blocks:
        if '[template]' in k[0]:
            unresolved[el['file']] += 1
    _, roots = pcs.load(os.path.join(project, el['source']))
    for e in pcs.walk(roots):
        for s in e.slots:
            if export.is_trivial(s, e.kind):
                continue
            if s.code not in bodies:
                missing.append((el['file'], e.path, hex(s.event)))
print('blocos de código ausentes:', len(missing))
for x in missing[:15]:
    print('  ', x)
print('templates sem nome:', sum(unresolved.values()), 'em', len(unresolved), 'arquivos', list(unresolved)[:5])
