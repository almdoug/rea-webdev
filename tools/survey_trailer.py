"""Check the per-line arrays in slot trailers across projects.

Hypothesis: trailer = n_lines x u32 (array A) ... MARK (10 00 00 00 01 00 00 00 00*8) n_lines x u32 (array B) ...
"""
import collections
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import pcs, write  # noqa: E402

MARK = bytes.fromhex('10000000 01000000 00000000 00000000')
stats = collections.Counter()
vals_a, vals_b = collections.Counter(), collections.Counter()
bad = []
files = []
for root in sys.argv[1:]:
    for ext in ('wdc', 'wwh', 'wwt', 'wwn', 'wdg'):
        files += glob.glob(os.path.join(root, '*.' + ext))
for f in files:
    secs, roots = pcs.load(f)
    cs = [b for _, b in secs if pcs.parse_code_section(b)]
    if not cs:
        continue
    d = cs[-1]
    for e in pcs.walk(roots):
        for s in e.slots:
            try:
                lay = write._slot_layout(d, s.offset)
            except write.WriteError:
                stats['layout_err'] += 1
                continue
            n = len(lay['lines'])
            size, = struct.unpack_from('<I', d, lay['size_pos'])
            tr = d[lay['lines_end']:lay['size_pos'] + size]
            stats['slots'] += 1
            if len(tr) < 4 * n:
                stats['short'] += 1
                continue
            vals_a.update(struct.unpack_from('<I', tr, 4 * i)[0] for i in range(n))
            hits = write.find_line_array_b(tr, n)
            if len(hits) != 1:
                stats['B_found_%d' % min(len(hits), 2)] += 1
                if len(bad) < 8:
                    bad.append((os.path.basename(f), e.name, hex(s.event), n, len(tr), hits))
                continue
            stats['B_ok'] += 1
            j = hits[0]
            vals_b.update(struct.unpack_from('<I', tr, j + 4 * i)[0] for i in range(n))
print(dict(stats))
print('A', vals_a.most_common(6))
print('B', vals_b.most_common(6))
print(bad[:8])
