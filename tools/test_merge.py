"""Merge scenario: local edit in one region + IDE change in another region."""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import export  # noqa: E402

out = tempfile.mkdtemp()
try:
    entry = export.export_file(os.path.join('samples', 'ICRM4', 'Comparavel.wdc'), out)
    wl = os.path.join(out, entry['file'])
    original = export._read(wl)
    assert original == export._read(os.path.join(out, export.PRISTINE_DIR, entry['file']))

    # 1) local (AI) edit inside the "comparar" region
    local = original.replace('if this = $comparavel return true', 'if this = $comparavel THEN RETURN True // IA')
    assert local != original
    open(wl, 'w', encoding='utf-8', newline='\n').write(local)

    # 2) the IDE changed another region (class declaration) -> new export text
    ide = original.replace('Comparavel is Class, abstract', 'Comparavel is Class, abstract // mudou na IDE')
    conflicts = export.write_merged(out, entry['file'], ide)
    merged = export._read(wl)
    assert 'mudou na IDE' in merged, 'IDE change in untouched region must be applied'
    assert '// IA' in merged, 'local edit must be preserved'
    assert not conflicts
    assert export._read(os.path.join(out, export.PRISTINE_DIR, entry['file'])) == ide

    # 3) user pastes the AI change into the IDE -> export now equals the local file
    ide2 = ide.replace('if this = $comparavel return true', 'if this = $comparavel THEN RETURN True // IA')
    export.write_merged(out, entry['file'], ide2)
    assert export._read(wl) == ide2 == export._read(os.path.join(out, export.PRISTINE_DIR, entry['file']))

    # 4) conflict: same region changed on both sides -> local kept, conflict reported
    open(wl, 'w', encoding='utf-8', newline='\n').write(ide2.replace('return true', 'return false // local'))
    ide3 = ide2.replace('return true', 'return true // IDE')
    conflicts = export.write_merged(out, entry['file'], ide3)
    assert conflicts and '// local' in export._read(wl)
    print('merge OK')
finally:
    shutil.rmtree(out)
