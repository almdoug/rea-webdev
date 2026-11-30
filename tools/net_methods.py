import dnfile,sys,re
pe=dnfile.dnPE(sys.argv[1]); pat=re.compile(sys.argv[2])
md=pe.net.mdtables.MethodDef
for i,r in enumerate(md.rows):
    n=str(r.Name)
    if pat.search(n):
        f=r.ImplFlags
        print(i+1, hex(r.Rva), n, 'native' if f.miNative else 'IL', 'unmanaged' if f.miUnmanaged else '')
