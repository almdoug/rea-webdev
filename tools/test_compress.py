"""Byte-exact round trip of the ZLW compressor against real blocks.

usage: python tools/test_compress.py <project_dir> [max_files] [min_size]
For every compressed block: decompress -> compress must equal the original block bytes.
"""
import glob
import os
import random
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import pcs, zlw  # noqa: E402

root = sys.argv[1]
max_files = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
files = sorted(f for ext in ('wdc', 'wwh', 'wwt', 'wwn', 'wdg', 'wdp', 'wwp')
               for f in glob.glob(os.path.join(root, '*.' + ext)))
random.Random(1).shuffle(files)
ok = bad = 0
t0 = time.time()
biggest = 0
for f in files[:max_files]:
    data = open(f, 'rb').read()
    for off, plain in pcs.find_sections(data):
        comp, = struct.unpack_from('<I', data, off + 1)
        original = data[off:off + zlw.HEADER_SIZE + comp]
        again = zlw.compress(plain)
        biggest = max(biggest, len(plain))
        if again == original:
            ok += 1
        else:
            bad += 1
            first = next((i for i, (a, b) in enumerate(zip(again, original)) if a != b), min(len(again), len(original)))
            print(f'DIFERENTE {os.path.basename(f)} @{off:#x} plain={len(plain)} orig={len(original)} novo={len(again)} '
                  f'1a diferença no byte {first}')
            # the recompressed block must at least decompress back to the same data
            assert zlw.decompress(again) == plain, 'recompressed block does not round-trip!'
print(f'{ok} blocos idênticos, {bad} diferentes, maior seção {biggest} bytes, {time.time() - t0:.0f}s')
