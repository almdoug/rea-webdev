import pefile,sys,re
for path in sys.argv[2:]:
    pe=pefile.PE(path,fast_load=True); pe.parse_data_directories()
    pat=re.compile(sys.argv[1],re.I)
    print('==',path)
    if hasattr(pe,'DIRECTORY_ENTRY_EXPORT'):
        ex=[(e.name or b'').decode() for e in pe.DIRECTORY_ENTRY_EXPORT.symbols]
        print(' exports',len(ex),[e for e in ex if pat.search(e)][:60])
    if hasattr(pe,'DIRECTORY_ENTRY_IMPORT'):
        for d in pe.DIRECTORY_ENTRY_IMPORT:
            names=[(i.name or b'#%d'%i.ordinal).decode() if i.name else '#%d'%i.ordinal for i in d.imports]
            print(' import',d.dll.decode(),len(names),names[:15])
