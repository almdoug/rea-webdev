import pefile,capstone,sys
path, rva, before, count = sys.argv[1], int(sys.argv[2],16), int(sys.argv[3]), int(sys.argv[4])
pe=pefile.PE(path, fast_load=True)
# find function start via .pdata (x64 unwind info)
pe.parse_data_directories([pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXCEPTION']])
fn=None
for e in getattr(pe,'DIRECTORY_ENTRY_EXCEPTION',[]):
    if e.struct.BeginAddress <= rva < e.struct.EndAddress: fn=(e.struct.BeginAddress,e.struct.EndAddress); break
print('function', [hex(x) for x in fn] if fn else None)
start = fn[0] if (fn and before<0) else rva-before
data=pe.get_memory_mapped_image()
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
end = fn[1] if (fn and before<0) else None
n=0
for i in md.disasm(data[start:(end or start+count*15)], start):
    mark='>>' if i.address==rva else '  '
    print(f"{mark}{i.address:08x}: {i.mnemonic:8} {i.op_str}")
    n+=1
    if end is None and n>=count: break
