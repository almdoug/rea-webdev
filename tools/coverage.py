import sys,glob,os; sys.path.insert(0,'.')
from wdsrc import pcs
tot_raw=tot_slot=0; worst=[]
for f in sorted(glob.glob(sys.argv[1]+'/*')):
    if os.path.splitext(f)[1].lower() not in ('.wwh','.wwt','.wdc','.wwn','.wdg'): continue
    data=open(f,'rb').read(); raw=0; inslot=0
    for _,d in pcs.find_sections(data):
        # every line record position with non-empty text
        pos=set(); i=0
        while True:
            i=d.find(b'\x03\xff\xce\x88\xf1',i)
            if i<0: break
            ln,j=pcs.read_line(d,i)
            if ln and ln.text.strip(): pos.add(i)
            i+=1
        raw+=len(pos)
        got=set()
        for e in pcs.walk(pcs.parse_code_section(d)):
            for s in e.slots: pass
        # recompute offsets of lines inside slots
        for s in pcs._scan_slots(d,0,len(d)):
            pass
    _,roots=pcs.load(f)
    inslot=sum(1 for e in pcs.walk(roots) for s in e.slots for l in s.lines if l.text.strip())
    tot_raw+=raw; tot_slot+=inslot
    if inslot<raw: worst.append((raw-inslot,os.path.basename(f),raw,inslot))
print('raw non-empty lines',tot_raw,'assigned to slots',tot_slot, f'{100*tot_slot/max(tot_raw,1):.2f}%')
for w in sorted(worst,reverse=True)[:10]: print(' missing',w)
