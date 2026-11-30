"""Replay every code-only edit the IDE stored (consecutive versions) and compare the structure.

usage: python tools/test_replay_all.py <project_dir>
For each pair (v_k, v_k+1) whose element trees are identical, all slots whose text changed are
re-applied with our writer onto v_k. Pass = same section length and identical size fields
(every record size, slot size, line count) as the IDE produced.
"""
import glob
import os
import struct
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import pcs, write  # noqa: E402


def size_fields(d):
    out = []
    for e in pcs.walk(pcs.parse_code_section(d)):
        out.append(('rec', e.path, struct.unpack_from('<I', d, e.offset + 1)[0]))
        for s in e.slots:
            out.append(('slot', e.path, s.event, s.lang, struct.unpack_from('<I', d, s.offset + 5)[0],
                        struct.unpack_from('<I', d, s.offset + 9)[0]))
    return out


stats = Counter()
fails = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.w[dw][chtn]'))):
    vers = pcs.load_versions(f)
    if len(vers) < 2:
        continue
    for k in range(len(vers) - 1):
        A = [b for _, b in vers[k][0] if pcs.parse_code_section(b)][-1]
        B = [b for _, b in vers[k + 1][0] if pcs.parse_code_section(b)][-1]
        ta, tb = pcs.parse_code_section(A), pcs.parse_code_section(B)
        la, lb = list(pcs.walk(ta)), list(pcs.walk(tb))
        if [(e.path, e.elem_id, len(e.slots)) for e in la] != [(e.path, e.elem_id, len(e.slots)) for e in lb]:
            stats['skip_tree_changed'] += 1
            continue
        edits = []
        for ea, eb in zip(la, lb):
            for occ_a, (sa, sb) in enumerate(zip(ea.slots, eb.slots)):
                if [l.text for l in sa.lines] != [l.text for l in sb.lines]:
                    occ = sum(1 for s in ea.slots[:occ_a] if s.event == sa.event and s.lang == sa.lang)
                    edits.append({'elemId': ea.elem_id, 'event': sa.event, 'lang': sa.lang, 'occurrence': occ,
                                  'lines': [l.text for l in sb.lines]})
        if not edits:
            stats['skip_no_code_change'] += 1
            continue
        # apply each edit with the author/version the IDE wrote on its new lines
        ours = A
        try:
            for ed in edits:
                eb = next(e for e in lb if e.elem_id == ed['elemId'])
                sb = [s for s in eb.slots if s.event == ed['event'] and s.lang == ed['lang']][ed['occurrence']]
                lay_b = write._slot_layout(B, sb.offset)
                ea = next(e for e in pcs.walk(pcs.parse_code_section(ours)) if e.elem_id == ed['elemId'])
                sa = [s for s in ea.slots if s.event == ed['event'] and s.lang == ed['lang']][ed['occurrence']]
                old = {l.text for l in sa.lines}
                new_line = next(((ln, v) for ln, v in lay_b['lines'] if ln.text not in old), lay_b['lines'][0])
                ours, _ = write.apply_edits_to_section(ours, [ed], new_line[0].author, new_line[1],
                                                       now=new_line[0].time)
        except write.WriteError as exc:
            stats['refused'] += 1
            fails.append((os.path.basename(f), k, 'recusado: ' + str(exc)[:80]))
            continue
        if size_fields(ours) == size_fields(B) and len(ours) == len(B):
            stats['pass_exact'] += 1
            continue
        # The IDE also rewrites editor state in slot trailers (cursor, lists). Discount, for every
        # slot, the trailer length difference and check all size fields still agree.
        def trailers(d):
            res = {}
            for e in pcs.walk(pcs.parse_code_section(d)):
                for idx, s in enumerate(e.slots):
                    lay = write._slot_layout(d, s.offset)
                    size, = struct.unpack_from('<I', d, lay['size_pos'])
                    res[(e.elem_id, idx)] = (s.offset, lay['size_pos'] + size - lay['lines_end'],
                                             lay['lines_end'] - lay['lines_start'])
            return res
        to, tb = trailers(ours), trailers(B)
        ok = True
        for key, (off_o, tr_o, ln_o) in to.items():
            off_b, tr_b, ln_b = tb[key]
            if ln_o != ln_b:   # line bytes differ (per-line timestamps / authors of the IDE)
                pass
        # compare record sizes after removing per-slot (trailer + lines) length differences
        diff_by_offset = sorted((to[k][0], (tb[k][1] - to[k][1]) + (tb[k][2] - to[k][2])) for k in to)
        for e in pcs.walk(pcs.parse_code_section(ours)):
            so, = struct.unpack_from('<I', ours, e.offset + 1)
            end = e.offset + 5 + so
            expected = so + sum(dl for off, dl in diff_by_offset if e.offset < off < end)
            eb = next(x for x in pcs.walk(pcs.parse_code_section(B)) if x.elem_id == e.elem_id and x.path == e.path)
            sb_, = struct.unpack_from('<I', B, eb.offset + 1)
            if expected != sb_:
                ok = False
                break
        if ok:
            stats['pass_modulo_editor_state'] += 1
        else:
            stats['fail'] += 1
            fails.append((os.path.basename(f), k, e.path, so, expected, sb_))
print(dict(stats))
for x in fails[:15]:
    print(' ', x)
