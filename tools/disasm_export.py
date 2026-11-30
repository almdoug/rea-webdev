"""Disassemble exported functions of a DLL by name (whole function via .pdata when available).

usage: python tools/disasm_export.py <dll> <export> [<export> ...] [--max N]
"""
import sys

import capstone
import pefile

args = [a for a in sys.argv[1:] if not a.startswith('--')]
maxn = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 120
if '--max' in sys.argv:
    args.remove(str(maxn))
dll, names = args[0], args[1:]
pe = pefile.PE(dll, fast_load=True)
pe.parse_data_directories()
img = pe.get_memory_mapped_image()
base = pe.OPTIONAL_HEADER.ImageBase
exports = {(e.name or b'').decode(): e.address for e in pe.DIRECTORY_ENTRY_EXPORT.symbols}
funcs = sorted((e.struct.BeginAddress, e.struct.EndAddress) for e in getattr(pe, 'DIRECTORY_ENTRY_EXCEPTION', []))
imports = {}
for d in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []):
    for i in d.imports:
        imports[i.address - base] = f'{d.dll.decode()}!{(i.name or b"#%d" % i.ordinal).decode()}'
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = False
for name in names:
    rva = exports[name]
    end = next((e for b, e in funcs if b == rva), rva + 0x400)
    print(f'===== {name} @ {rva:#x} (fim {end:#x})')
    n = 0
    for ins in md.disasm(img[rva:end], rva):
        note = ''
        if 'rip +' in ins.op_str:
            try:
                disp = int(ins.op_str.split('rip + ')[1].split(']')[0], 16)
                target = ins.address + ins.size + disp
                if target in imports:
                    note = '  ; ' + imports[target]
                else:
                    raw = img[target:target + 80]
                    if raw[1:2] == b'\x00' and 32 <= raw[0] < 127:
                        note = '  ; L"' + raw.decode('utf-16le', 'ignore').split('\x00')[0][:40] + '"'
            except (ValueError, IndexError):
                pass
        print(f'  {ins.address:08x}: {ins.mnemonic:7} {ins.op_str}{note}')
        n += 1
        if n >= maxn:
            print('  ...')
            break
