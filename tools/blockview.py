"""Collapse line records (03 | text|00 | author | u32 ts | u32 | u32) into code blocks; show gaps."""
import sys,struct
MK=b'\xff\xce\x88\xf1'; END=b'\xfe\xed\x98\xe1'
def rstr(d,i):
    if d[i]==0: return '',i+1
    if d[i:i+4]!=MK: return None,i
    L=struct.unpack_from('<I',d,i+4)[0]
    if d[i+L-4:i+L]!=END: return None,i
    return d[i+8:i+L-5].decode('cp1252','replace'),i+L
def rline(d,i):
    if d[i]!=3: return None
    t,j=rstr(d,i+1)
    if t is None: return None
    a,k=rstr(d,j)
    if a is None or k+12>len(d): return None
    ts,x,y=struct.unpack_from('<III',d,k)
    return t,a,ts,x,y,k+12
def scan(d):
    i=0; gap=bytearray(); gs=0
    while i<len(d):
        r=rline(d,i) if d[i]==3 else None
        if r:
            lines=[]; start=i
            while r:
                lines.append(r[:5]); i=r[5]
                r=rline(d,i) if i<len(d) and d[i]==3 else None
            yield ('gap',gs,bytes(gap)); gap=bytearray()
            yield ('code',start,lines); gs=i
        else: gap.append(d[i]); i+=1
    yield ('gap',gs,bytes(gap))
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); n=int(sys.argv[2]) if len(sys.argv)>2 else 40
    k=0
    for kind,pos,v in scan(d):
        if kind=='gap':
            print(f'  gap@{pos:x} [{len(v)}] {v[:200].hex(" ")}')
        else:
            txt=[l[0] for l in v]
            print(f'CODE@{pos:x} {len(v)} lines: {txt[:3]}')
            k+=1
            if k>=n: break
