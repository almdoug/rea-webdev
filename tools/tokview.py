"""Token view of a decompressed PCS payload: strings as text, gaps as hex. Line records collapsed."""
import sys,struct,re
MK=b'\xff\xce\x88\xf1'; END=b'\xfe\xed\x98\xe1'
def strings(d):
    i=0
    while True:
        i=d.find(MK,i)
        if i<0: return
        L=struct.unpack_from('<I',d,i+4)[0]
        if L<13 or d[i+L-4:i+L]!=END: i+=1; continue
        yield i, i+L, d[i+8:i+L-5]
        i+=L
def view(d,a=0,b=None):
    b=b or len(d); last=a
    for s,e,t in strings(d):
        if e<=a: continue
        if s>=b: break
        gap=d[last:s]
        if gap: print(f'      {gap.hex(" ")[:240]}')
        print(f'{s:6x} "{t.decode("cp1252","replace")[:120]}"')
        last=e
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    view(d,int(sys.argv[2],16) if len(sys.argv)>2 else 0,int(sys.argv[3],16) if len(sys.argv)>3 else None)
