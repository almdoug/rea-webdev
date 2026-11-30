import ctypes,zlib,lzma,bz2,sys
sys.path.insert(0,'tools'); from pcs_blocks import blocks
nt=ctypes.WinDLL('ntdll')
def rtl(fmt,src,usize):
    out=ctypes.create_string_buffer(usize+4096); fin=ctypes.c_ulong()
    ws=ctypes.create_string_buffer(1<<20)
    st=nt.RtlDecompressBufferEx(ctypes.c_ushort(fmt),out,ctypes.c_ulong(len(out)),src,ctypes.c_ulong(len(src)),ctypes.byref(fin),ws)
    return (st & 0xffffffff, out.raw[:fin.value])
d=open(sys.argv[1],'rb').read()
b=next(blocks(d)); u=b['decomp']
for skip in range(0,8):
    src=d[b['start']+skip:b['start']+b['comp']+8]
    for name,fn in [('LZNT1',lambda s:rtl(2,s,u)),('XPRESS',lambda s:rtl(3,s,u)),('XPRESS_HUFF',lambda s:rtl(4,s,u)),
                    ('zlib',lambda s:(0,zlib.decompressobj().decompress(s))),('raw-deflate',lambda s:(0,zlib.decompressobj(-15).decompress(s))),
                    ('lzma-alone',lambda s:(0,lzma.LZMADecompressor(lzma.FORMAT_ALONE).decompress(s))),('bz2',lambda s:(0,bz2.decompress(s)))]:
        try:
            st,out=fn(src)
            if len(out)>=u*0.5: print('HIT',skip,name,hex(st),len(out),out[:120])
        except Exception as e: pass
print('done; expected',u)
