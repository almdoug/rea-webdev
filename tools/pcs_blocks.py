"""Locate compressed blocks inside a PCS file: FE ED 98 E1 | u32 tag | u8 4 | u32 comp | u32 decomp | stream."""
import struct,sys
def blocks(d):
    i=0
    while True:
        i=d.find(b'\xfe\xed\x98\xe1',i)
        if i<0: return
        if i+17<=len(d) and d[i+8]==4:
            tag=struct.unpack_from('<I',d,i+4)[0]; c,u=struct.unpack_from('<II',d,i+9)
            if 16<c<u<64_000_000: yield dict(off=i,tag=tag,comp=c,decomp=u,start=i+17)
        i+=4
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read()
        for b in blocks(d): print(f,b,d[b['start']:b['start']+12].hex(' '), 'end', b['start']+b['comp'], 'filesize', len(d))
