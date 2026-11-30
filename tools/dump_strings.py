import sys,struct; sys.path[:0]=['wdsrc','tools']
import zlw; from pcs_blocks import blocks
d=open(sys.argv[1],'rb').read(); lim=int(sys.argv[2]) if len(sys.argv)>2 else 80
b=next(blocks(d)); out=zlw.decompress(d,b['off']+8)
open(sys.argv[1].replace('samples/ICRM4','captures')+'.dec','wb').write(out)
i=0;n=0
while n<lim:
    i=out.find(b'\xff\xce\x88\xf1',i)
    if i<0: break
    L=struct.unpack_from('<I',out,i+4)[0]; s=out[i+8:i+L]
    print(f'{i:6x} {L:5d} {s[:150]!r}'); i+=L; n+=1
