import sys; sys.path.insert(0,'.')
from wdsrc import pcs
secs,roots=pcs.load(sys.argv[1])
full='-v' in sys.argv
for e in pcs.walk(roots):
    ne=[s for s in e.slots if not s.empty]
    if not e.slots: continue
    print(f'{"  "*(e.path.count("."))}{e.name or "<root>"} kind=0x{e.kind:x} slots={len(e.slots)}/{e.n_slots} id={e.elem_id:x}')
    for s in (e.slots if full else ne):
        print(f'{"  "*(e.path.count("."))}   ev=0x{s.event:x} lang=0x{s.lang:x} lines={len(s.lines)} | {s.code[:90]!r}')
