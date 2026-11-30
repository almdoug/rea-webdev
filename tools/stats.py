import sys,glob,collections,re; sys.path.insert(0,'.')
from wdsrc import pcs
BRW=re.compile(r'\b(AJAXExecute\w*|Browser\w*|ExecuteProcess|JS\w*|document\.|window\.|alert\(|\.\.Visible\s*=)',re.I)
SRV=re.compile(r'\b(H[A-Z][a-zA-Z]+\(|PageDisplay|PageToFile|FileToPage|Contexto::|new\s|is object)',re.I)
st=collections.defaultdict(lambda:[0,0,0,0,'',''])  # n, nonempty, brw, srv, sample, files
files=sorted(glob.glob('samples/ICRM4/*.wwh')+glob.glob('samples/ICRM4/*.wwt'))
for f in files:
    try: _,roots=pcs.load(f)
    except Exception as e: print('ERR',f,e); continue
    for e in pcs.walk(roots):
        for s in e.slots:
            k=(e.kind,s.event,s.lang); r=st[k]; r[0]+=1
            if not s.empty and not s.code.startswith('//Runs the process') and 'PROCEDURE AddToken' not in s.code and 'PROCEDURE ClickToken' not in s.code and 'PROCEDURE DeleteToken' not in s.code:
                r[1]+=1; c=s.code
                if BRW.search(c): r[2]+=1
                if SRV.search(c): r[3]+=1
                if not r[4]: r[4]=(e.name+': '+c.replace('\n',' | '))[:110]
print('kind  ev   lang   n  code brw srv  sample')
for k,r in sorted(st.items()):
    if r[1]: print(f'{k[0]:#5x} {k[1]:#5x} {k[2]:#4x} {r[0]:5d} {r[1]:4d} {r[2]:3d} {r[3]:3d}  {r[4]}')
