"""Find the vtable written by a constructor in wdgds64.dll and disassemble selected methods.

usage: python tools/gds_vtable.py <ctor_rva_hex> <method_offset_hex> [...]
"""
import struct
import sys

import capstone
import pefile

DLL = r'C:\PC SOFT\WEBDEV 26\Programs\wdgds64.dll'
pe = pefile.PE(DLL, fast_load=True)
pe.parse_data_directories()
img = pe.get_memory_mapped_image()
base = pe.OPTIONAL_HEADER.ImageBase
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
funcs = sorted((e.struct.BeginAddress, e.struct.EndAddress) for e in pe.DIRECTORY_ENTRY_EXCEPTION)
imp = {}
for d in pe.DIRECTORY_ENTRY_IMPORT:
    for i in d.imports:
        imp[i.address - base] = f"{d.dll.decode()}!{i.name.decode() if i.name else '#%d' % i.ordinal}"


def fend(rva):
    return next((e for b, e in funcs if b == rva), rva + 0x300)


def dis(rva, maxn=160):
    for k, ins in enumerate(md.disasm(img[rva:fend(rva)], rva)):
        note = ''
        if 'rip +' in ins.op_str:
            try:
                t = ins.address + ins.size + int(ins.op_str.split('rip + ')[1].split(']')[0], 16)
                note = imp.get(t, '')
                if not note:
                    raw = img[t:t + 80]
                    if raw[1:2] == b'\x00' and 32 <= raw[0] < 127:
                        note = 'L"' + raw.decode('utf-16le', 'ignore').split('\x00')[0][:50] + '"'
                    else:
                        note = f'[{t:#x}]'
            except (ValueError, IndexError):
                pass
        print(f'  {ins.address:08x}: {ins.mnemonic:7} {ins.op_str}  {note}')
        if k >= maxn:
            print('  ...')
            break


ctor = int(sys.argv[1], 16)
vt = None
for ins in md.disasm(img[ctor:fend(ctor)], ctor):
    if ins.mnemonic == 'lea' and 'rip +' in ins.op_str:
        t = ins.address + ins.size + int(ins.op_str.split('rip + ')[1].split(']')[0], 16)
        if any(s.Name.startswith(b'.rdata') and s.VirtualAddress <= t < s.VirtualAddress + s.Misc_VirtualSize
               for s in pe.sections):
            vt = t  # last vtable written wins (most derived)
print(f'vtable {vt:#x}' if vt else 'vtable não encontrada')
for off in sys.argv[2:]:
    o = int(off, 16)
    target = struct.unpack_from('<Q', img, vt + o)[0] - base
    print(f'===== método +{o:#x} -> {target:#x}')
    dis(target)
