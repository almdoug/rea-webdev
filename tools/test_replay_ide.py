"""Replay an edit the IDE made (between two stored versions) with our writer and compare.

usage: python tools/test_replay_ide.py <file> <element_name>
Takes version k and k+1 of the element, applies k+1's lines for <element_name> onto version k
with the same author/time/version as written by the IDE, and diffs the result against k+1.
"""
import difflib
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import pcs, write  # noqa: E402

path, name = sys.argv[1], sys.argv[2]
vers = pcs.load_versions(path)
A = [b for _, b in vers[-2][0] if pcs.parse_code_section(b)][-1]
B = [b for _, b in vers[-1][0] if pcs.parse_code_section(b)][-1]
ea = [e for e in pcs.walk(pcs.parse_code_section(A)) if e.name == name][0]
eb = [e for e in pcs.walk(pcs.parse_code_section(B)) if e.name == name][0]
edits = []
author, ts, version = None, None, None
for sa, sb in zip(ea.slots, eb.slots):
    if [l.text for l in sa.lines] != [l.text for l in sb.lines]:
        # author/time/version of the first new line in B
        lay = write._slot_layout(B, sb.offset)
        old = {l.text for l in sa.lines}
        for (line, ver) in lay['lines']:
            if line.text not in old:
                author, ts, version = line.author, line.time, ver
                break
        edits.append({'elemId': ea.elem_id, 'event': sa.event, 'lang': sa.lang, 'lines': [l.text for l in sb.lines]})
print('edits:', len(edits), 'author', author, 'ts', ts, 'version', version)
ours, report = write.apply_edits_to_section(A, edits, author, version, now=ts)
print(report)
print('tamanho IDE', len(B), 'nosso', len(ours))
sm = difflib.SequenceMatcher(a=ours, b=B, autojunk=False)
diffs = [op for op in sm.get_opcodes() if op[0] != 'equal']
print('trechos diferentes:', len(diffs))
for tag, i1, i2, j1, j2 in diffs[:40]:
    print(f'  {tag:7} nosso[{i1:#x}:{i2:#x}] {ours[i1:i2][:24].hex(" ")} | IDE[{j1:#x}:{j2:#x}] {B[j1:j2][:24].hex(" ")}'
          f'   ctx: {B[max(0, j1 - 20):j1].hex(" ")}')
